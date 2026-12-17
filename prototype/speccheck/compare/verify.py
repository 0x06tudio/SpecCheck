"""Verifica strutturale, lessicale-semantica e opzionalmente NLI tra UC e requisiti.

Il motore è *project-agnostic*:

* le regole linguistiche (stopword, stemmer, sinonimi, marcatori di negazione,
  omissione, conferma, unicità, guardie di stato) provengono dal
  :class:`~speccheck.lang.Lexicon` della lingua rilevata o configurata;
* il vocabolario di dominio (ruoli degli attori, nomi dei casi d'uso e dei
  gestori di errore richiamati) è ricavato dal modello dei casi d'uso in
  ingresso, non da liste cablate;
* i collegamenti UC → requisiti dichiarati esplicitamente nella specifica
  (righe ``Fonte:``/``Source:``) hanno la precedenza su quelli inferiti.

Esiti per caso d'uso: ``COVERED``, ``PARTIAL``, ``CONTRADICTION``, ``MISSING``.
Esiti per requisito: ``GOLD_PLATING`` (nessun UC lo giustifica) e
``DANGLING_TRACE`` (dichiara un UC inesistente).
"""

from __future__ import annotations

import re
import unicodedata
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field

from ..ingest.requirements_markdown import Requirement
from ..lang import Lexicon, detect_language, get_lexicon
from ..lang.lexicon import ITALIAN
from ..retrieve.bm25 import BM25
from ..retrieve.hybrid import Encoder, HybridRetriever
from .entailment import EntailmentScorer

REPORT_SCHEMA_VERSION = "1.1"
STATUSES = ("COVERED", "PARTIAL", "CONTRADICTION", "MISSING")
REVIEW_STATUS = "NEEDS_REVIEW"
NLI_MARGIN = 0.05

EDITORIAL_NOTE_RE = re.compile(r"\*\([^)]*\)\.?\*")
CHARSET_BRACKET_RE = re.compile(r"\[[^\]]*\.\.[^\]]*\]")
CAMEL_RE = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")
DIGIT_ALPHA_RE = re.compile(r"(?<=\d)(?=[A-Za-z])")
TOKEN_RE = re.compile(r"[a-z0-9]+")
NUMBER_RE = re.compile(r"\b\d+\b")
DOTTED_REF_RE = re.compile(r"\b\d+(?:\.\d+)+\b")
NAMED_REF_RE = re.compile(r"`([^`]{3,60})`|\b([A-Z][a-z]+(?:[A-Z][a-z0-9]+)+)\b")
FORMAT_LITERAL_RE = re.compile(
    r"\b(?:x{1,3}n{3,}|[a-z]{1,4}/[a-z]{1,4}/[a-z]{2,4}|x@x\.x)\b"
)


# ---------------------------------------------------------------------------
# Normalizzazione e tokenizzazione
# ---------------------------------------------------------------------------


def fold_accents(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text)
    folded = "".join(ch for ch in normalized if not unicodedata.combining(ch))
    return re.sub(r"\be-?mail\b", "email", folded, flags=re.IGNORECASE)


