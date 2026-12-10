"""Verifica strutturale, lessicale-semantica e opzionalmente NLI tra UC e requisiti."""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Sequence
from dataclasses import dataclass

from ..ingest.requirements_markdown import Requirement
from ..retrieve.bm25 import BM25
from ..retrieve.hybrid import Encoder, HybridRetriever
from .entailment import EntailmentScorer

STATUSES = ("COVERED", "PARTIAL", "CONTRADICTION", "MISSING")
REVIEW_STATUS = "NEEDS_REVIEW"

EDITORIAL_NOTE_RE = re.compile(r"\*\([^)]*\)\.?\*")
CHARSET_BRACKET_RE = re.compile(r"\[[^\]]*\.\.[^\]]*\]")
EXTENSION_PREAMBLE_RE = re.compile(
    r"^\s*a\s+estensione\s+(?:di|del|della|dell'|dei|degli|delle)\s+[^,.;:]+[,;:]\s*",
    re.IGNORECASE,
)
CAMEL_RE = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")
DIGIT_ALPHA_RE = re.compile(r"(?<=\d)(?=[A-Za-z])")
TOKEN_RE = re.compile(r"[a-z0-9]+")
NUMBER_RE = re.compile(r"\b\d+\b")

STOPWORDS = {
    "il", "lo", "la", "i", "gli", "le", "un", "uno", "una", "di", "da", "in",
    "con", "su", "per", "tra", "fra", "e", "ed", "a", "al", "alla", "allo",
    "ai", "alle", "agli", "del", "della", "dello", "dei", "delle", "degli",
    "che", "non", "chi", "cui", "come", "dove", "quando", "se", "nel", "nella",
    "nello", "nei", "nelle", "negli", "questo", "questa", "questi", "queste",
    "quello", "quella", "sono", "essere", "stato", "stata", "viene", "vengono",
    "ha", "hanno", "deve", "devono", "puo", "possono", "piu", "anche", "cosi",
    "gia", "ancora", "quindi", "allora", "sul", "sulla", "sui", "sulle", "dal",
    "dalla", "dai", "dalle", "proprio", "propria", "propri", "proprie", "suo",
    "sua", "suoi", "sue", "tramite", "mediante", "apposito", "apposita", "caso",
    "uso", "poter", "sistema", "esegue", "viene", "richiamato", "richiama",
    "qualora", "eventuali", "eventuale", "relativo", "relativa", "relativi",
    "stesso", "stessa", "solo", "tutti", "tutte", "ogni", "altro", "altra",
    "altri", "altre", "avente", "aver", "avere", "fare", "far", "poi", "dopo",
    "prima", "fino", "oltre", "senza", "alcun", "alcuna", "nessun", "nessuna",
}

GENERIC_DOMAIN_TOKENS = {
    "sistema", "utente", "modulo", "procedura", "operazione", "comando",
    "form", "vista", "maschera", "campo", "campi", "dati", "dato",
    "stringa", "carattere", "caratteri", "lunghezza", "formato", "format",
    "minore", "maggiore", "uguale", "esistere", "ben", "contiene", "composto",
    "composta", "presente", "autenticato", "autenticata", "guasti", "tecnici",
    "errore", "errori", "servizionondisponibile", "datierrati",
}

ITALIAN_SUFFIXES = (
    "azione", "azioni", "izione", "izioni", "amento", "amenti", "imento",
    "imenti", "mente", "abile", "abili", "ibile", "ibili", "ienza", "enza",
    "anza", "aggio", "eggi", "ificare", "izzare", "arne", "erle", "irlo",
    "arsi", "ersi", "irsi", "iscono", "isce", "isco", "are", "ere", "ire",
    "ato", "ata", "ati", "ate", "uto", "uta", "uti", "ute", "ito", "ita",
    "iti", "ite", "ando", "endo", "iche", "ichi", "ico", "ica", "ici",
    "ori", "ore", "trice", "trici", "tà", "ta", "e", "i", "o", "a",
)

KNOWN_ACTOR_ROLES = ("impiegato", "cittadino", "amministratore")

ACTIVE_CONTRADICTION_RE = re.compile(
    r"\b(?:senza\s+(?:inviare|alcun\s+invio|necessita\s+di)|vieta|vietat[oa]|"
    r"esclude|non\s+invia|mai)\b",
    re.IGNORECASE,
)
OMISSION_MARKER_RE = re.compile(
    r"\b(?:senza\s+(?:richiedere|ulteriori\s+conferme|vincoli)|"
    r"nessun\s+vincolo)\b",
    re.IGNORECASE,
)


