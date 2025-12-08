"""
SQLite-compatible JSON Field
Provides JSONField functionality for SQLite databases without JSON1 extension
"""

import json
from django.db import models
from django.core import checks
from django.core.exceptions import ValidationError


class SQLiteJSONField(models.TextField):
    """
    A TextField that stores JSON data and provides automatic serialization/deserialization
    Compatible with SQLite databases that don't have JSON1 extension
    """
    description = "JSON data stored as text (SQLite compatible)"

    def __init__(self, *args, **kwargs):
        self.default_value = kwargs.pop('default', dict)
        super().__init__(*args, **kwargs)

    def deconstruct(self):
        name, path, args, kwargs = super().deconstruct()
        if self.default_value != dict:
            kwargs['default'] = self.default_value
        return name, path, args, kwargs

    def from_db_value(self, value, expression, connection):
        if value is None:
            return None
        if isinstance(value, (dict, list)):
            return value
        try:
            return json.loads(value)
        except (TypeError, json.JSONDecodeError):
            return value

    def to_python(self, value):
        if value is None:
            return None
        if isinstance(value, (dict, list)):
            return value
        if isinstance(value, str):
            try:
                return json.loads(value)
            except (TypeError, json.JSONDecodeError):
                return value
        return value

    def get_prep_value(self, value):
        if value is None:
            return None
        if isinstance(value, str):
            return value
        return json.dumps(value)

    def value_to_string(self, obj):
        value = self.value_from_object(obj)
        return self.get_prep_value(value)

    def get_default(self):
        if callable(self.default_value):
            return self.default_value()
        return self.default_value
