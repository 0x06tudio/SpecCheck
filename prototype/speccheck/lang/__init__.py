"""Profili linguistici (lessici) usati dal motore di confronto.

Il motore di verifica non contiene parole di dominio cablate: stopword,
stemmer, sinonimi e marcatori di negazione/omissione dipendono solo dalla
lingua dei documenti e sono raccolti in un :class:`Lexicon`. Aggiungere una
lingua significa aggiungere un profilo in :mod:`speccheck.lang.lexicon`.
"""

from .lexicon import LEXICONS, Lexicon, detect_language, get_lexicon

__all__ = ["LEXICONS", "Lexicon", "detect_language", "get_lexicon"]