def fold_accents(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text)
    folded = "".join(ch for ch in normalized if not unicodedata.combining(ch))
    return re.sub(r"\be-?mail\b", "email", folded, flags=re.IGNORECASE)


def effective_requirement_text(text: str) -> str:
    """Rimuove note editoriali tra *(...)* per evitare falsi match lessicali."""
    cleaned = EDITORIAL_NOTE_RE.sub(" ", text)
    return re.sub(r"\s+", " ", cleaned).strip()


def strip_extension_preamble(text: str) -> str:
    """Rimuove il preambolo 'A estensione di ...,' quando si valuta il tema primario."""
    return EXTENSION_PREAMBLE_RE.sub("", text, count=1).strip()


def stem_it(token: str) -> str:
    if len(token) <= 4 or token.isdigit():
        return token
    for suffix in ITALIAN_SUFFIXES:
        if token.endswith(suffix) and len(token) - len(suffix) >= 4:
            return token[: -len(suffix)]
    return token


def tokenize_stems(text: str, drop_generic: bool = False) -> list[str]:
    cleaned = CHARSET_BRACKET_RE.sub(" ", text)
    cleaned = DIGIT_ALPHA_RE.sub(" ", cleaned)
    folded = fold_accents(cleaned)
    folded = CAMEL_RE.sub(" ", folded).lower()
    stems: list[str] = []
    for raw in TOKEN_RE.findall(folded):
        if len(raw) <= 1 or raw in STOPWORDS:
            continue
        if drop_generic and raw in GENERIC_DOMAIN_TOKENS:
            continue
        stems.append(stem_it(raw))
    return stems


class StemmedBM25(BM25):
    """BM25 basato sugli stessi stem italiani usati nella verifica."""

    def __init__(self, documents: list[str], k1: float = 1.5, b: float = 0.75) -> None:
        self.tokens = [tokenize_stems(document, drop_generic=False) for document in documents]
        self.k1 = k1
        self.b = b
        self.n = len(self.tokens)
        self.avgdl = sum(len(tokens) for tokens in self.tokens) / max(1, self.n)
        from collections import Counter

        self.tf = [Counter(tokens) for tokens in self.tokens]
        self.df = Counter()
        for tokens in self.tokens:
            self.df.update(set(tokens))


ITALIAN_SYNONYMS: dict[str, set[str]] = {
    "inser": {"compil", "immett"},
    "compil": {"inser"},
    "dati": {"form", "camp"},
    "dat": {"form", "camp"},
    "cancell": {"elimin", "rimuov"},
    "elimin": {"cancell", "rimuov"},
    "visualizz": {"mostr", "consult"},
    "mostr": {"espon", "visualizz"},
    "espon": {"mostr"},
    "notific": {"avvis", "comunic"},
    "avvis": {"notific"},
    "invi": {"trasmett", "inoltr"},
    "trasmett": {"invi"},
    "inoltr": {"invi"},
    "salv": {"registr", "memorizz"},
    "registr": {"salv", "memorizz"},
}


def _stem_matches(stem: str, target_stems: set[str]) -> bool:
    candidates = {stem} | ITALIAN_SYNONYMS.get(stem, set())
    for cand in candidates:
        if cand in target_stems:
            return True
        if len(cand) >= 5:
            prefix = cand[:5]
            if any(
                t.startswith(prefix) or (len(t) >= 5 and cand.startswith(t[:5]))
                for t in target_stems
            ):
                return True
    return False


def _actor_role_name(actor_id: str) -> str:
    cleaned = fold_accents(actor_id).lower()
    if cleaned.startswith("act-"):
        cleaned = cleaned[4:]
    return cleaned.replace("-", " ").strip()


def _uc_query_text(uc: dict) -> str:
    name_expanded = CAMEL_RE.sub(" ", fold_accents(uc["name"]))
    actors = " ".join(
        _actor_role_name(a)
        for a in uc.get("actors", {}).get("primary", []) + uc.get("actors", {}).get("secondary", [])
    )
    steps = " ".join(step["action"] for step in uc.get("main_flow", []))
    quals = " ".join(qr["constraint"] for qr in uc.get("quality_reqs", []))
    posts = " ".join(uc.get("postconditions", []))
    return f"{name_expanded} {name_expanded} {actors} {steps} {quals} {posts}"


@dataclass(frozen=True)
class ScopedCandidate:
    requirement: Requirement
    alignment_score: float
    title_coverage: float
    body_name_coverage: float
    quality_overlap: float
    bm25_score: float
    semantic_score: float | None


