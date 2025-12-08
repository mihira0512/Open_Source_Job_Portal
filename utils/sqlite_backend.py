"""
Custom SQLite database backend with JSON1 support enabled
"""

from django.db.backends.sqlite3 import base
from django.db.backends.sqlite3.features import DatabaseFeatures as SQLiteDatabaseFeatures


class DatabaseFeatures(SQLiteDatabaseFeatures):
    """Custom database features that enables JSONField support"""
    supports_json_field = True
    can_introspect_json_field = True
    has_json_object_function = True


class DatabaseWrapper(base.DatabaseWrapper):
    """Custom SQLite database wrapper with JSON support"""
    features_class = DatabaseFeatures
    
    def check_database_version_supported(self):
        """Skip version check for JSON1"""
        # Allow any SQLite 3.x version
        return True
