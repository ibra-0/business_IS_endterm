from rest_framework import serializers


class LowercaseChoiceField(serializers.ChoiceField):
    def __init__(self, choices):
        super().__init__(choices=[choice.lower() for choice in choices], read_only=True)

    def to_representation(self, value):
        return value.lower()
