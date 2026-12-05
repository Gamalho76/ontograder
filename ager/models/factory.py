"""Constrói o modelo ER a partir do JSON do ERDPlus e calcula a pontuação.

Suporta os dois formatos de exportação do ERDPlus:
  * antigo: ``{"shapes": [...], "connectors": [...]}``
  * novo (React Flow): ``{"data": {"nodes": [...], "edges": [...]}}``
"""

from __future__ import annotations

from .attributes import Attribute
from .entities import Entity
from .relationships import Relationship
from .slots import Slot

DEFAULT_WEIGHTS = {
    "entities": 20,
    "relationships": 30,
    "attributes": 10,
}

LABELS = {
    "entities": "Entidades",
    "relationships": "Relacionamentos",
    "attributes": "Atributos",
}


class Factory:

    def __init__(self, content, weights=None):
        if not isinstance(content, dict):
            raise ValueError("O arquivo não contém um objeto JSON válido.")

        self.content = content
        self.weights = {**DEFAULT_WEIGHTS, **(weights or {})}
        self.entities_list = []
        self.attributes_list = []
        self.slots_list = []
        self.relationships_list = []
        self.entities_grade = 0
        self.relationships_grade = 0
        self.attributes_grade = 0
        self.total_grade = 0

        self.define_elements()
        self.insert_attributes_list()
        self.grader()

    # ------------------------------------------------------------------ parsing
    def define_elements(self):
        if "shapes" in self.content:
            self._parse_legacy_format()
        elif isinstance(self.content.get("data"), dict) and "nodes" in self.content["data"]:
            self._parse_reactflow_format()
        else:
            raise ValueError(
                "O arquivo não parece ser um modelo ER exportado do ERDPlus "
                "(esperado 'shapes' ou 'data.nodes')."
            )

    def _parse_legacy_format(self):
        for element in self.content["shapes"]:
            details = element.get("details", {})
            kind = element.get("type")

            if kind == "Entity":
                self.entities_list.append(Entity(
                    details.get("name", ""),
                    details.get("type", "regular"),
                    details.get("isDisjointed", True),
                    details.get("isTotalSpecialization", True),
                    details.get("isSubtype", False),
                    details.get("supertypeEntityId"),
                    details.get("id"),
                ))

            elif kind == "Attribute":
                self.attributes_list.append(Attribute(
                    details.get("name", ""),
                    details.get("isDerived", False),
                    details.get("isMultivalued", False),
                    details.get("isOptional", False),
                    details.get("isComposite", False),
                    details.get("isUnique", False),
                    details.get("id"),
                ))

            elif kind == "Relationship":
                rel_slots = []
                for slot in details.get("slots", []):
                    slot_obj = Slot(
                        slot.get("slotIndex"),
                        slot.get("minimum"),
                        slot.get("maximum"),
                        slot.get("participation"),
                        slot.get("cardinality"),
                        slot.get("role"),
                        slot.get("entityId"),
                    )
                    self.slots_list.append(slot_obj)
                    rel_slots.append(slot_obj)
                self.relationships_list.append(Relationship(
                    details.get("name", ""),
                    details.get("isIdentifying", False),
                    details.get("id"),
                    rel_slots,
                ))

        # Liga cada atributo à sua entidade pelos conectores.
        for attribute in self.attributes_list:
            for connector in self.content.get("connectors", []):
                if connector.get("type") == "Connector" and attribute.att_id == connector.get("source"):
                    attribute.att_destination = connector.get("destination")

    def _parse_reactflow_format(self):
        nodes = self.content["data"].get("nodes", [])

        for node in nodes:
            kind = node.get("type")
            data = node.get("data", {})

            if kind == "Entity":
                self.entities_list.append(Entity(
                    data.get("label", ""),
                    str(data.get("type", "regular")).lower(),
                    True,
                    True,
                    False,
                    None,
                    node.get("id"),
                ))

            elif kind == "Attribute":
                types = data.get("types", {})
                if not isinstance(types, dict):
                    types = {}
                attribute = Attribute(
                    data.get("label", ""),
                    types.get("Derived", False),
                    types.get("Multivalued", False),
                    types.get("Optional", False),
                    types.get("Composite", False),
                    types.get("Unique", False),
                    node.get("id"),
                )
                # A entidade proprietária vem direto do parentId.
                attribute.att_destination = node.get("parentId", "")
                self.attributes_list.append(attribute)

            elif kind == "Relationship":
                rel_slots = []
                for index, key in enumerate(("sourceEntityDetails", "targetEntityDetails")):
                    side = data.get(key)
                    if not side:
                        continue
                    minimum = side.get("minCardinality", "")
                    maximum = side.get("maxCardinality", "")
                    slot_obj = Slot(
                        index,
                        minimum,
                        maximum,
                        str(minimum).lower(),
                        str(maximum).lower(),
                        "",
                        side.get("id", ""),
                    )
                    self.slots_list.append(slot_obj)
                    rel_slots.append(slot_obj)
                self.relationships_list.append(Relationship(
                    data.get("label", ""),
                    data.get("isIdentifying", False),
                    node.get("id"),
                    rel_slots,
                ))

    def insert_attributes_list(self):
        for entity in self.entities_list:
            entity.attributes = [
                att for att in self.attributes_list if att.att_destination == entity.ent_id
            ]

    # ------------------------------------------------------------------ scoring
    def metrics(self):
        """Contagem e peso de cada quesito avaliado, na ordem de exibição."""
        counts = {
            "entities": len(self.entities_list),
            "relationships": len(self.relationships_list),
            "attributes": len(self.attributes_list),
        }
        return [
            {
                "key": key,
                "label": LABELS[key],
                "count": counts[key],
                "weight": self.weights[key],
            }
            for key in ("entities", "relationships", "attributes")
        ]

    def grader(self):
        self.entities_grade = len(self.entities_list) * self.weights["entities"]
        self.relationships_grade = len(self.relationships_list) * self.weights["relationships"]
        self.attributes_grade = len(self.attributes_list) * self.weights["attributes"]
        self.total_grade = self.entities_grade + self.relationships_grade + self.attributes_grade
        return self.total_grade