def scope_requirements_for_uc(
    uc: dict,
    requirements: list[Requirement],
    bm25: BM25,
    semantic_scores_by_req: dict[str, float] | None = None,
) -> tuple[list[ScopedCandidate], list[ScopedCandidate]]:
    """Seleziona i requisiti pertinenti al caso d'uso (supporta 1-a-molti)."""
    name_stems = list(dict.fromkeys(tokenize_stems(uc["name"], drop_generic=False)))
    if not name_stems:
        return [], []

    name_weights = {stem: max(bm25.idf(stem), 0.5) for stem in name_stems}
    total_name_weight = sum(name_weights.values()) or 1.0

    quality_text = " ".join(qr["constraint"] for qr in uc.get("quality_reqs", []))
    quality_stems = set(tokenize_stems(quality_text, drop_generic=True))
    primary_roles = {
        _actor_role_name(actor)
        for actor in uc.get("actors", {}).get("primary", [])
    }
    uc_query_tokens = tokenize_stems(_uc_query_text(uc), drop_generic=False)

    scored: list[ScopedCandidate] = []
    raw_bm25 = [
        bm25.score(uc_query_tokens, idx) for idx in range(len(requirements))
    ]
    max_bm25 = max(raw_bm25) if raw_bm25 else 0.0

    for idx, req in enumerate(requirements):
        eff_text = effective_requirement_text(req.text)
        primary_body = strip_extension_preamble(eff_text)

        title_stems = set(tokenize_stems(req.title, drop_generic=False))
        primary_stems = set(tokenize_stems(f"{req.title} {primary_body}", drop_generic=False))
        full_stems = set(tokenize_stems(f"{req.title} {eff_text}", drop_generic=True))

        title_cov = sum(
            weight
            for stem, weight in name_weights.items()
            if _stem_matches(stem, title_stems)
        ) / total_name_weight
        body_cov = sum(
            weight
            for stem, weight in name_weights.items()
            if _stem_matches(stem, primary_stems)
        ) / total_name_weight
        body_stem_hits = sum(
            1 for stem in name_stems if _stem_matches(stem, primary_stems)
        )
        body_stem_fraction = body_stem_hits / len(name_stems)

        qual_overlap = 0.0
        if quality_stems:
            hits = sum(1 for stem in quality_stems if _stem_matches(stem, full_stems))
            qual_overlap = hits / len(quality_stems)

        bm25_val = raw_bm25[idx]
        bm25_norm = (bm25_val / max_bm25) if max_bm25 > 0 else 0.0
        sem_val = (
            semantic_scores_by_req.get(req.id)
            if semantic_scores_by_req is not None
            else None
        )

        actor_bonus = 0.0
        req_folded = fold_accents(f"{req.title} {eff_text}").lower()
        if primary_roles and any(role in req_folded for role in primary_roles):
            actor_bonus = 0.1

        alignment = (
            0.40 * title_cov
            + 0.25 * body_cov
            + 0.25 * bm25_norm
            + 0.10 * qual_overlap
            + actor_bonus
        )
        if sem_val is not None:
            alignment = 0.70 * alignment + 0.30 * max(sem_val, 0.0)

        scored.append(
            (
                body_stem_fraction,
                ScopedCandidate(
                    requirement=req,
                    alignment_score=round(alignment, 6),
                    title_coverage=round(title_cov, 4),
                    body_name_coverage=round(body_cov, 4),
                    quality_overlap=round(qual_overlap, 4),
                    bm25_score=round(bm25_val, 4),
                    semantic_score=round(sem_val, 4) if sem_val is not None else None,
                ),
            )
        )

    scored.sort(key=lambda item: item[1].alignment_score, reverse=True)
    all_candidates = [cand for _, cand in scored]

    eligible: list[ScopedCandidate] = []
    for body_frac, cand in scored:
        if cand.bm25_score <= 0 and (cand.semantic_score is None or cand.semantic_score < 0.5):
            continue
        is_primary_topic = (
            cand.title_coverage >= 0.45
            or (cand.body_name_coverage >= 0.65 and (cand.title_coverage > 0 or body_frac >= 0.75))
            or (cand.semantic_score is not None and cand.semantic_score >= 0.62)
        )
        is_quality_companion = bool(quality_stems) and cand.quality_overlap >= 0.45 and (
            cand.title_coverage >= 0.25 or cand.body_name_coverage >= 0.40
        )
        if is_primary_topic or is_quality_companion:
            eligible.append(cand)

    if not eligible:
        return [], all_candidates

    top = eligible[0]
    scoped: list[ScopedCandidate] = [top]
    for cand in eligible[1:]:
        is_rnf = cand.requirement.id.upper().startswith("RNF")
        if is_rnf:
            if (
                (bool(quality_stems) and cand.quality_overlap >= 0.40)
                or cand.alignment_score >= top.alignment_score * 0.72
            ):
                scoped.append(cand)
            continue
        if top.title_coverage >= 0.85:
            if cand.title_coverage >= 0.70 and cand.alignment_score >= top.alignment_score * 0.80:
                scoped.append(cand)
            continue
        if cand.alignment_score >= max(0.45, top.alignment_score * 0.72):
            scoped.append(cand)
    return scoped, all_candidates


