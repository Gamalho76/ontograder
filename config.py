"""Configurações globais e registro (auto-discovery) de minimundos."""

from __future__ import annotations

from pathlib import Path

from miniworlds.base_miniworld import (
    MODEL_ER,
    MODEL_ONTOUML,
    MiniworldConfig,
    discover_miniworlds,
)

BASE_DIR = Path(__file__).resolve().parent
MINIWORLDS_DIR = BASE_DIR / "miniworlds"

APP_TITLE = "AutoGrader ERD/OntoUML"
APP_SUBTITLE = "MVP - Avaliação de Modelos Conceituais"

MODEL_TYPES = {
    MODEL_ER: "Entidade-Relacionamento (ERDPlus)",
    MODEL_ONTOUML: "OntoUML (Visual Paradigm)",
}

MODEL_SHORT_NAMES = {
    MODEL_ER: "ER",
    MODEL_ONTOUML: "OntoUML",
}


def load_miniworlds() -> list[MiniworldConfig]:
    """Descobre os minimundos em ``miniworlds/miniworld_XX/`` ao iniciar a aplicação."""
    return discover_miniworlds(MINIWORLDS_DIR)
