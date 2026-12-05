class Relationship:

    def __init__(self, name, is_identifying, rel_id, rel_slots=None):
        self.name = name
        self.is_identifying = is_identifying
        self.rel_id = rel_id
        self.rel_slots = list(rel_slots) if rel_slots else []