def _extract_obligations(uc: dict) -> list[dict[str, str]]:
    obligations: list[dict[str, str]] = []
    seen_texts: set[str] = set()

    def add(source: str, kind: str, text: str) -> None:
        norm = fold_accents(text).lower().strip()
        if not norm or norm in seen_texts:
            return
        seen_texts.add(norm)
        obligations.append({"source": source, "kind": kind, "text": text})

    for step in uc.get("main_flow", []):
        add(f"S{step['step']:02d}", "step", step["action"])

    for pre_idx, pre in enumerate(uc.get("preconditions", []), start=1):
        cleaned_pre = re.sub(
            r"questo\s+caso\s+d['’]uso\s+estende\b.*$",
            "",
            pre,
            flags=re.IGNORECASE,
        ).strip()
        if not cleaned_pre:
            continue
        add(f"PRE{pre_idx:02d}", "precondition", cleaned_pre)

    for alt in uc.get("alternatives", []):
        add(alt["id"], "alternative", alt["condition"])

    for post_idx, post in enumerate(uc.get("postconditions", []), start=1):
        norm = fold_accents(post).lower()
        # Evita postcondizioni duplicate di flussi alternativi o rumorose se già coperte
        if any(norm in seen or seen in norm for seen in seen_texts if len(seen) > 15):
            continue
        # Ignora note di annullamento brevi non azionabili
        if norm.startswith("il cittadino non conferma"):
            continue
        add(f"POST{post_idx:02d}", "postcondition", post)

    for qr in uc.get("quality_reqs", []):
        add(qr["id"], "quality", qr["constraint"])

    return obligations


def _check_actor_conflicts(
    uc: dict, scoped_text_folded: str
) -> list[dict[str, str]]:
    discrepancies: list[dict[str, str]] = []
    primary_roles = [
        _actor_role_name(actor)
        for actor in uc.get("actors", {}).get("primary", [])
    ]
    secondary_roles = [
        _actor_role_name(actor)
        for actor in uc.get("actors", {}).get("secondary", [])
    ]

    for role in dict.fromkeys(primary_roles + secondary_roles):
        if role not in KNOWN_ACTOR_ROLES:
            continue
        excl_pattern = re.compile(
            rf"(?:senza\s+(?:alcun\s+invio[^.;\n]*|nessun[^.;\n]*)|"
            rf"esclude[^.;\n]*|non\s+invia[^.;\n]*)\b{re.escape(role)}\b"
        )
        if excl_pattern.search(scoped_text_folded):
            discrepancies.append(
                {
                    "kind": "ACTOR_EXCLUSION",
                    "severity": "CONTRADICTION",
                    "source": "ACTORS",
                    "message": (
                        f"Il requisito esclude esplicitamente il coinvolgimento "
                        f"dell'attore '{role}'."
                    ),
                }
            )

    for role in primary_roles:
        if role not in KNOWN_ACTOR_ROLES:
            continue
        if not re.search(rf"\b{re.escape(role)}\b", scoped_text_folded):
            other_subjects = [
                other
                for other in KNOWN_ACTOR_ROLES
                if other != role
                and re.search(
                    rf"\b(?:il|un|una)\s+{re.escape(other)}\s+"
                    rf"(?:autenticato|autenticata|puo|deve)",
                    scoped_text_folded,
                )
            ]
            if other_subjects:
                discrepancies.append(
                    {
                        "kind": "ACTOR_INVERSION",
                        "severity": "CONTRADICTION",
                        "source": "ACTORS",
                        "message": (
                            f"Inversione di attore autorizzato: il caso d'uso "
                            f"assegna il flusso principale a '{role}', mentre "
                            f"la specifica lo attribuisce a '{', '.join(other_subjects)}' "
                            f"senza menzionare '{role}'."
                        ),
                    }
                )
    return discrepancies


def _split_clauses(text: str) -> list[str]:
    return [
        clause.strip()
        for clause in re.split(r"[.;\n]+", text)
        if clause.strip()
    ]


