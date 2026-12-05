class Attribute:

    def __init__(self, name, is_derived, is_multivalued, is_optional, is_composite, is_unique, att_id, att_destination=''):
        self.name = name
        self.is_derived = is_derived
        self.is_multivalued = is_multivalued
        self.is_optional = is_optional
        self.is_composite = is_composite
        self.is_unique = is_unique
        self.att_id = att_id
        self.att_destination = att_destination
