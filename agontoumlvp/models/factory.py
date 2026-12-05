"""Constrói o modelo OntoUML a partir do JSON do Visual Paradigm e calcula a pontuação."""

from __future__ import annotations

from .entities import Entity

DEFAULT_WEIGHTS = {
    "kind": 10,
    "role": 30,
    "mediation": 20,
    "material": 30,
}

LABELS = {
    "kind": "Kinds",
    "role": "Roles",
    "mediation": "Mediations",
    "material": "Materials",
}


class Factory:

    def __init__(self, content, weights=None):
        if not isinstance(content, dict):
            raise ValueError("O arquivo não contém um objeto JSON válido.")

        self.content = content
        self.weights = {**DEFAULT_WEIGHTS, **(weights or {})}
        self.entities_list_init = []
        self.entities_list_final = []
        self.kinds_grade = 0
        self.roles_grade = 0
        self.mediations_grade = 0
        self.materials_grade = 0
        self.total_grade = 0

        self.define_elements()
        self.grader()

    # ------------------------------------------------------------------ parsing
    def define_elements(self):
        model = self.content.get("model")
        if not isinstance(model, dict) or not isinstance(model.get("contents"), list):
            raise ValueError(
                "O arquivo não parece ser um modelo OntoUML exportado do Visual Paradigm "
                "(esperado 'model.contents')."
            )

        self.entities_list_init = []
        for element in model["contents"]:
            if element.get("type") == "Generalization":
                continue
            self.entities_list_init.append(Entity(
                element.get("name"),
                element.get("type"),
                element.get("stereotype"),
                element.get("properties"),
            ))

        self.return_elements()

    def return_elements(self):
        self.entities_list_final = [
            entity for entity in self.entities_list_init if entity.stereotype != "datatype"
        ]

    # ------------------------------------------------------------------ scoring
    def _count(self, stereotype):
        return sum(1 for entity in self.entities_list_final if entity.stereotype == stereotype)

    def metrics(self):
        """Contagem e peso de cada quesito avaliado, na ordem de exibição."""
        return [
            {
                "key": key,
                "label": LABELS[key],
                "count": self._count(key),
                "weight": self.weights[key],
            }
            for key in ("kind", "role", "mediation", "material")
        ]

    def grader(self):
        self.kinds_grade = self._count("kind") * self.weights["kind"]
        self.roles_grade = self._count("role") * self.weights["role"]
        self.mediations_grade = self._count("mediation") * self.weights["mediation"]
        self.materials_grade = self._count("material") * self.weights["material"]
        self.total_grade = (
            self.kinds_grade + self.roles_grade + self.mediations_grade + self.materials_grade
        )
        return self.total_grade