def _check_clause_negation_conflicts(
    obligations: list[dict[str, str]],
    scoped_text_folded: str,
) -> tuple[list[dict[str, str]], set[str]]:
    """Rileva contraddizioni attive vs omissioni esplicite (es. 'senza richiedere...')."""
    contradictions: list[dict[str, str]] = []
    explicitly_omitted_stems: set[str] = set()

    clauses = _split_clauses(scoped_text_folded)
    for clause in clauses:
        omission_match = OMISSION_MARKER_RE.search(clause)
        if omission_match:
            tail = clause[omission_match.end() :]
            explicitly_omitted_stems.update(tokenize_stems(tail, drop_generic=True))

        contradiction_match = ACTIVE_CONTRADICTION_RE.search(clause)
        if contradiction_match:
            tail = clause[contradiction_match.start() :]
            tail_stems = set(tokenize_stems(tail, drop_generic=True))
            if not tail_stems:
                continue
            for obl in obligations:
                obl_folded = fold_accents(obl["text"]).lower()
                if ACTIVE_CONTRADICTION_RE.search(obl_folded):
                    continue
                obl_stems = set(tokenize_stems(obl_folded, drop_generic=True))
                overlap = [
                    s for s in tail_stems if _stem_matches(s, obl_stems)
                ]
                if len(overlap) >= 2 or (
                    "sportell" in tail_stems and _stem_matches("sportell", obl_stems)
                ):
                    contradictions.append(
                        {
                            "kind": "NEGATED_OBLIGATION",
                            "severity": "CONTRADICTION",
                            "source": obl["source"],
                            "message": (
                                f"Contraddizione rispetto a {obl['source']}: "
                                f"la specifica nega/esclude '{clause}'."
                            ),
                        }
                    )
                    break

    # Caso speciale modale: "esclusivamente/interamente online" vs "sportello"
    if re.search(
        r"\b(?:esclusivamente|interamente)\s+(?:online|telematic[oa])\b",
        scoped_text_folded,
    ):
        for obl in obligations:
            obl_stems = set(tokenize_stems(obl["text"], drop_generic=True))
            if _stem_matches("sportell", obl_stems):
                msg = (
                    f"Contraddizione modale rispetto a {obl['source']}: "
                    f"il caso d'uso prevede presentazione allo sportello, "
                    f"la specifica impone flusso esclusivamente online."
                )
                if not any(d["source"] == obl["source"] for d in contradictions):
                    contradictions.append(
                        {
                            "kind": "NEGATED_OBLIGATION",
                            "severity": "CONTRADICTION",
                            "source": obl["source"],
                            "message": msg,
                        }
                    )
                break

    return contradictions, explicitly_omitted_stems