def _compact(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", fold_accents(text).lower())


def effective_requirement_text(text: str) -> str:
    """Rimuove note editoriali tra *(...)* per evitare falsi match lessicali."""
    cleaned = EDITORIAL_NOTE_RE.sub(" ", text)
    return re.sub(r"\s+", " ", cleaned).strip()


def strip_extension_preamble(text: str, lexicon: Lexicon = ITALIAN) -> str:
    """Rimuove il preambolo 'A estensione di ...,' / 'As an extension of ...,'."""
    return lexicon.extension_preamble_re.sub("", text, count=1).strip()


def stem_token(token: str, lexicon: Lexicon = ITALIAN) -> str:
    if len(token) <= 4 or token.isdigit():
        return token
    for suffix in lexicon.suffixes:
        if token.endswith(suffix) and len(token) - len(suffix) >= 4:
            return token[: -len(suffix)]
    return token


def stem_it(token: str) -> str:
    """Compatibilità: stemmer italiano."""
    return stem_token(token, ITALIAN)


def tokenize_stems(
    text: str, drop_generic: bool = False, lexicon: Lexicon = ITALIAN
) -> list[str]:
    cleaned = CHARSET_BRACKET_RE.sub(" ", text)
    cleaned = DIGIT_ALPHA_RE.sub(" ", cleaned)
    folded = fold_accents(cleaned)
    folded = CAMEL_RE.sub(" ", folded).lower()
    stems: list[str] = []
    for raw in TOKEN_RE.findall(folded):
        if len(raw) <= 1 or raw in lexicon.stopwords:
            continue
        if drop_generic and raw in lexicon.generic_tokens:
            continue
        stems.append(stem_token(raw, lexicon))
    return stems


class StemmedBM25(BM25):
    """BM25 basato sugli stessi stem usati nella verifica."""

    def __init__(
        self,
        documents: list[str],
        k1: float = 1.5,
        b: float = 0.75,
        lexicon: Lexicon = ITALIAN,
    ) -> None:
        self.lexicon = lexicon
        self.tokens = [
            tokenize_stems(document, drop_generic=False, lexicon=lexicon)
            for document in documents
        ]
        self.k1 = k1
        self.b = b
        self.n = len(self.tokens)
        self.avgdl = sum(len(tokens) for tokens in self.tokens) / max(1, self.n)
        self.tf = [Counter(tokens) for tokens in self.tokens]
        self.df = Counter()
        for tokens in self.tokens:
            self.df.update(set(tokens))


def _stem_matches(stem: str, target_stems: set[str], lexicon: Lexicon = ITALIAN) -> bool:
    candidates = {stem} | set(lexicon.synonyms.get(stem, ()))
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
    return cleaned.replace("-", " ").replace("_", " ").strip()


# ---------------------------------------------------------------------------
# Contesto di verifica ricavato dal modello in ingresso
# ---------------------------------------------------------------------------


def canonical_uc_key(uc_id: str) -> str:
    """Chiave di confronto tollerante: ``UC-01`` == ``UC01`` == ``uc_1``."""
    key = re.sub(r"[^A-Z0-9.]", "", uc_id.upper())
    return re.sub(r"(?<![0-9])0+(?=\d)", "", key)


@dataclass
class VerificationContext:
    lexicon: Lexicon
    actor_roles: tuple[str, ...]
    actor_aliases: dict[str, tuple[str, ...]] = field(default_factory=dict)
    named_refs: dict[str, str] = field(default_factory=dict)
    known_uc_keys: set[str] = field(default_factory=set)
    requirement_df: Counter = field(default_factory=Counter)

    def role_patterns(self, role: str) -> list[str]:
        names = [role, *self.actor_aliases.get(role, ())]
        return [re.escape(fold_accents(name).lower()) for name in names if name]


def build_context(
    use_cases: Sequence[dict],
    requirements: Sequence[Requirement],
    lexicon: Lexicon,
    actor_aliases: dict[str, Iterable[str]] | None = None,
    known_use_cases: Sequence[dict] | None = None,
) -> VerificationContext:
    model = list(known_use_cases or use_cases)
    roles: list[str] = []
    for uc in model:
        for actor in uc.get("actors", {}).get("primary", []) + uc.get("actors", {}).get(
            "secondary", []
        ):
            role = _actor_role_name(actor)
            if role and role not in roles and role not in {"sistema", "system"}:
                roles.append(role)

    named: dict[str, str] = {}
    for uc in model:
        name = uc.get("name", "")
        if name and re.search(r"[a-z][A-Z]", name):
            named[_compact(name)] = name
        texts = [step["action"] for step in uc.get("main_flow", [])]
        texts += [alt["condition"] for alt in uc.get("alternatives", [])]
        texts += list(uc.get("postconditions", []))
        for text in texts:
            for match in NAMED_REF_RE.finditer(text):
                token = match.group(1) or match.group(2)
                if token and re.search(r"[a-z][A-Z]", token):
                    named[_compact(token)] = token

    aliases = {
        _actor_role_name(role): tuple(
            fold_accents(alias).lower() for alias in values
        )
        for role, values in (actor_aliases or {}).items()
    }
    known = {canonical_uc_key(uc["id"]) for uc in model}
    for uc in model:
        known.update(canonical_uc_key(t) for t in uc.get("includes", []))
        known.update(canonical_uc_key(t) for t in uc.get("extends", []))
    return VerificationContext(
        lexicon=lexicon,
        actor_roles=tuple(roles),
        actor_aliases=aliases,
        named_refs=named,
        known_uc_keys=known,
    )


def _uc_query_text(uc: dict) -> str:
    name_expanded = CAMEL_RE.sub(" ", fold_accents(uc["name"]))
    actors = " ".join(
        _actor_role_name(a)
        for a in uc.get("actors", {}).get("primary", [])
        + uc.get("actors", {}).get("secondary", [])
    )
    steps = " ".join(step["action"] for step in uc.get("main_flow", []))
    quals = " ".join(qr["constraint"] for qr in uc.get("quality_reqs", []))
    posts = " ".join(uc.get("postconditions", []))
    description = uc.get("description") or ""
    return f"{name_expanded} {name_expanded} {actors} {description} {steps} {quals} {posts}"


def _requirement_document(req: Requirement, lexicon: Lexicon) -> str:
    return f"{req.title} {strip_extension_preamble(effective_requirement_text(req.text), lexicon)}"


# ---------------------------------------------------------------------------
# Scoping: quali requisiti riguardano il caso d'uso
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ScopedCandidate:
    requirement: Requirement
    alignment_score: float
    title_coverage: float
    body_name_coverage: float
    quality_overlap: float
    bm25_score: float
    semantic_score: float | None
    link_origin: str = "inferred"


def _score_candidates(
    uc: dict,
    requirements: list[Requirement],
    bm25: BM25,
    semantic_scores_by_req: dict[str, float] | None,
    lexicon: Lexicon,
) -> tuple[list[tuple[float, ScopedCandidate]], set[str]]:
    name_stems = list(
        dict.fromkeys(tokenize_stems(uc["name"], drop_generic=False, lexicon=lexicon))
    )
    if not name_stems:
        return [], set()

    name_weights = {stem: max(bm25.idf(stem), 0.5) for stem in name_stems}
    total_name_weight = sum(name_weights.values()) or 1.0

    quality_text = " ".join(qr["constraint"] for qr in uc.get("quality_reqs", []))
    quality_stems = set(tokenize_stems(quality_text, drop_generic=True, lexicon=lexicon))
    primary_roles = {
        _actor_role_name(actor) for actor in uc.get("actors", {}).get("primary", [])
    }
    uc_query_tokens = tokenize_stems(_uc_query_text(uc), drop_generic=False, lexicon=lexicon)

    raw_bm25 = [bm25.score(uc_query_tokens, idx) for idx in range(len(requirements))]
    max_bm25 = max(raw_bm25) if raw_bm25 else 0.0

    scored: list[tuple[float, ScopedCandidate]] = []
    for idx, req in enumerate(requirements):
        eff_text = effective_requirement_text(req.text)
        primary_body = strip_extension_preamble(eff_text, lexicon)

        title_stems = set(tokenize_stems(req.title, drop_generic=False, lexicon=lexicon))
        primary_stems = set(
            tokenize_stems(f"{req.title} {primary_body}", drop_generic=False, lexicon=lexicon)
        )
        full_stems = set(
            tokenize_stems(f"{req.title} {eff_text}", drop_generic=True, lexicon=lexicon)
        )

        title_cov = sum(
            weight
            for stem, weight in name_weights.items()
            if _stem_matches(stem, title_stems, lexicon)
        ) / total_name_weight
        body_cov = sum(
            weight
            for stem, weight in name_weights.items()
            if _stem_matches(stem, primary_stems, lexicon)
        ) / total_name_weight
        body_stem_hits = sum(
            1 for stem in name_stems if _stem_matches(stem, primary_stems, lexicon)
        )
        body_stem_fraction = body_stem_hits / len(name_stems)

        qual_overlap = 0.0
        if quality_stems:
            hits = sum(1 for stem in quality_stems if _stem_matches(stem, full_stems, lexicon))
            qual_overlap = hits / len(quality_stems)

        bm25_val = raw_bm25[idx]
        bm25_norm = (bm25_val / max_bm25) if max_bm25 > 0 else 0.0
        sem_val = (
            semantic_scores_by_req.get(req.id) if semantic_scores_by_req is not None else None
        )

        actor_bonus = 0.0
        req_folded = fold_accents(f"{req.title} {eff_text}").lower()
        if primary_roles and any(
            re.search(rf"\b{re.escape(role)}", req_folded) for role in primary_roles
        ):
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
    return scored, quality_stems


def scope_requirements_for_uc(
    uc: dict,
    requirements: list[Requirement],
    bm25: BM25,
    semantic_scores_by_req: dict[str, float] | None = None,
    lexicon: Lexicon = ITALIAN,
) -> tuple[list[ScopedCandidate], list[ScopedCandidate]]:
    """Seleziona i requisiti pertinenti al caso d'uso (supporta 1-a-molti)."""
    scored, quality_stems = _score_candidates(
        uc, requirements, bm25, semantic_scores_by_req, lexicon
    )
    if not scored:
        return [], []
    all_candidates = [cand for _, cand in scored]

    eligible: list[ScopedCandidate] = []
    for body_frac, cand in scored:
        if cand.bm25_score <= 0 and (cand.semantic_score is None or cand.semantic_score < 0.5):
            continue
        is_primary_topic = (
            cand.title_coverage >= 0.45
            or (
                cand.body_name_coverage >= 0.65
                and (cand.title_coverage > 0 or body_frac >= 0.75)
            )
            or (cand.semantic_score is not None and cand.semantic_score >= 0.62)
        )
        is_quality_companion = bool(quality_stems) and (
            (
                cand.quality_overlap >= 0.45
                and (cand.title_coverage >= 0.25 or cand.body_name_coverage >= 0.40)
            )
            # vincolo di qualità riportato quasi alla lettera in un requisito non funzionale
            or (cand.requirement.is_nonfunctional and cand.quality_overlap >= 0.75)
        )
        if is_primary_topic or is_quality_companion:
            eligible.append(cand)

    if not eligible:
        return [], all_candidates

    top = eligible[0]
    scoped: list[ScopedCandidate] = [top]
    for cand in eligible[1:]:
        if cand.requirement.is_nonfunctional or cand.requirement.id.upper().startswith("RNF"):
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


# ---------------------------------------------------------------------------
# Obblighi del caso d'uso e regole di confronto
# ---------------------------------------------------------------------------


def _extract_obligations(uc: dict, lexicon: Lexicon = ITALIAN) -> list[dict[str, str]]:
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
        cleaned_pre = lexicon.extends_note_re.sub("", pre).strip()
        if not cleaned_pre:
            continue
        add(f"PRE{pre_idx:02d}", "precondition", cleaned_pre)

    for alt in uc.get("alternatives", []):
        add(alt["id"], "alternative", alt["condition"])

    for post_idx, post in enumerate(uc.get("postconditions", []), start=1):
        norm = fold_accents(post).lower()
        # Postcondizioni che ripetono flussi alternativi già considerati
        if any(norm in seen or seen in norm for seen in seen_texts if len(seen) > 15):
            continue
        # Annullamento/mancata conferma dell'utente: non è un obbligo verificabile
        if lexicon.cancel_note_re.search(norm):
            continue
        add(f"POST{post_idx:02d}", "postcondition", post)

    for qr in uc.get("quality_reqs", []):
        add(qr["id"], "quality", qr["constraint"])

    return obligations


def _role_mentioned(ctx: VerificationContext, role: str, text: str) -> bool:
    return any(
        re.search(rf"\b{pattern}s?\b", text) for pattern in ctx.role_patterns(role)
    )


def _check_actor_conflicts(
    uc: dict, scoped_text_folded: str, ctx: VerificationContext
) -> list[dict[str, str]]:
    lexicon = ctx.lexicon
    discrepancies: list[dict[str, str]] = []
    primary_roles = [
        _actor_role_name(actor) for actor in uc.get("actors", {}).get("primary", [])
    ]
    secondary_roles = [
        _actor_role_name(actor) for actor in uc.get("actors", {}).get("secondary", [])
    ]

    for role in dict.fromkeys(primary_roles + secondary_roles):
        if role not in ctx.actor_roles:
            continue
        for pattern in ctx.role_patterns(role):
            excl_pattern = re.compile(lexicon.actor_exclusion_template.replace("{role}", pattern))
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
                break

    for role in primary_roles:
        if role not in ctx.actor_roles:
            continue
        if _role_mentioned(ctx, role, scoped_text_folded):
            continue
        other_subjects = [
            other
            for other in ctx.actor_roles
            if other != role
            and any(
                re.search(lexicon.actor_subject_template.replace("{role}", pattern), scoped_text_folded)
                for pattern in ctx.role_patterns(other)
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
    return [clause.strip() for clause in re.split(r"[.;\n]+", text) if clause.strip()]


def _check_clause_negation_conflicts(
    obligations: list[dict[str, str]],
    scoped_text_folded: str,
    ctx: VerificationContext,
) -> tuple[list[dict[str, str]], set[str]]:
    """Rileva contraddizioni attive vs omissioni esplicite (es. 'senza richiedere...')."""
    lexicon = ctx.lexicon
    contradictions: list[dict[str, str]] = []
    explicitly_omitted_stems: set[str] = set()
    flagged_sources: set[str] = set()

    for clause in _split_clauses(scoped_text_folded):
        omission_match = lexicon.omission_marker_re.search(clause)
        if omission_match:
            tail = clause[omission_match.end() :]
            explicitly_omitted_stems.update(
                tokenize_stems(tail, drop_generic=True, lexicon=lexicon)
            )

        contradiction_match = lexicon.active_contradiction_re.search(clause)
        if not contradiction_match:
            continue
        tail = clause[contradiction_match.start() :]
        tail_stems = set(tokenize_stems(tail, drop_generic=True, lexicon=lexicon))
        if not tail_stems:
            continue
        for obl in obligations:
            if obl["source"] in flagged_sources:
                continue
            obl_folded = fold_accents(obl["text"]).lower()
            if lexicon.active_contradiction_re.search(obl_folded):
                continue
            obl_stems = set(tokenize_stems(obl_folded, drop_generic=True, lexicon=lexicon))
            overlap = [s for s in tail_stems if _stem_matches(s, obl_stems, lexicon)]
            distinctive = [
                s for s in overlap if len(s) >= 6 and ctx.requirement_df.get(s, 0) <= 1
            ]
            if len(overlap) >= 2 or distinctive:
                flagged_sources.add(obl["source"])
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
    return contradictions, explicitly_omitted_stems


def _named_refs_in(text: str, ctx: VerificationContext, own_name: str = "") -> list[str]:
    """Elementi nominati citati esplicitamente (CamelCase o `codice`) nell'obbligo."""
    own = _compact(own_name)
    refs: list[str] = []
    for match in NAMED_REF_RE.finditer(text):
        key = _compact(match.group(1) or match.group(2) or "")
        if key and key != own and key in ctx.named_refs and key not in refs:
            refs.append(key)
    return refs


def _guard_stems(obl_folded: str, lexicon: Lexicon) -> list[str]:
    stems: list[str] = []
    for match in lexicon.negated_state_re.finditer(obl_folded):
        word = next((group for group in match.groups() if group), None)
        if word:
            stems.append(stem_token(word, lexicon))
    return stems


def _result(obligation: dict, status: str, req: str | None, reason: str) -> dict:
    base = {k: v for k, v in obligation.items() if k != "uc_name"}
    return {**base, "status": status, "matched_requirement": req, "reason": reason}


def _evaluate_obligation(
    obligation: dict[str, str],
    scoped_requirements: list[Requirement],
    scoped_text_folded: str,
    positive_clauses_stems: set[str],
    explicitly_omitted_stems: set[str],
    ctx: VerificationContext,
    nli_support_by_obl: dict[str, tuple[str, float]] | None = None,
) -> dict:
    lexicon = ctx.lexicon
    obl_text = obligation["text"]
    obl_folded = fold_accents(obl_text).lower()
    kind = obligation["kind"]
    source = obligation["source"]
    spec_compact = re.sub(r"[^a-z0-9]", "", scoped_text_folded)
    first_req = scoped_requirements[0].id

    if nli_support_by_obl and source in nli_support_by_obl:
        req_id, ent_score = nli_support_by_obl[source]
    else:
        req_id, ent_score = "", 0.0

    # 1. Controlli di unicità e riferimenti a elementi nominati (gestori di errore,
    #    casi d'uso inclusi): se il caso d'uso li cita, la specifica deve citarli.
    refs = _named_refs_in(obl_text, ctx, obligation.get("uc_name", ""))
    if lexicon.uniqueness_obligation_re.search(obl_folded) and not lexicon.uniqueness_spec_re.search(
        scoped_text_folded
    ):
        return _result(
            obligation,
            "MISSING",
            None,
            "Verifica di unicità/duplicato prevista dal caso d'uso assente nella specifica.",
        )
    missing_refs = [ref for ref in refs if ref not in spec_compact]
    if missing_refs and not lexicon.uniqueness_spec_re.search(scoped_text_folded):
        names = ", ".join(ctx.named_refs[ref] for ref in missing_refs)
        return _result(
            obligation,
            "MISSING",
            None,
            f"Gestione '{names}' richiamata dal caso d'uso assente nella specifica.",
        )

    # 2. Guardie, conferme o vincoli esplicitamente omessi dalla specifica
    obl_stems_distinct = set(tokenize_stems(obl_folded, drop_generic=True, lexicon=lexicon))
    guard_stems = _guard_stems(obl_folded, lexicon)
    if explicitly_omitted_stems:
        omitted_hits = [
            s for s in obl_stems_distinct if _stem_matches(s, explicitly_omitted_stems, lexicon)
        ]
        key_stems = set(lexicon.confirm_stems) | set(lexicon.constraint_stems) | set(guard_stems)
        if omitted_hits and any(
            hit == key or hit.startswith(key) or key.startswith(hit)
            for hit in omitted_hits
            for key in key_stems
        ):
            return _result(
                obligation,
                "MISSING",
                None,
                "Condizione/passaggio esplicitamente omesso o non vincolato "
                f"({', '.join(sorted(omitted_hits))}).",
            )

    # 3. Requisiti di qualità: vincoli numerici/formato + soggetto
    if kind == "quality":
        obl_no_charset = DIGIT_ALPHA_RE.sub(" ", CHARSET_BRACKET_RE.sub(" ", obl_folded))
        numbers = set(NUMBER_RE.findall(obl_no_charset))
        format_tokens = set(FORMAT_LITERAL_RE.findall(obl_folded))
        distinct_stems = [
            s
            for s in dict.fromkeys(tokenize_stems(obl_folded, drop_generic=True, lexicon=lexicon))
            if not s.isdigit() and len(s) >= 3
        ]
        matched_stems = [
            s for s in distinct_stems if _stem_matches(s, positive_clauses_stems, lexicon)
        ]
        stem_ratio = len(matched_stems) / max(1, len(distinct_stems))
        missing_nums = [
            n for n in numbers if not re.search(rf"\b{re.escape(n)}\b", scoped_text_folded)
        ]
        missing_fmt = [f for f in format_tokens if f not in scoped_text_folded]

        min_stem_ratio = (
            0.25 if (numbers or format_tokens) and not missing_nums and not missing_fmt else 0.40
        )
        if stem_ratio < min_stem_ratio or missing_nums or missing_fmt:
            missing_parts = []
            if stem_ratio < 0.45:
                missing_parts.append("soggetto/vincolo non trovato")
            if missing_nums:
                missing_parts.append(
                    f"soglie numeriche mancanti: {', '.join(sorted(missing_nums))}"
                )
            if missing_fmt:
                missing_parts.append(f"formati mancanti: {', '.join(sorted(missing_fmt))}")
            return _result(obligation, "MISSING", None, "; ".join(missing_parts))
        return _result(
            obligation,
            "COVERED",
            first_req,
            "Vincolo di qualità riscontrato nei requisiti associati.",
        )

    # 4a. Riferimenti puntuali (es. "data format 6.4", "sezione 3.2") assenti nella specifica
    dotted_refs = [ref for ref in DOTTED_REF_RE.findall(obl_folded)]
    missing_dotted = [ref for ref in dotted_refs if ref not in scoped_text_folded]
    if dotted_refs and len(missing_dotted) == len(dotted_refs):
        return _result(
            obligation,
            "MISSING",
            None,
            f"Riferimento puntuale assente nella specifica: {', '.join(missing_dotted)}.",
        )

    # 4. Guardie di stato negate ("non ancora approvata", "not yet approved")
    spec_stems_all = set(tokenize_stems(scoped_text_folded, drop_generic=False, lexicon=lexicon))
    for guard in guard_stems:
        if guard in explicitly_omitted_stems or not _stem_matches(guard, spec_stems_all, lexicon):
            return _result(
                obligation,
                "MISSING",
                None,
                f"Guardia di stato ('{guard}…') assente o rimossa nella specifica.",
            )

    # 5. Conferma esplicita dell'utente (escluso il semplice tasto di invio)
    if (
        lexicon.confirm_word_re.search(obl_folded)
        and not lexicon.confirm_button_re.search(obl_folded)
        and not any(
            stem in positive_clauses_stems
            or any(p.startswith(stem) for p in positive_clauses_stems)
            for stem in lexicon.confirm_stems
        )
    ):
        return _result(
            obligation,
            "MISSING",
            None,
            "Passaggio di conferma utente assente nei requisiti associati.",
        )

    # 6. Copertura lessicale generale sui token distintivi dell'obbligo
    obl_all_stems = list(
        dict.fromkeys(tokenize_stems(obl_folded, drop_generic=False, lexicon=lexicon))
    )
    if not obl_all_stems:
        return _result(
            obligation, "COVERED", first_req, "Obbligo generico coperto dal requisito associato."
        )

    matched = [s for s in obl_all_stems if _stem_matches(s, spec_stems_all, lexicon)]
    coverage = len(matched) / len(obl_all_stems)

    best_req_id = first_req
    best_req_cov = -1.0
    for req in scoped_requirements:
        rstems = set(
            tokenize_stems(
                f"{req.title} {effective_requirement_text(req.text)}",
                drop_generic=False,
                lexicon=lexicon,
            )
        )
        rcov = sum(1 for s in obl_all_stems if _stem_matches(s, rstems, lexicon)) / len(
            obl_all_stems
        )
        if rcov > best_req_cov:
            best_req_cov = rcov
            best_req_id = req.id

    if coverage >= 0.40 or ent_score >= 0.75:
        return _result(
            obligation,
            "COVERED",
            req_id or best_req_id,
            f"Copertura obbligo {coverage:.0%} su {req_id or best_req_id}.",
        )

    # Alternative che delegano a un elemento nominato citato anche dalla specifica
    if refs and all(ref in spec_compact for ref in refs):
        names = ", ".join(ctx.named_refs[ref] for ref in refs)
        return _result(obligation, "COVERED", best_req_id, f"Gestione {names} presente.")

    return _result(
        obligation,
        "MISSING",
        None,
        f"Copertura insufficiente ({coverage:.0%}) nei requisiti associati.",
    )


# ---------------------------------------------------------------------------
# Verifica di un caso d'uso e della specifica completa
# ---------------------------------------------------------------------------


def _orphan_row(uc: dict, all_scored: list[ScopedCandidate], lexicon: Lexicon) -> dict:
    best_candidate = all_scored[0] if all_scored else None
    obligations = _extract_obligations(uc, lexicon)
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
            _result(obl, "MISSING", None, "Nessun requisito associato al caso d'uso.")
            for obl in obligations
        ],
    }


def _declared_candidates(
    uc: dict,
    requirements: list[Requirement],
    all_scored: list[ScopedCandidate],
) -> list[ScopedCandidate]:
    key = canonical_uc_key(uc["id"])
    by_id = {cand.requirement.id: cand for cand in all_scored}
    declared: list[ScopedCandidate] = []
    for req in requirements:
        if any(canonical_uc_key(t) == key for t in req.traces):
            base = by_id.get(req.id)
            if base is None:
                base = ScopedCandidate(req, 0.0, 0.0, 0.0, 0.0, 0.0, None)
            declared.append(
                ScopedCandidate(
                    requirement=base.requirement,
                    alignment_score=base.alignment_score,
                    title_coverage=base.title_coverage,
                    body_name_coverage=base.body_name_coverage,
                    quality_overlap=base.quality_overlap,
                    bm25_score=base.bm25_score,
                    semantic_score=base.semantic_score,
                    link_origin="declared",
                )
            )
    declared.sort(
        key=lambda c: (c.requirement.is_nonfunctional, -c.alignment_score)
    )
    return declared


def verify_use_case(
    uc: dict,
    requirements: list[Requirement],
    bm25: BM25,
    semantic_scores_by_req: dict[str, float] | None = None,
    scorer: EntailmentScorer | None = None,
    nli_threshold: float = 0.7,
    context: VerificationContext | None = None,
    use_declared_traces: bool = True,
) -> dict:
    """Verifica un singolo UC rispetto ai requisiti con scoping + regole + NLI opzionale."""
    lexicon = getattr(bm25, "lexicon", ITALIAN)
    ctx = context or build_context([uc], requirements, lexicon)
    if not ctx.requirement_df and hasattr(bm25, "df"):
        ctx.requirement_df = bm25.df

    scoped, all_scored = scope_requirements_for_uc(
        uc, requirements, bm25, semantic_scores_by_req=semantic_scores_by_req, lexicon=lexicon
    )
    trace_notes: list[dict[str, str]] = []
    if use_declared_traces and any(req.traces for req in requirements):
        declared = _declared_candidates(uc, requirements, all_scored)
        if declared:
            declared_ids = {c.requirement.id for c in declared}
            for cand in declared:
                if cand.alignment_score < 0.15 and cand.bm25_score <= 0:
                    trace_notes.append(
                        {
                            "kind": "SUSPICIOUS_TRACE",
                            "severity": REVIEW_STATUS,
                            "source": cand.requirement.id,
                            "message": (
                                f"{cand.requirement.id} dichiara di derivare da {uc['id']} "
                                "ma il contenuto non ha termini in comune con il caso d'uso: "
                                "verificare il collegamento."
                            ),
                        }
                    )
            for cand in scoped:
                if cand.requirement.id not in declared_ids and not cand.requirement.traces:
                    trace_notes.append(
                        {
                            "kind": "UNDECLARED_TRACE",
                            "severity": REVIEW_STATUS,
                            "source": cand.requirement.id,
                            "message": (
                                f"{cand.requirement.id} sembra coprire {uc['id']} ma non lo "
                                "dichiara tra le fonti."
                            ),
                        }
                    )
            scoped = declared
        else:
            scoped = [c for c in scoped if not c.requirement.traces]

    if not scoped:
        row = _orphan_row(uc, all_scored, lexicon)
        row["discrepancies"].extend(trace_notes)
        return row

    scoped_reqs = [item.requirement for item in scoped]
    scoped_text_raw = " ".join(
        f"{req.title}. {effective_requirement_text(req.text)}" for req in scoped_reqs
    )
    scoped_text_folded = fold_accents(DIGIT_ALPHA_RE.sub(" ", scoped_text_raw)).lower()

    obligations = _extract_obligations(uc, lexicon)
    actor_discrepancies = _check_actor_conflicts(uc, scoped_text_folded, ctx)
    negation_discrepancies, omitted_stems = _check_clause_negation_conflicts(
        obligations, scoped_text_folded, ctx
    )

    positive_clauses = [
        clause
        for clause in _split_clauses(scoped_text_folded)
        if not lexicon.omission_marker_re.search(clause)
        and not lexicon.active_contradiction_re.search(clause)
    ]
    positive_stems = set(
        tokenize_stems(" ".join(positive_clauses), drop_generic=True, lexicon=lexicon)
    )

    # NLI opzionale ristretto ai soli requisiti in-scope
    nli_support_by_obl: dict[str, tuple[str, float]] = {}
    if scorer is not None and obligations:
        pairs: list[tuple[str, str]] = []
        pair_meta: list[tuple[str, str]] = []
        for obl in obligations:
            for req in scoped_reqs:
                pairs.append((effective_requirement_text(req.text), obl["text"]))
                pair_meta.append((obl["source"], req.id))
        if pairs:
            fwd = scorer.score_many(pairs)
            for idx, (obl_src, req_id) in enumerate(pair_meta):
                f_scores = fwd[idx]
                if (
                    f_scores["entailment"] >= nli_threshold
                    and f_scores["entailment"] > f_scores["contradiction"]
                    and f_scores["entailment"] > f_scores["neutral"]
                    and f_scores["entailment"]
                    - max(f_scores["contradiction"], f_scores["neutral"])
                    >= NLI_MARGIN
                ):
                    prev = nli_support_by_obl.get(obl_src)
                    if prev is None or f_scores["entailment"] > prev[1]:
                        nli_support_by_obl[obl_src] = (req_id, f_scores["entailment"])
    contradicted_sources = {d["source"] for d in negation_discrepancies}

    obligation_rows: list[dict] = []
    for obl in obligations:
        if obl["source"] in contradicted_sources:
            obligation_rows.append(
                _result(
                    obl,
                    "CONTRADICTION",
                    scoped_reqs[0].id,
                    "Contraddizione diretta rilevata nella specifica.",
                )
            )
            continue
        obligation_rows.append(
            _evaluate_obligation(
                {**obl, "uc_name": uc["name"]},
                scoped_reqs,
                scoped_text_folded,
                positive_stems,
                omitted_stems,
                ctx,
                nli_support_by_obl=nli_support_by_obl,
            )
        )

    discrepancies = [*actor_discrepancies, *negation_discrepancies]
    for row in obligation_rows:
        if row["status"] == "MISSING":
            discrepancies.append(
                {
                    "kind": "MISSING_QUALITY_REQ" if row["kind"] == "quality" else "MISSING_OBLIGATION",
                    "severity": "PARTIAL",
                    "source": row["source"],
                    "message": f"{row['source']} non coperto: {row['reason']}",
                }
            )
    discrepancies.extend(trace_notes)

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
                "link_origin": item.link_origin,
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


def resolve_language(
    language: str | None,
    use_cases: Sequence[dict],
    requirements: Sequence[Requirement],
) -> str:
    if language and language != "auto":
        return language
    samples: list[str] = []
    for uc in use_cases:
        samples.append(uc.get("name", ""))
        samples.extend(step["action"] for step in uc.get("main_flow", []))
    samples.extend(f"{req.title} {req.text}" for req in requirements)
    return detect_language(samples)


def verify_traceability(
    use_cases: Sequence[dict],
    requirements: list[Requirement],
    encoder: Encoder | None = None,
    scorer: EntailmentScorer | None = None,
    nli_threshold: float = 0.7,
    language: str | None = "auto",
    actor_aliases: dict[str, Iterable[str]] | None = None,
    known_use_cases: Sequence[dict] | None = None,
    use_declared_traces: bool = True,
) -> dict:
    """Esegue la verifica bidirezionale completa UC <-> Requisiti."""
    if not requirements:
        raise ValueError("Il corpus dei requisiti non può essere vuoto")

    lang_code = resolve_language(language, use_cases, requirements)
    lexicon = get_lexicon(lang_code)

    req_docs = [_requirement_document(req, lexicon) for req in requirements]
    bm25 = StemmedBM25(req_docs, lexicon=lexicon)
    ctx = build_context(
        use_cases,
        requirements,
        lexicon,
        actor_aliases=actor_aliases,
        known_use_cases=known_use_cases,
    )
    ctx.requirement_df = bm25.df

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
                str(item["id"]): float(item.get("semantic_score", 0.0)) for item in ranked
            }

    uc_rows = [
        verify_use_case(
            uc,
            requirements,
            bm25,
            semantic_scores_by_req=semantic_matrix.get(uc["id"]),
            scorer=scorer,
            nli_threshold=nli_threshold,
            context=ctx,
            use_declared_traces=use_declared_traces,
        )
        for uc in use_cases
    ]

    traced_req_ids = {match["id"] for row in uc_rows for match in row["matched_requirements"]}
    analyzed_keys = {canonical_uc_key(uc["id"]) for uc in use_cases}

    dangling: list[dict] = []
    untraced_requirements: list[dict] = []
    for req in requirements:
        unknown = [t for t in req.traces if canonical_uc_key(t) not in ctx.known_uc_keys]
        if use_declared_traces and unknown:
            dangling.append(
                {
                    "req_id": req.id,
                    "title": req.title,
                    "status": "DANGLING_TRACE",
                    "unknown_use_cases": unknown,
                    "reason": (
                        "Il requisito dichiara casi d'uso inesistenti nel modello: "
                        + ", ".join(unknown)
                        + "."
                    ),
                }
            )
        if req.id in traced_req_ids:
            continue
        if use_declared_traces and req.traces and len(unknown) == len(req.traces):
            continue  # già segnalato come traccia pendente
        declares_out_of_scope = use_declared_traces and any(
            canonical_uc_key(t) in ctx.known_uc_keys and canonical_uc_key(t) not in analyzed_keys
            for t in req.traces
        )
        if declares_out_of_scope:
            continue
        untraced_requirements.append(
            {
                "req_id": req.id,
                "title": req.title,
                "status": "GOLD_PLATING",
                "reason": "Requisito non collegato ad alcun caso d'uso analizzato.",
            }
        )

    status_counts = {status: 0 for status in STATUSES}
    for row in uc_rows:
        if row["status"] in status_counts:
            status_counts[row["status"]] += 1

    covered_ucs = status_counts["COVERED"]
    total_ucs = len(uc_rows)
    traced_ucs = sum(1 for row in uc_rows if row["matched_requirements"])
    return {
        "schema_version": REPORT_SCHEMA_VERSION,
        "language": lang_code,
        "summary": {
            "total_use_cases": total_ucs,
            "total_requirements": len(requirements),
            "traced_requirements": len(traced_req_ids),
            "untraced_requirements": len(untraced_requirements),
            "dangling_traces": len(dangling),
            "declared_traces": sum(1 for req in requirements if req.traces),
            "use_cases_with_requirements": traced_ucs,
            "coverage_ratio": round(covered_ucs / total_ucs, 4) if total_ucs else 0.0,
            "traceability_ratio": round(traced_ucs / total_ucs, 4) if total_ucs else 0.0,
            "statuses": status_counts,
        },
        "use_cases": uc_rows,
        "untraced_requirements": untraced_requirements,
        "dangling_traces": dangling,
    }
