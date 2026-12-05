"""Contrato de minimundo: cada pasta ``miniworlds/miniworld_XX/`` vira um MiniworldConfig."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

MODEL_ER = "er"
MODEL_ONTOUML = "ontouml"

_FOLDER_PATTERN = re.compile(r"^miniworld_(\d+)$")


@dataclass(frozen=True)
class MiniworldConfig:
    id: str
    name: str
    description_path: str | None = None
    golden_er_path: str | None = None
    golden_ontouml_path: str | None = None
    # {"er": {"entities": 20, ...}, "ontouml": {"kind": 10, ...}} - opcional (rubric.json)
    rubric_weights: dict[str, dict[str, float]] = field(default_factory=dict)

    def golden_path(self, model_type: str) -> str | None:
        return {
            MODEL_ER: self.golden_er_path,
            MODEL_ONTOUML: self.golden_ontouml_path,
        }.get(model_type)

    def weights_for(self, model_type: str) -> dict[str, float] | None:
        return self.rubric_weights.get(model_type) or None

    @property
    def available_models(self) -> list[str]:
        return [
            model
            for model in (MODEL_ER, MODEL_ONTOUML)
            if self.golden_path(model)
        ]


def _read_title(description_path: Path, fallback: str) -> str:
    try:
        for line in description_path.read_text(encoding="utf-8-sig").splitlines():
            if line.strip():
                return line.strip()
    except OSError:
        pass
    return fallback


def _read_weights(rubric_path: Path) -> dict[str, dict[str, float]]:
    try:
        data = json.loads(rubric_path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def discover_miniworlds(root: str | Path) -> list[MiniworldConfig]:
    """Varre ``root`` e devolve um MiniworldConfig por pasta ``miniworld_NN`` válida."""
    root = Path(root)
    if not root.is_dir():
        return []

    configs: list[MiniworldConfig] = []
    folders = sorted(
        (p for p in root.iterdir() if p.is_dir() and _FOLDER_PATTERN.match(p.name)),
        key=lambda p: int(_FOLDER_PATTERN.match(p.name).group(1)),
    )

    for folder in folders:
        number = int(_FOLDER_PATTERN.match(folder.name).group(1))
        description = folder / "description.txt"
        golden_er = folder / "golden_er.json"
        golden_onto = folder / "golden_ontouml.json"
        rubric = folder / "rubric.json"

        if not golden_er.is_file() and not golden_onto.is_file():
            continue  # pasta ainda sem gabarito: não aparece na UI

        title = _read_title(description, fallback=folder.name)
        configs.append(
            MiniworldConfig(
                id=folder.name,
                name=f"Minimundo {number}: {title}",
                description_path=str(description) if description.is_file() else None,
                golden_er_path=str(golden_er) if golden_er.is_file() else None,
                golden_ontouml_path=str(golden_onto) if golden_onto.is_file() else None,
                rubric_weights=_read_weights(rubric) if rubric.is_file() else {},
            )
        )

    return configs