def _evaluate_obligation(
    obligation: dict[str, str],
    scoped_requirements: list[Requirement],
    scoped_text_folded: str,
    positive_clauses_stems: set[str],
    explicitly_omitted_stems: set[str],
    nli_support_by_obl: dict[str, tuple[str, float]] | None = None,
) -> dict:
    obl_text = obligation["text"]
    obl_folded = fold_accents(obl_text).lower()
    kind = obligation["kind"]
    source = obligation["source"]

    # Controllo NLI se disponibile su candidati in-scope
    if nli_support_by_obl and source in nli_support_by_obl:
        req_id, ent_score = nli_support_by_obl[source]
    else:
        req_id, ent_score = "", 0.0

    # 1. Controllo specifico per errori / eccezioni (DatiErrati, duplicato/unicità)
    requires_dati_errati = "datierrati" in obl_folded or (
        "gia presente" in obl_folded and "sistema" in obl_folded
    )
    if requires_dati_errati and "datierrati" not in scoped_text_folded:
        if "duplicat" not in scoped_text_folded and "unicita" not in scoped_text_folded:
            return {
                **obligation,
                "status": "MISSING",
                "matched_requirement": None,
                "reason": "Gestione errore DatiErrati / verifica duplicato assente nella specifica.",
            }

    # 2. Controllo guardie / conferme esplicitamente omesse
    obl_stems_distinct = set(tokenize_stems(obl_folded, drop_generic=True))
    if explicitly_omitted_stems:
        omitted_hits = [
            s for s in obl_stems_distinct if _stem_matches(s, explicitly_omitted_stems)
        ]
        if omitted_hits and any(
            kw in omitted_hits for kw in ("conferm", "inizializz", "vincol")
        ):
            return {
                **obligation,
                "status": "MISSING",
                "matched_requirement": None,
                "reason": (
                    f"Condizione/passaggio esplicitamente omesso o non vincolato "
                    f"({', '.join(sorted(omitted_hits))})."
                ),
            }

    # 3. Controllo requisiti di qualità (QR-*): verifica vincoli numerici/formato + soggetto
    if kind == "quality":
        obl_no_charset = DIGIT_ALPHA_RE.sub(" ", CHARSET_BRACKET_RE.sub(" ", obl_folded))
        numbers = set(NUMBER_RE.findall(obl_no_charset))
        format_tokens = set(re.findall(r"\b(?:xxn+|gg/mm/aaaa|x@x\.x)\b", obl_folded))
        distinct_stems = [
            s
            for s in dict.fromkeys(tokenize_stems(obl_folded, drop_generic=True))
            if not s.isdigit() and len(s) >= 3
        ]
        matched_stems = [
            s for s in distinct_stems if _stem_matches(s, positive_clauses_stems)
        ]
        stem_ratio = len(matched_stems) / max(1, len(distinct_stems))
        missing_nums = [
            n for n in numbers if not re.search(rf"\b{re.escape(n)}\b", scoped_text_folded)
        ]
        missing_fmt = [f for f in format_tokens if f not in scoped_text_folded]

        min_stem_ratio = 0.25 if (numbers or format_tokens) and not missing_nums and not missing_fmt else 0.40
        if stem_ratio < min_stem_ratio or missing_nums or missing_fmt:
            missing_parts = []
            if stem_ratio < 0.45:
                missing_parts.append("soggetto/vincolo non trovato")
            if missing_nums:
                missing_parts.append(f"soglie numeriche mancanti: {', '.join(sorted(missing_nums))}")
            if missing_fmt:
                missing_parts.append(f"formati mancanti: {', '.join(sorted(missing_fmt))}")
            return {
                **obligation,
                "status": "MISSING",
                "matched_requirement": None,
                "reason": "; ".join(missing_parts),
            }
        return {
            **obligation,
            "status": "COVERED",
            "matched_requirement": scoped_requirements[0].id,
            "reason": "Vincolo di qualità riscontrato nei requisiti associati.",
        }

    # 4. Controllo passaggi / precondizioni / alternative
    # Caso speciale: guardia "non inizializzata" nel flusso principale
    if "non e stata inizializzata" in obl_folded or "non inizializzata" in obl_folded:
        if "senza vincoli sullo stato di inizializzazione" in scoped_text_folded or (
            "inizializz" not in scoped_text_folded
        ):
            return {
                **obligation,
                "status": "MISSING",
                "matched_requirement": None,
                "reason": "Guardia sullo stato non inizializzato della pratica assente o rimossa.",
            }

    # Caso speciale: richiesta esplicita di conferma utente (escluso il semplice tasto submit)
    if (
        "conferma" in obl_folded
        and "tasto di conferma" not in obl_folded
        and "conferm" not in positive_clauses_stems
    ):
        return {
            **obligation,
            "status": "MISSING",
            "matched_requirement": None,
            "reason": "Passaggio di conferma utente assente nei requisiti associati.",
        }

    # Copertura lessicale generale sui token distintivi dell'obbligo
    req_full_stems = set(tokenize_stems(scoped_text_folded, drop_generic=False))
    obl_all_stems = list(dict.fromkeys(tokenize_stems(obl_folded, drop_generic=False)))
    if not obl_all_stems:
        return {
            **obligation,
            "status": "COVERED",
            "matched_requirement": scoped_requirements[0].id,
            "reason": "Obbligo generico coperto dal requisito associato.",
        }

    matched = [s for s in obl_all_stems if _stem_matches(s, req_full_stems)]
    coverage = len(matched) / len(obl_all_stems)

    # Verifica migliore corrispondenza tra i requisiti scoped
    best_req_id = scoped_requirements[0].id
    best_req_cov = -1.0
    for req in scoped_requirements:
        rstems = set(
            tokenize_stems(
                f"{req.title} {effective_requirement_text(req.text)}",
                drop_generic=False,
            )
        )
        rcov = sum(1 for s in obl_all_stems if _stem_matches(s, rstems)) / len(obl_all_stems)
        if rcov > best_req_cov:
            best_req_cov = rcov
            best_req_id = req.id

    if coverage >= 0.40 or (ent_score >= 0.75):
        return {
            **obligation,
            "status": "COVERED",
            "matched_requirement": req_id or best_req_id,
            "reason": f"Copertura obbligo {coverage:.0%} su {req_id or best_req_id}.",
        }

    # Se è un'alternativa DatiErrati/ServizioNonDisponibile, controlla menzione diretta
    if "servizionondisponibile" in obl_folded and "servizionondisponibile" in scoped_text_folded:
        return {
            **obligation,
            "status": "COVERED",
            "matched_requirement": best_req_id,
            "reason": "Gestione ServizioNonDisponibile presente.",
        }

    return {
        **obligation,
        "status": "MISSING",
        "matched_requirement": None,
        "reason": f"Copertura insufficiente ({coverage:.0%}) nei requisiti associati.",
    }


