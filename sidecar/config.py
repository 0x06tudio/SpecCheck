"""Configurazione di progetto (``.speccheck/config.json``).

SpecCheck non conosce in anticipo il progetto che verifica: percorsi delle
sorgenti, pattern degli identificativi, lingua e alias degli attori sono
dichiarati in un file di configurazione creato da ``speccheck init`` nella
radice del progetto esterno. Tutti i valori hanno un default ragionevole,
quindi il file è facoltativo.
"""

from __future__ import annotations

import copy
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .ingest.requirements_markdown import DEFAULT_REQUIREMENT_ID, DEFAULT_USE_CASE_ID

WORKSPACE_DIR = ".speccheck"
CONFIG_FILE = "config.json"
CONFIG_SCHEMA_VERSION = "1.0"

DEFAULT_CONFIG: dict[str, Any] = {
    "schema_version": CONFIG_SCHEMA_VERSION,
    "project": {
        "name": None,
        # "auto" rileva la lingua dai documenti; valori ammessi: auto, it, en
        "language": "auto",
    },
    "paths": {
        # Diagrammi (.mmd/.puml/.xmi) e/o schede UC Markdown: file o cartella
        "use_cases": "docs/use_cases",
        # Cartella opzionale con schede UC-*.md che arricchiscono i diagrammi
        "docs": None,
        # File o cartella Markdown con le specifiche dei requisiti
        "requirements": "docs/requirements",
        # Cartella di lavoro (IR, report)
        "workspace": WORKSPACE_DIR,
    },
    "ids": {
        "use_case": DEFAULT_USE_CASE_ID,
        "requirement": DEFAULT_REQUIREMENT_ID,
    },
    "actors": {
        # es. {"pm": ["project manager", "responsabile di progetto"]}
        "aliases": {},
    },
    "verification": {
        "use_declared_traces": True,
        "nli_threshold": 0.7,
        "fail_on": ["CONTRADICTION", "MISSING", "PARTIAL", "GOLD_PLATING", "DANGLING_TRACE"],
    },
}


def _deep_merge(base: dict, override: dict) -> dict:
    merged = copy.deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


@dataclass
class ProjectConfig:
    data: dict[str, Any]
    root: Path
    path: Path | None = None

    @property
    def workspace(self) -> Path:
        return self.resolve(self.data["paths"].get("workspace") or WORKSPACE_DIR)

    def resolve(self, value: str | None) -> Path | None:
        if value is None:
            return None
        path = Path(value)
        return path if path.is_absolute() else (self.root / path)

    def path_setting(self, key: str) -> Path | None:
        return self.resolve(self.data["paths"].get(key))

    @property
    def language(self) -> str:
        return self.data["project"].get("language") or "auto"

    @property
    def use_case_id_pattern(self) -> str:
        return self.data["ids"].get("use_case") or DEFAULT_USE_CASE_ID

    @property
    def requirement_id_pattern(self) -> str:
        return self.data["ids"].get("requirement") or DEFAULT_REQUIREMENT_ID

    @property
    def actor_aliases(self) -> dict[str, list[str]]:
        return dict(self.data["actors"].get("aliases") or {})

    @property
    def verification(self) -> dict[str, Any]:
        return self.data["verification"]


def find_config(start: Path | None = None) -> Path | None:
    current = (start or Path.cwd()).resolve()
    for candidate in [current, *current.parents]:
        config_path = candidate / WORKSPACE_DIR / CONFIG_FILE
        if config_path.is_file():
            return config_path
    return None


def load_config(explicit: str | Path | None = None, start: Path | None = None) -> ProjectConfig:
    """Carica la configurazione esplicita o la prima trovata risalendo da ``start``."""
    if explicit:
        path = Path(explicit)
        if not path.is_file():
            raise FileNotFoundError(f"File di configurazione non trovato: {path}")
    else:
        path = find_config(start)
    if path is None:
        return ProjectConfig(copy.deepcopy(DEFAULT_CONFIG), (start or Path.cwd()).resolve(), None)
    raw = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(raw, dict):
        raise ValueError(f"Configurazione non valida (atteso oggetto JSON): {path}")
    data = _deep_merge(DEFAULT_CONFIG, raw)
    root = path.parent.parent if path.parent.name == WORKSPACE_DIR else path.parent
    return ProjectConfig(data, root.resolve(), path.resolve())


def default_config_for(
    project_name: str | None,
    use_cases: str | None = None,
    requirements: str | None = None,
    docs: str | None = None,
    language: str = "auto",
) -> dict[str, Any]:
    data = copy.deepcopy(DEFAULT_CONFIG)
    data["project"]["name"] = project_name
    data["project"]["language"] = language
    if use_cases:
        data["paths"]["use_cases"] = use_cases
    if requirements:
        data["paths"]["requirements"] = requirements
    if docs:
        data["paths"]["docs"] = docs
    return data
