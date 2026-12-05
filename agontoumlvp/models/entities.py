class Entity:

    def __init__(self, name, ent_type, stereotype, attributes=None):
        self.name = name
        self.type = ent_type
        self.stereotype = stereotype
        self.attributes = list(attributes) if attributes else []
