"""Esecuzione del convertitore: ``python toy-projects/eanci/converter <comando>``.

Il convertitore usa alcuni moduli del sidecar (schema, BM25): per questo la
radice del repository viene aggiunta al percorso di import.
"""

import sys
from pathlib import Path

_CONVERTER = Path(__file__).resolve().parent
sys.path[:0] = [str(_CONVERTER.parent), str(_CONVERTER.parents[2])]

from converter.pipeline import main  # noqa: E402

raise SystemExit(main())
