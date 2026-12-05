class Entity:

    def __init__(self, name, ent_type, is_disjointed, is_total_specialization, is_subtype, supertype_entity_id,
                 ent_id, attributes=None):
        self.name = name
        self.ent_type = ent_type
        self.is_disjointed = is_disjointed
        self.is_total_specialization = is_total_specialization
        self.is_subtype = is_subtype
        self.supertype_entity_id = supertype_entity_id
        self.ent_id = ent_id
        # Lista própria por entidade (evita o bug do argumento mutável compartilhado).
        self.attributes = list(attributes) if attributes else []
