class Slot:

    def __init__(self, slot_index, minimum, maximum, participation, cardinality, role, entity_id):
        self.slot_index = slot_index
        self.minimum = minimum
        self.maximum = maximum
        self.participation = participation
        self.cardinality = cardinality
        self.role = role
        self.entity_id = entity_id
