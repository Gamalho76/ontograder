"""Abordagem 1: avaliação estrutural quantitativa (adaptador ER / OntoUML).

Encapsula os pacotes ``ager`` (ER/ERDPlus) e ``agontoumlvp`` (OntoUML/Visual Paradigm)
atrás de uma interface única, para que a UI não dependa de nenhum deles.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Mapping

from ager.models.factory import Factory as ERFactory
from agontoumlvp.models.factory import Factory as OntoUMLFactory
from domain.parsers.json_loader import (
    ModelFileError,
    load_json_bytes,
    load_json_file,
)

MODEL_ER = "er"
MODEL_ONTOUML = "ontouml"

_FACTORIES: dict[str, Callable[..., Any]] = {
    MODEL_ER: ERFactory,
    MODEL_ONTOUML: OntoUMLFactory,
}

_MODEL_NAMES = {
    MODEL_ER: "ER (ERDPlus)",
    MODEL_ONTOUML: "OntoUML (Visual Paradigm)",
}


class EvaluationError(Exception):
    """Falha esperada na avaliação, com mensagem pronta para o usuário."""


@dataclass(frozen=True)
class MetricResult:
    key: str
    label: str
    weight: int
    golden_count: int
    student_count: int

    @property
    def golden_points(self) -> int:
        return self.golden_count * self.weight

    @property
    def student_points(self) -> int:
        return self.student_count * self.weight

    @property
    def percent(self) -> float:
        """Atingimento do quesito em relação ao gabarito (100 se o gabarito não o exige)."""
        if self.golden_points == 0:
            return 100.0
        return self.student_points / self.golden_points * 100


@dataclass(frozen=True)
class StructuralResult:
    model_type: str
    metrics: tuple[MetricResult, ...]
    golden_total: int
    student_total: int
    score: float  # 0.0 - 1.0

    @property
    def percent(self) -> int:
        return int(round(self.score * 100))


def grade_calculator(base: int, test: int) -> float:
    """Razão simétrica entre as notas: penaliza tanto falta quanto excesso de elementos."""
    if test == 0:
        return 0.0
    return min(base, test) / max(base, test)


def _build(model_type: str, content: Any, weights: Mapping[str, int] | None, who: str):
    factory = _FACTORIES.get(model_type)
    if factory is None:
        raise EvaluationError(f"Tipo de modelo desconhecido: {model_type!r}.")
    try:
        return factory(content, weights=dict(weights) if weights else None)
    except ValueError as exc:
        raise EvaluationError(f"{who}: {exc}") from exc
    except (KeyError, TypeError, AttributeError) as exc:
        raise EvaluationError(
            f"{who}: estrutura inesperada para {_MODEL_NAMES[model_type]} ({type(exc).__name__}: {exc})."
        ) from exc


def evaluate_structural(
    model_type: str,
    golden_path: str | Path,
    student: bytes | str | Path,
    weights: Mapping[str, int] | None = None,
) -> StructuralResult:
    """Compara o arquivo do aluno com o gabarito do professor.

    ``student`` pode ser o conteúdo bruto (``bytes``) ou o caminho do arquivo.
    ``weights`` sobrescreve os pesos padrão do quesito (rubrica do minimundo).
    """
    try:
        golden_content = load_json_file(golden_path)
    except ModelFileError as exc:
        raise EvaluationError(f"Gabarito: {exc}") from exc

    try:
        student_content = (
            load_json_bytes(student) if isinstance(student, bytes) else load_json_file(student)
        )
    except ModelFileError as exc:
        raise EvaluationError(f"Arquivo do aluno: {exc}") from exc

    golden = _build(model_type, golden_content, weights, "Gabarito")
    student_model = _build(model_type, student_content, weights, "Arquivo do aluno")

    if golden.total_grade == 0:
        raise EvaluationError(
            f"O gabarito não possui elementos pontuáveis para {_MODEL_NAMES[model_type]}."
        )

    metrics = tuple(
        MetricResult(
            key=g["key"],
            label=g["label"],
            weight=g["weight"],
            golden_count=g["count"],
            student_count=s["count"],
        )
        for g, s in zip(golden.metrics(), student_model.metrics())
    )

    return StructuralResult(
        model_type=model_type,
        metrics=metrics,
        golden_total=golden.total_grade,
        student_total=student_model.total_grade,
        score=grade_calculator(golden.total_grade, student_model.total_grade),
    )
