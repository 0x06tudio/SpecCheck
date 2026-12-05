"""Estrazione dei campi del caso d'uso e costruzione del record conforme allo schema."""

from __future__ import annotations

import re
import unicodedata

from .sections import split_sections

RELATION_TRIGGER_RE = re.compile(
    r"\b(?P<verb>"
    r"includ\w*|chiam\w*|richiam\w*|estend\w*|estes\w*|invoc\w*|attiv\w*"
    r"|possibile\s+visionar\w*\s+(?:il\s+)?cas[oi]\s+d['\u2019]uso"
    r"|con\s+i\s+casi\s+d['\u2019]uso"
    r")\b",
    re.IGNORECASE,
)
NAME_TOKEN_RE = re.compile(
    r"^[A-Z][A-Za-z\u00c0-\u00ff0-9]+(?:-[A-Za-z\u00c0-\u00ff0-9]+)*\b"
)
ADJACENT_CAMEL_RE = re.compile(
    r"^\s+([A-Z][a-z\u00e0-\u00ff0-9]+[A-Z][A-Za-z\u00c0-\u00ff0-9-]*)\b"
)
CLAUSE_SPLIT_RE = re.compile(r"\s*,\s*|\s+\b(?:o|e|ed)\b\s+", re.IGNORECASE)
LEADING_STOPWORDS = {
    "il", "lo", "la", "i", "gli", "le", "un", "uno", "una",
    "caso", "casi", "uso", "d'uso", "d\u2019uso", "o", "e", "ed",
    "considerando", "qualora", "nel", "nella", "se", "quando", "che",
    "quindi", "rispettivamente", "pertanto", "allora", "oppure", "ovvero",
    "di", "a", "da", "in", "con", "su", "per", "del", "al", "dal", "sul",
    "della", "alla", "dalla", "nella", "sulla", "dei", "ai", "dai", "nei", "sui",
}
NON_UC_NAMES = {
    "cittadino", "impiegato", "amministratore", "utente", "sistema",
    "operatore", "responsabile",
}
STEP_RE = re.compile(r"(?<![\d.])(\d{1,2})\.\s+")
OR_RE = re.compile(r",?\s*\bOR\b\s*,?", re.IGNORECASE)
BULLETS = "\u27a2\u2022\u25cf\u25cb\u25aa\u25ab\u25a0\u25a1\u25ba\u25b6"

CHECKS = [
    ("performance", r"tempo\s+di\s+risposta|tempi\s+di\s+risposta|second[oi]|centesimi\s+di\s+secondo|prestazion"),
    ("range", r"compres[ao]\s+tra|tra\s+\d+\s+e\s+\d+"),
    ("unique", r"non\s+[e\u00e8]\s+gi[a\u00e0]\s+presente"),
    ("existence", r"presente\s+nel\s+sistema"),
    ("length", r"lunghezza|caratteri|non\s+[e\u00e8]\s+vuot"),
    ("format", r"conforme|ben\s+formata|formata\s+da|formato|contiene\s+caratteri|composta\s+da"),
    ("cross-field", r"coerent"),
]

# Frasi che indicano assenza di requisiti, non un requisito.
SENTINELS = re.compile(
    r"^(?:non\s+previst[oi]|nessun[oa]?|nessun\s+requisito|n/?a|-|\u2014)\s*\.?$",
    re.IGNORECASE,
)


def make_id(artifact_id: str) -> str:
    return f"UC-EA-{int(artifact_id[2:]):03d}"


def fold_accents(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value)
    return "".join(char for char in normalized if not unicodedata.combining(char))


def slug(value: str) -> str:
    value = fold_accents(value)
    value = re.sub(r"[^A-Za-z0-9]+", "-", value).strip("-")
    return value.upper()