def verify_use_case(
    uc: dict,
    requirements: list[Requirement],
    bm25: BM25,
    semantic_scores_by_req: dict[str, float] | None = None,
    scorer: EntailmentScorer | None = None,
    nli_threshold: float = 0.7,
) -> dict:
    """Verifica un singolo UC rispetto ai requisiti con scoping + regole + NLI opzionale."""
    scoped, all_scored = scope_requirements_for_uc(
        uc, requirements, bm25, semantic_scores_by_req=semantic_scores_by_req
    )

    if not scoped:
        best_candidate = all_scored[0] if all_scored else None
        obligations = _extract_obligations(uc)
        return {
            "uc_id": uc["id"],
            "uc_name": uc["name"],
            "status": "MISSING",
            "matched_requirements": [],
            "discrepancies": [
                {
                    "kind": "ORPHAN_USE_CASE",
                    "severity": "MISSING",
                    "source": uc["id"],
                    "message": (
                        "Nessun requisito nella specifica copre questo caso d'uso."
                        + (
                            f" (Candidato più vicino: {best_candidate.requirement.id} "
                            f"con score {best_candidate.alignment_score:.2f})"
                            if best_candidate
                            else ""
                        )
                    ),
                }
            ],
            "summary": {
                "obligations": len(obligations),
                "covered": 0,
                "missing": len(obligations),
                "contradictions": 0,
            },
            "obligations": [
                {
                    **obl,
                    "status": "MISSING",
                    "matched_requirement": None,
                    "reason": "Nessun requisito associato al caso d'uso.",
                }
                for obl in obligations
            ],
        }

    scoped_reqs = [item.requirement for item in scoped]
    scoped_text_raw = " ".join(
        f"{req.title}. {effective_requirement_text(req.text)}"
        for req in scoped_reqs
    )
    scoped_text_folded = fold_accents(DIGIT_ALPHA_RE.sub(" ", scoped_text_raw)).lower()

    obligations = _extract_obligations(uc)
    actor_discrepancies = _check_actor_conflicts(uc, scoped_text_folded)
    negation_discrepancies, omitted_stems = _check_clause_negation_conflicts(
        obligations, scoped_text_folded
    )

    # Clausole positive (escluse quelle con marker di omissione o negazione attiva)
    positive_clauses = [
        clause
        for clause in _split_clauses(scoped_text_folded)
        if not OMISSION_MARKER_RE.search(clause)
        and not ACTIVE_CONTRADICTION_RE.search(clause)
    ]
    positive_stems = set(
        tokenize_stems(" ".join(positive_clauses), drop_generic=True)
    )

    # NLI opzionale ristretto ai soli requisiti in-scope
    nli_support_by_obl: dict[str, tuple[str, float]] = {}
    nli_contradictions: list[dict[str, str]] = []
    if scorer is not None and obligations:
        pairs: list[tuple[str, str]] = []
        pair_meta: list[tuple[str, str]] = []
        for obl in obligations:
            for req in scoped_reqs:
                pairs.append((effective_requirement_text(req.text), obl["text"]))
                pair_meta.append((obl["source"], req.id))
        if pairs:
            fwd = scorer.score_many(pairs)
            rev = scorer.score_many([(h, p) for p, h in pairs])
            for idx, (obl_src, req_id) in enumerate(pair_meta):
                f_scores = fwd[idx]
                r_scores = rev[idx]
                if (
                    f_scores["entailment"] >= nli_threshold
                    and f_scores["entailment"] > f_scores["contradiction"]
                ):
                    prev = nli_support_by_obl.get(obl_src)
                    if prev is None or f_scores["entailment"] > prev[1]:
                        nli_support_by_obl[obl_src] = (req_id, f_scores["entailment"])
                elif (
                    f_scores["contradiction"] >= nli_threshold
                    and r_scores["contradiction"] >= nli_threshold
                    and f_scores["contradiction"] > f_scores["entailment"]
                    and r_scores["contradiction"] > r_scores["entailment"]
                ):
                    nli_contradictions.append(
                        {
                            "kind": "NLI_CONTRADICTION",
                            "severity": "CONTRADICTION",
                            "source": obl_src,
                            "message": (
                                f"Contraddizione NLI bidirezionale tra {req_id} "
                                f"e {obl_src}."
                            ),
                        }
                    )

    contradicted_sources = {
        d["source"] for d in negation_discrepancies + nli_contradictions
    }

    obligation_rows: list[dict] = []
    for obl in obligations:
        if obl["source"] in contradicted_sources:
            obligation_rows.append(
                {
                    **obl,
                    "status": "CONTRADICTION",
                    "matched_requirement": scoped_reqs[0].id,
                    "reason": "Contraddizione diretta rilevata nella specifica.",
                }
            )
            continue
        obligation_rows.append(
            _evaluate_obligation(
                obl,
                scoped_reqs,
                scoped_text_folded,
                positive_stems,
                omitted_stems,
                nli_support_by_obl=nli_support_by_obl,
            )
        )

    discrepancies = [*actor_discrepancies, *negation_discrepancies, *nli_contradictions]
    for row in obligation_rows:
        if row["status"] == "MISSING":
            discrepancies.append(
                {
                    "kind": "MISSING_QUALITY_REQ"
                    if row["kind"] == "quality"
                    else "MISSING_OBLIGATION",
                    "severity": "PARTIAL",
                    "source": row["source"],
                    "message": f"{row['source']} non coperto: {row['reason']}",
                }
            )

    covered_count = sum(1 for row in obligation_rows if row["status"] == "COVERED")
    missing_count = sum(1 for row in obligation_rows if row["status"] == "MISSING")
    contradiction_count = len(actor_discrepancies) + sum(
        1 for row in obligation_rows if row["status"] == "CONTRADICTION"
    )

    if contradiction_count > 0:
        overall = "CONTRADICTION"
    elif covered_count == 0 and missing_count > 0:
        overall = "MISSING"
    elif missing_count > 0:
        overall = "PARTIAL"
    else:
        overall = "COVERED"

    return {
        "uc_id": uc["id"],
        "uc_name": uc["name"],
        "status": overall,
        "matched_requirements": [
            {
                "id": item.requirement.id,
                "title": item.requirement.title,
                "alignment_score": item.alignment_score,
                "title_coverage": item.title_coverage,
                "bm25_score": item.bm25_score,
                "semantic_score": item.semantic_score,
            }
            for item in scoped
        ],
        "discrepancies": discrepancies,
        "summary": {
            "obligations": len(obligation_rows),
            "covered": covered_count,
            "missing": missing_count,
            "contradictions": contradiction_count,
        },
        "obligations": obligation_rows,
    }


