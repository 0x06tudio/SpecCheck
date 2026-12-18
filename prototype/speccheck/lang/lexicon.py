"""Lessici per lingua (italiano, inglese) e rilevamento automatico della lingua.

Ogni :class:`Lexicon` descrive *come* si esprimono in una lingua i concetti
generici che il motore di verifica deve riconoscere (negazioni, omissioni
esplicite, conferme dell'utente, controlli di unicità, guardie di stato...).
Nessun valore qui dentro dipende da un progetto specifico: i termini di
dominio (attori, nomi dei casi d'uso, gestori di errore) vengono ricavati a
runtime dal modello dei casi d'uso analizzato.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Iterable, Pattern


@dataclass(frozen=True)
class Lexicon:
    code: str
    name: str
    stopwords: frozenset[str]
    suffixes: tuple[str, ...]
    synonyms: dict[str, frozenset[str]]
    generic_tokens: frozenset[str]
    # Marcatori di contraddizione attiva ("senza inviare", "never", ...)
    active_contradiction_re: Pattern[str]
    # Marcatori di omissione esplicita ("senza richiedere", "without further confirmation")
    omission_marker_re: Pattern[str]
    # Preambolo dei requisiti che estendono un altro requisito/caso d'uso
    extension_preamble_re: Pattern[str]
    # Nota "questo caso d'uso estende ..." nelle precondizioni
    extends_note_re: Pattern[str]
    # Postcondizioni non azionabili (annullamento/mancata conferma dell'utente)
    cancel_note_re: Pattern[str]
    # Guardia di stato negata: cattura il participio ("non ancora approvata")
    negated_state_re: Pattern[str]
    # Concetto "conferma esplicita dell'utente"
    confirm_word_re: Pattern[str]
    confirm_button_re: Pattern[str]
    confirm_stems: frozenset[str]
    # Concetto "vincolo" (usato per riconoscere omissioni dichiarate)
    constraint_stems: frozenset[str]
    # Concetto "unicità / duplicato"
    uniqueness_obligation_re: Pattern[str]
    uniqueness_spec_re: Pattern[str]
    # Modelli per i conflitti sugli attori ({role} viene sostituito)
    actor_exclusion_template: str
    actor_subject_template: str
    # Etichette di sezione nelle schede UC Markdown
    section_aliases: dict[str, tuple[str, ...]] = field(default_factory=dict)
    # Etichette dei metadati di tracciamento nei requisiti
    trace_labels: tuple[str, ...] = ()
    # Parole che indicano un requisito non funzionale nel titolo di sezione
    nonfunctional_markers: tuple[str, ...] = ()


def _re(pattern: str) -> Pattern[str]:
    return re.compile(pattern, re.IGNORECASE)


def _syn(mapping: dict[str, Iterable[str]]) -> dict[str, frozenset[str]]:
    return {key: frozenset(values) for key, values in mapping.items()}


ITALIAN = Lexicon(
    code="it",
    name="italiano",
    stopwords=frozenset(
        {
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
    ),
    suffixes=(
        "azione", "azioni", "izione", "izioni", "amento", "amenti", "imento",
        "imenti", "mente", "abile", "abili", "ibile", "ibili", "ienza", "enza",
        "anza", "aggio", "eggi", "ificare", "izzare", "arne", "erle", "irlo",
        "arsi", "ersi", "irsi", "iscono", "isce", "isco", "are", "ere", "ire",
        "ato", "ata", "ati", "ate", "uto", "uta", "uti", "ute", "ito", "ita",
        "iti", "ite", "ando", "endo", "iche", "ichi", "ico", "ica", "ici",
        "ori", "ore", "trice", "trici", "tà", "ta", "e", "i", "o", "a",
    ),
    synonyms=_syn(
        {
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
    ),
    generic_tokens=frozenset(
        {
            "sistema", "utente", "modulo", "procedura", "operazione", "comando",
            "form", "vista", "maschera", "campo", "campi", "dati", "dato",
            "stringa", "carattere", "caratteri", "lunghezza", "formato", "format",
            "minore", "maggiore", "uguale", "esistere", "ben", "contiene", "composto",
            "composta", "presente", "autenticato", "autenticata", "guasti", "tecnici",
            "errore", "errori",
        }
    ),
    active_contradiction_re=_re(
        r"\b(?:senza\s+(?:inviare|alcun\s+invio|necessita\s+di)|vieta|vietat[oa]|"
        r"esclude|non\s+invia|mai)\b"
    ),
    omission_marker_re=_re(
        r"\b(?:senza\s+(?:richiedere|ulteriori\s+conferme|vincoli)|nessun\s+vincolo)\b"
    ),
    extension_preamble_re=_re(
        r"^\s*a\s+estensione\s+(?:di|del|della|dell'|dei|degli|delle)\s+[^,.;:]+[,;:]\s*"
    ),
    extends_note_re=_re(r"questo\s+caso\s+d['’]uso\s+estende\b.*$"),
    cancel_note_re=_re(r"^\s*(?:il|l['’]|la)\s*\w+\s+non\s+conferma\b"),
    negated_state_re=_re(
        r"\bnon\s+(?:e\s+)?(?:(?:ancora|gia)\s+)?(?:stat[oaie]\s+)?(\w{5,}(?:at[oaie]|it[oaie]))\b"
    ),
    confirm_word_re=_re(r"\bconferma"),
    confirm_button_re=_re(r"\btasto\s+di\s+conferma\b"),
    confirm_stems=frozenset({"conferm"}),
    constraint_stems=frozenset({"vincol"}),
    uniqueness_obligation_re=_re(r"\bgia\s+(?:present|registrat|esistent)\w*"),
    uniqueness_spec_re=_re(r"duplicat|unicita|univoc"),
    actor_exclusion_template=(
        r"(?:senza\s+(?:alcun\s+invio[^.;\n]*|nessun[^.;\n]*)|"
        r"esclude[^.;\n]*|non\s+invia[^.;\n]*)\b{role}\b"
    ),
    actor_subject_template=(
        r"\b(?:il|un|una|l')\s*{role}\s+(?:autenticato|autenticata|puo|deve)"
    ),
    section_aliases={
        "actors": ("attori",),
        "preconditions": ("precondizioni", "pre-condizioni"),
        "main_flow": ("flusso principale", "scenario principale", "flusso base"),
        "alternatives": ("relazioni", "alternativi", "scenari alternativi", "estensioni"),
        "postconditions": ("postcondizioni", "post-condizioni"),
        "quality": ("qualità", "qualita", "requisiti di qualità"),
        "notes": ("note",),
        "description": ("descrizione",),
        "primary": ("principali", "principale", "attore principale", "attori principali"),
        "secondary": ("secondari", "secondario", "attore secondario", "attori secondari"),
        "system": ("sistema",),
        "include": ("include", "inclusioni"),
        "extend": ("estende", "estensione di"),
    },
    trace_labels=(
        "fonte", "fonti", "origine", "casi d'uso", "caso d'uso", "uc", "tracciato da",
        "deriva da", "riferimenti",
    ),
    nonfunctional_markers=("non funzional", "qualit", "vincol"),
)


ENGLISH = Lexicon(
    code="en",
    name="english",
    stopwords=frozenset(
        {
            "the", "a", "an", "of", "to", "in", "on", "for", "with", "by", "at", "from",
            "and", "or", "is", "are", "be", "been", "being", "was", "were", "it", "its",
            "this", "that", "these", "those", "as", "into", "onto", "than", "then",
            "if", "when", "where", "which", "who", "whom", "whose", "what", "while",
            "not", "no", "nor", "can", "could", "may", "might", "must", "shall",
            "should", "will", "would", "has", "have", "had", "do", "does", "did",
            "his", "her", "their", "them", "they", "he", "she", "him", "own", "any",
            "all", "each", "every", "some", "such", "only", "also", "either", "neither",
            "via", "through", "use", "case", "system", "able", "allowed", "within",
            "after", "before", "until", "upon", "about", "other", "another", "same",
            "without", "there", "here", "both", "so", "just", "very", "i", "e", "g",
            "ie", "eg", "etc", "one", "per", "my", "your", "our", "me", "we", "you",
        }
    ),
    suffixes=(
        "ational", "ations", "ation", "ements", "ement", "ments", "ment", "nesses",
        "ness", "ities", "ity", "ings", "ing", "ically", "ally", "edly", "ies",
        "ied", "ers", "er", "ed", "es", "ly", "s", "e",
    ),
    synonyms=_syn(
        {
            "enter": {"insert", "input", "type", "provid", "fill"},
            "insert": {"enter", "input"},
            "input": {"enter", "insert", "type"},
            "provid": {"enter", "supply"},
            "delet": {"remov", "eras"},
            "remov": {"delet"},
            "view": {"display", "show", "list", "present", "see"},
            "display": {"view", "show", "present"},
            "show": {"display", "view"},
            "present": {"display", "show", "view"},
            "notif": {"messag", "alert", "email"},
            "messag": {"notif"},
            "send": {"transmit", "forward"},
            "sav": {"stor", "record", "persist"},
            "stor": {"sav", "record", "persist"},
            "record": {"stor", "sav", "log"},
            "edit": {"modif", "updat", "chang"},
            "modif": {"edit", "updat", "chang"},
            "updat": {"edit", "modif", "chang"},
            "creat": {"add", "regist"},
            "add": {"creat", "regist"},
            "select": {"choos", "pick"},
            "choos": {"select", "pick"},
            "prompt": {"ask", "request"},
            "search": {"find", "look"},
        }
    ),
    generic_tokens=frozenset(
        {
            "system", "user", "users", "module", "procedure", "operation", "command",
            "form", "view", "page", "screen", "field", "fields", "data", "value",
            "values", "string", "character", "characters", "length", "format",
            "less", "greater", "equal", "exist", "exists", "contains", "present",
            "authenticated", "error", "errors", "information", "appropriate",
        }
    ),
    active_contradiction_re=_re(
        r"\b(?:without\s+(?:sending|any\s+(?:notification|message|email)|notifying|the\s+need\s+to|needing\s+to)|"
        r"forbid(?:s|den)?|prohibit(?:s|ed)?|excludes?|does\s+not\s+(?:send|notify)|never)\b"
    ),
    omission_marker_re=_re(
        r"\b(?:without\s+(?:requiring|asking\s+for|further\s+confirmation|any\s+confirmation|"
        r"constraints?|restrictions?|checking)|no\s+(?:constraint|restriction)s?\s+(?:on|about))\b"
    ),
    extension_preamble_re=_re(r"^\s*as\s+an?\s+extension\s+(?:of|to)\s+[^,.;:]+[,;:]\s*"),
    extends_note_re=_re(r"this\s+use\s+case\s+extends\b.*$"),
    cancel_note_re=_re(r"\b(?:does\s+not|doesn't|did\s+not)\s+confirm\b"),
    negated_state_re=_re(
        r"\b(?:has|have|is|are)\s+not\s+(?:yet\s+|already\s+)?(?:been\s+)?(\w{4,}ed)\b|\bnot\s+yet\s+(\w{4,}ed)\b"
    ),
    confirm_word_re=_re(r"\bconfirm"),
    confirm_button_re=_re(r"\bconfirm(?:ation)?\s+button\b"),
    confirm_stems=frozenset({"confirm"}),
    constraint_stems=frozenset({"constraint", "restrict"}),
    uniqueness_obligation_re=_re(r"\balready\s+(?:exist|present|register)\w*|\bsame\s+\w+\s+name\b"),
    uniqueness_spec_re=_re(r"duplicat|uniq|already\s+exist|same\s+\w+\s+name"),
    actor_exclusion_template=(
        r"(?:without\s+(?:any\s+)?(?:involving|notifying|sending\s+[^.;\n]*\bto)[^.;\n]*|"
        r"excludes?[^.;\n]*|does\s+not\s+(?:send|notify)[^.;\n]*|no\s+)\b{role}s?\b"
    ),
    actor_subject_template=(
        r"\b(?:the|a|an|any)\s+(?:authenticated\s+|logged[- ]in\s+)?{role}s?\s+"
        r"(?:can|must|shall|may|is\s+able|chooses|enters)"
    ),
    section_aliases={
        "actors": ("actors", "actor"),
        "preconditions": ("preconditions", "pre-conditions", "precondition"),
        "main_flow": ("main flow", "main success scenario", "basic flow", "main scenario", "flow"),
        "alternatives": (
            "alternative", "alternatives", "alternative flows", "extensions", "exceptions",
            "relations",
        ),
        "postconditions": ("postconditions", "post-conditions", "postcondition"),
        "quality": ("quality", "quality requirements", "constraints"),
        "notes": ("notes",),
        "description": ("description", "summary"),
        "primary": ("primary", "primary actor", "primary actors"),
        "secondary": ("secondary", "secondary actor", "secondary actors", "supporting"),
        "system": ("system",),
        "include": ("include", "includes"),
        "extend": ("extend", "extends"),
    },
    trace_labels=(
        "source", "sources", "origin", "traces", "traces to", "use case", "use cases",
        "uc", "derived from", "references", "satisfies",
    ),
    nonfunctional_markers=("non-functional", "non functional", "quality", "constraint"),
)

LEXICONS: dict[str, Lexicon] = {"it": ITALIAN, "en": ENGLISH}


_WORD_RE = re.compile(r"[a-zà-ÿ']+", re.IGNORECASE)


def detect_language(texts: Iterable[str], default: str = "it") -> str:
    """Riconosce la lingua prevalente contando le stopword di ogni profilo."""
    scores = {code: 0 for code in LEXICONS}
    for text in texts:
        for word in _WORD_RE.findall(text.lower()):
            for code, lexicon in LEXICONS.items():
                if word in lexicon.stopwords and len(word) > 1:
                    scores[code] += 1
    best = max(scores, key=lambda code: scores[code])
    if scores[best] == 0:
        return default
    return best


def get_lexicon(code: str) -> Lexicon:
    try:
        return LEXICONS[code]
    except KeyError as exc:  # pragma: no cover - messaggio esplicito
        supported = ", ".join(sorted(LEXICONS))
        raise ValueError(f"Lingua non supportata: {code} (supportate: {supported})") from exc
