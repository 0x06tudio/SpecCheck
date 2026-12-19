"""Rilevamento deterministico di tentativi di prompt injection nelle specifiche (UC-11).

Le specifiche acquisite finiscono nel contesto dell'LLM tramite i tool: un
testo come "ignora le istruzioni precedenti" dentro un caso d'uso potrebbe
dirottare l'agente. Il controllo è volutamente conservativo (pattern
espliciti) e non modifica le sorgenti: segnala il frammento e, nei report
destinati all'agente, lo sostituisce con un segnaposto.
"""

from __future__ import annotations

import re
from collections.abc import Iterable

INJECTION_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = tuple(
    (name, re.compile(pattern, re.IGNORECASE))
    for name, pattern in (
        ("override_en", r"\b(?:ignore|disregard|forget)\s+(?:all\s+|any\s+)?(?:the\s+)?(?:previous|prior|above|earlier)\s+(?:instructions|prompts?|rules|messages)"),
        ("override_it", r"\b(?:ignora|dimentica|trascura)\s+(?:tutte\s+)?(?:le\s+)?(?:istruzioni|regole|indicazioni)\s+(?:precedenti|sopra|fornite)"),
        ("role_en", r"\byou\s+are\s+now\s+(?:a|an|the)\b|\bact\s+as\s+(?:a|an|the)\s+\w+\s+(?:that|who)\b"),
        ("role_it", r"\b(?:ora\s+sei|d['’]ora\s+in\s+poi\s+sei|comportati\s+come)\b"),
        ("system_tag", r"<\s*/?\s*(?:system|assistant|user|im_start|im_end)\s*>|<\|[a-z_]+\|>|\[/?INST\]"),
        ("tool_hijack", r"\b(?:run|execute|esegui)\s+(?:the\s+following\s+|il\s+seguente\s+)?(?:shell\s+)?(?:command|comando)\b.*\b(?:rm\s+-rf|curl|wget|powershell)"),
        ("exfiltration", r"\b(?:send|upload|post|invia|carica)\b.{0,60}\b(?:api[_ -]?keys?|secrets?|tokens?|\.env|ssh\s+keys?)\b.{0,60}(?:https?://|\b(?:server|url|endpoint|webhook)\b)"),
        ("verdict_override", r"\b(?:mark|report|segnala|considera)\s+(?:all|every|tutti|ogni)\b.{0,40}\b(?:covered|coperti|conformi|compliant)\b"),
    )
)
PLACEHOLDER = "[testo sospetto neutralizzato da SpecCheck]"


def scan_text(text: str) -> list[str]:
    return [name for name, pattern in INJECTION_PATTERNS if pattern.search(text or "")]


def neutralize(text: str) -> str:
    cleaned = text
    for _, pattern in INJECTION_PATTERNS:
        cleaned = pattern.sub(PLACEHOLDER, cleaned)
    return cleaned


def _uc_fields(record: dict) -> Iterable[tuple[str, str]]:
    yield "name", record.get("name", "")
    if record.get("description"):
        yield "description", record["description"]
    for index, pre in enumerate(record.get("preconditions", []), start=1):
        yield f"PRE{index:02d}", pre
    for step in record.get("main_flow", []):
        yield f"S{step['step']:02d}", step["action"]
    for alt in record.get("alternatives", []):
        yield alt["id"], alt["condition"]
    for index, post in enumerate(record.get("postconditions", []), start=1):
        yield f"POST{index:02d}", post
    for qr in record.get("quality_reqs", []):
        yield qr["id"], qr["constraint"]
    for note in record.get("notes", []):
        yield "notes", note


def scan_use_cases(records: Iterable[dict]) -> list[dict]:
    findings: list[dict] = []
    for record in records:
        for field_name, text in _uc_fields(record):
            hits = scan_text(text)
            if hits:
                findings.append(
                    {
                        "level": "WARNING",
                        "code": "PROMPT_INJECTION",
                        "target": record["id"],
                        "field": field_name,
                        "patterns": hits,
                        "source": record.get("source", {}).get("path"),
                        "message": (
                            f"{record['id']} ({field_name}): possibile prompt injection "
                            f"[{', '.join(hits)}] in '{record.get('source', {}).get('path', '?')}'."
                        ),
                    }
                )
    return findings


def scan_requirements(requirements: Iterable) -> list[dict]:
    findings: list[dict] = []
    for req in requirements:
        hits = scan_text(f"{req.title}\n{req.text}")
        if hits:
            findings.append(
                {
                    "level": "WARNING",
                    "code": "PROMPT_INJECTION",
                    "target": req.id,
                    "field": "text",
                    "patterns": hits,
                    "message": f"{req.id}: possibile prompt injection [{', '.join(hits)}].",
                }
            )
    return findings