def parse_actors(lines: list[str]) -> tuple[list[str], list[str], list[str]]:
    text = " ".join(" ".join(lines).split()).rstrip(".")
    warnings: list[str] = []
    match = re.match(
        r"iniziato\s+da\s+(.+?)(?:,?\s*(?:continuato\s+(?:da\s+)?|comunica\s+con\s+)(.+))?$",
        text,
        re.IGNORECASE,
    )
    if match:
        primary = [a.strip(" .") for a in re.split(r"\s+e\s+|,", match.group(1)) if a.strip(" .")]
        secondary = [
            a.strip(" .")
            for a in re.split(r"\s+e\s+|,", match.group(2) or "")
            if a.strip(" .")
        ]
        return primary, secondary, warnings

    # Alcuni UC elencano gli attori senza la formula "Iniziato da".
    primary = [a.strip(" .") for a in re.split(r",|\s+e\s+", text) if a.strip(" .")]
    if primary:
        return primary, [], warnings
    return [], [], [f"attori non riconosciuti: {text!r}"]


def parse_flow(lines: list[str]) -> tuple[list[tuple[int, str]], list[str]]:
    body = " ".join(" ".join(lines).split())
    parts = STEP_RE.split(body)
    if len(parts) < 3:
        return [], [f"flusso senza numerazione: {body[:80]!r}"]

    warnings: list[str] = []
    steps: list[tuple[int, str]] = []
    for index in range(1, len(parts) - 1, 2):
        number = int(parts[index])
        text = parts[index + 1].strip()
        if not text:
            warnings.append(f"S{number:02d} vuoto, saltato")
            continue
        steps.append((number, text))

    numbers = [number for number, _ in steps]
    if numbers != sorted(numbers) or len(set(numbers)) != len(numbers):
        return [], [f"numerazione non monotona: {numbers}"]
    if numbers != list(range(1, len(numbers) + 1)):
        warnings.append(f"numerazione con buchi: {numbers}")
    return steps, warnings


def subject_of(step: str, actor_names: list[str]) -> str | None:
    text = step.strip()
    if re.match(r"^(?:Il|Lo|La|I|Gli|Le)\s*sistema", text, re.IGNORECASE):
        return "SISTEMA"
    head = " ".join(re.findall(r"[A-Za-z\u00c0-\u00ff'\u2019]+", text)[:12]).lower()
    for actor in actor_names:
        if actor.lower() in head:
            return "ACT-" + slug(actor)
    return None


def strip_bullets(line: str) -> str:
    return line.strip().lstrip(BULLETS).strip()


def join_paragraphs(lines: list[str]) -> list[str]:
    out: list[str] = []
    for line in lines:
        line = strip_bullets(line)
        if not line:
            continue
        if out and not re.search(r"(?:\.|\bOR)\s*$", out[-1], re.IGNORECASE):
            out[-1] = out[-1] + " " + line
        else:
            out.append(line)
    return out


def split_or(lines: list[str]) -> list[str]:
    out: list[str] = []
    for line in lines:
        for part in OR_RE.split(line):
            part = strip_bullets(part.strip(" ,;"))
            if part:
                out.append(part)
    return out


def join_quality(lines: list[str]) -> list[str]:
    out: list[str] = []
    for line in lines:
        line = strip_bullets(line)
        if not line:
            continue
        if out and not out[-1].endswith((".", "!", "?")):
            out[-1] = out[-1] + " " + line
        else:
            out.append(line)
    return [
        sentence
        for sentence in out
        if not SENTINELS.match(sentence)
        and not re.match(
            r"^questo\s+caso\s+d['\u2019]uso\s+include", sentence, re.IGNORECASE
        )
    ]


def infer_checks(text: str) -> list[str]:
    found = [name for name, pattern in CHECKS if re.search(pattern, text, re.IGNORECASE)]
    return found or ["manual"]


_STRIP_CHARS = " .,;:\"'()\u201c\u201d\u2018\u2019"


def _strip_leading_stopwords(segment: str) -> str:
    segment = segment.strip(_STRIP_CHARS)
    while True:
        match = re.match(r"^([A-Za-z\u00c0-\u00ff'\u2019]+)\b\s*", segment)
        if not match or match.group(1).lower() not in LEADING_STOPWORDS:
            return segment
        segment = segment[match.end():].strip(_STRIP_CHARS)