def verify_traceability(
    use_cases: Sequence[dict],
    requirements: list[Requirement],
    encoder: Encoder | None = None,
    scorer: EntailmentScorer | None = None,
    nli_threshold: float = 0.7,
) -> dict:
    """Esegue la verifica bidirezionale completa UC <-> Requisiti."""
    if not requirements:
        raise ValueError("Il corpus dei requisiti non può essere vuoto")

    req_docs = [
        f"{req.title} {strip_extension_preamble(effective_requirement_text(req.text))}"
        for req in requirements
    ]
    bm25 = StemmedBM25(req_docs)

    semantic_matrix: dict[str, dict[str, float]] = {}
    if encoder is not None:
        retriever = HybridRetriever(
            [req.id for req in requirements],
            req_docs,
            encoder=encoder,
            lexical_weight=0.0,
        )
        for uc in use_cases:
            ranked = retriever.rank(_uc_query_text(uc), len(requirements))
            semantic_matrix[uc["id"]] = {
                str(item["id"]): float(item.get("semantic_score", 0.0))
                for item in ranked
            }

    uc_rows = [
        verify_use_case(
            uc,
            requirements,
            bm25,
            semantic_scores_by_req=semantic_matrix.get(uc["id"]),
            scorer=scorer,
            nli_threshold=nli_threshold,
        )
        for uc in use_cases
    ]

    traced_req_ids = {
        match["id"]
        for row in uc_rows
        for match in row["matched_requirements"]
    }
    untraced_requirements = [
        {
            "req_id": req.id,
            "title": req.title,
            "status": "GOLD_PLATING",
            "reason": "Requisito non collegato ad alcun caso d'uso analizzato.",
        }
        for req in requirements
        if req.id not in traced_req_ids
    ]

    status_counts = {status: 0 for status in STATUSES}
    for row in uc_rows:
        if row["status"] in status_counts:
            status_counts[row["status"]] += 1

    return {
        "summary": {
            "total_use_cases": len(uc_rows),
            "total_requirements": len(requirements),
            "traced_requirements": len(traced_req_ids),
            "untraced_requirements": len(untraced_requirements),
            "statuses": status_counts,
        },
        "use_cases": uc_rows,
        "untraced_requirements": untraced_requirements,
    }