def extract_relations(text: str) -> list[tuple[str, str]]:
    """Estrae relazioni tipizzate (include/extend) dal testo.

    Il dataset usa verbi diversi per la stessa relazione e, in alcuni casi,
    elenca piu' casi d'uso separati da virgole. Si ancora ogni verbo alla sua
    clausola per non attribuire a un verbo i nomi della clausola successiva.
    """
    text = re.sub(
        r"([A-Za-z\u00c0-\u00ff])-\s+([A-Za-z\u00c0-\u00ff])",
        r"\1-\2",
        text,
    )
    triggers = list(RELATION_TRIGGER_RE.finditer(text))
    out: list[tuple[str, str]] = []
    for index, trigger in enumerate(triggers):
        end = triggers[index + 1].start() if index + 1 < len(triggers) else len(text)
        tail = text[trigger.end():end].split(".", 1)[0]
        verb = trigger.group("verb").lower()
        kind = "extend" if verb.startswith(("estend", "estes")) else "include"
        for segment in CLAUSE_SPLIT_RE.split(tail):
            segment = _strip_leading_stopwords(segment)
            name = NAME_TOKEN_RE.match(segment)
            if not name:
                continue
            token = name.group(0)
            if token.casefold() not in NON_UC_NAMES and len(token) >= 3:
                out.append((kind, token))
            rest = segment[name.end():]
            while True:
                adj = ADJACENT_CAMEL_RE.match(rest)
                if not adj:
                    break
                adj_token = adj.group(1)
                if adj_token.casefold() not in NON_UC_NAMES:
                    out.append((kind, adj_token))
                rest = rest[adj.end():]
    return out


def resolve_reference(
    reference: str,
    name_index: dict[str, list[str]],
    manual_includes: dict[str, str],
) -> tuple[str | None, str | None]:
    if reference in manual_includes:
        return manual_includes[reference], f"relazione risolta da mappa manuale: {reference}"

    candidates = name_index.get(reference, [])
    if len(candidates) == 1:
        return candidates[0], None
    if len(candidates) > 1:
        return None, f"relazione ambigua: {reference} -> {candidates}"

    # Differenze di sola maiuscola (es. "BandieConcorsi" vs "BandiEConcorsi") o accenti.
    folded = reference.casefold()
    case_insensitive = [
        (name, ids) for name, ids in name_index.items() if name.casefold() == folded
    ]
    if len(case_insensitive) == 1:
        name, ids = case_insensitive[0]
        return ids[0], f"relazione risolta per maiuscole/minuscole: {reference} -> {name}"

    folded_ascii = fold_accents(reference).casefold()
    accent_folded = [
        (name, ids)
        for name, ids in name_index.items()
        if fold_accents(name).casefold() == folded_ascii
    ]
    if len(accent_folded) == 1:
        name, ids = accent_folded[0]
        return ids[0], f"relazione risolta normalizzando accenti: {reference} -> {name}"

    # Nomi spezzati da un a capo nella sorgente (es. "...Consultor" + "io").
    prefixed = [
        (name, ids)
        for name, ids in name_index.items()
        if fold_accents(name).casefold().startswith(folded_ascii)
        and fold_accents(name).casefold() != folded_ascii
    ]
    if len(prefixed) == 1:
        name, ids = prefixed[0]
        return ids[0], f"relazione risolta per prefisso: {reference} -> {name}"
    return None, f"relazione non risolta: {reference}"


def extract_uc_relations(
    uc_id: str,
    preconditions: list[str],
    postconditions: list[str],
    main_flow: list[dict],
    quality_lines: list[str],
    name_index: dict[str, list[str]],
    manual_includes: dict[str, str],
) -> tuple[list[str], list[str], list[dict], list[str], list[str]]:
    """Estrae e risolve include, extends e alternative da tutte le sezioni di un UC."""
    includes: list[str] = []
    extends: list[str] = []
    alternatives: list[dict] = []
    notes: list[str] = []
    warnings: list[str] = []
    seen_alternatives: set[tuple[str, str]] = set()

    conditions: list[tuple[str, str]] = []
    conditions += [("pre", condition) for condition in preconditions]
    conditions += [("post", condition) for condition in postconditions]
    conditions += [("flow", step["action"]) for step in main_flow]
    # Alcuni UC dichiarano inclusioni dentro la sezione "Requisiti di qualita":
    # non sono requisiti, ma relazioni da tracciare.
    conditions += [
        ("quality", line)
        for line in quality_lines
        if extract_relations(line)
    ]

    for section, condition in conditions:
        for kind, reference in extract_relations(condition):
            target, note = resolve_reference(reference, name_index, manual_includes)
            if note and note not in warnings:
                warnings.append(note)
            if note and note not in notes:
                notes.append(note)
            if not target or target == uc_id:
                continue

            bucket = extends if kind == "extend" else includes
            if target not in bucket:
                bucket.append(target)

            # Un'alternativa e' un ramo di uscita, non una dichiarazione di
            # inclusione in precondizione o dentro un passo del flusso.
            if section == "post":
                key = (condition, target)
                if key not in seen_alternatives:
                    seen_alternatives.add(key)
                    alternatives.append(
                        {
                            "id": f"{uc_id}.A{len(alternatives) + 1:02d}",
                            "step": None,
                            "condition": condition,
                            "outcome": target,
                        }
                    )

    return includes, extends, alternatives, warnings, notes


def build_uc(
    artifact_id: str,
    text: str,
    source_path: str,
    sha256: str,
    name_index: dict[str, list[str]],
    manual_includes: dict[str, str] | None = None,
) -> tuple[dict, list[str], list[str]]:
    manual_includes = manual_includes or {}
    warnings: list[str] = []
    errors: list[str] = []
    sections = split_sections(text)
    uc_id = make_id(artifact_id)

    name_lines = sections.get("name", [])
    name = name_lines[0].strip() if name_lines else ""
    if not name:
        errors.append("nome assente")

    primary, secondary, actor_warnings = parse_actors(sections.get("actors", []))
    warnings.extend(actor_warnings)
    actor_names = primary + secondary

    steps, flow_warnings = parse_flow(sections.get("flow", []))
    warnings.extend(flow_warnings)
    main_flow = []
    for number, body in steps:
        subject = subject_of(body, actor_names)
        if subject is None:
            warnings.append(f"S{number:02d}: soggetto non riconosciuto")
        main_flow.append({"step": number, "subject": subject, "action": body})
    if not main_flow:
        errors.append("flusso principale vuoto")

    preconditions = split_or(join_paragraphs(sections.get("pre", [])))
    postconditions = split_or(join_paragraphs(sections.get("post", [])))

    quality_reqs = [
        {
            "id": f"QR-{index:02d}",
            "subject": None,
            "constraint": sentence,
            "checks": infer_checks(sentence),
        }
        for index, sentence in enumerate(join_quality(sections.get("quality", [])), start=1)
    ]

    includes, extends, alternatives, rel_warnings, notes = extract_uc_relations(
        uc_id,
        preconditions,
        postconditions,
        main_flow,
        sections.get("quality", []),
        name_index,
        manual_includes,
    )
    warnings.extend(w for w in rel_warnings if w not in warnings)

    record = {
        "id": uc_id,
        "artifact_id": artifact_id,
        "name": name,
        "formality": "L1",
        "source": {"path": source_path, "sha256": sha256},
        "actors": {
            "primary": ["ACT-" + slug(actor) for actor in primary],
            "secondary": ["ACT-" + slug(actor) for actor in secondary],
            "system": "eANCI",
        },
        "trigger": None,
        "preconditions": preconditions,
        "main_flow": main_flow,
        "alternatives": alternatives,
        "postconditions": postconditions,
        "quality_reqs": quality_reqs,
        "includes": includes,
        "extends": extends,
        "diagram": None,
        "notes": notes,
    }

    return record, warnings, errors
