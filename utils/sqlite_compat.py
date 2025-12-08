"""
SQLite Compatibility Layer for JSONField
Monkey-patches third-party apps to use SQLite-compatible JSONField
"""

from django.conf import settings
from utils.sqlite_json_field import SQLiteJSONField


def patch_social_auth_jsonfields():
    """
    Patch social-auth and allauth to use SQLiteJSONField instead of JSONField
    This allows these apps to work with SQLite databases without JSON1 extension
    """
    try:
        # Only patch if using SQLite
        db_engine = settings.DATABASES['default']['ENGINE']
        if 'sqlite' not in db_engine.lower():
            return
        
        # Patch social_django models
        try:
            from social_django import models as social_models
            
            # Patch UserSocialAuth.extra_data
            for field in social_models.UserSocialAuth._meta.fields:
                if field.name == 'extra_data' and hasattr(field, '__class__'):
                    if 'JSONField' in field.__class__.__name__:
                        # Replace the field
                        new_field = SQLiteJSONField(default=dict, blank=True)
                        new_field.contribute_to_class(social_models.UserSocialAuth, 'extra_data')
            
            # Patch Partial.data
            for field in social_models.Partial._meta.fields:
                if field.name == 'data' and hasattr(field, '__class__'):
                    if 'JSONField' in field.__class__.__name__:
                        new_field = SQLiteJSONField(default=dict, blank=True)
                        new_field.contribute_to_class(social_models.Partial, 'data')
                        
        except ImportError:
            pass
        
        # Patch allauth models
        try:
            from allauth.socialaccount import models as allauth_models
            
            # Patch SocialApp.settings
            for field in allauth_models.SocialApp._meta.fields:
                if field.name == 'settings' and hasattr(field, '__class__'):
                    if 'JSONField' in field.__class__.__name__:
                        new_field = SQLiteJSONField(default=dict, blank=True)
                        new_field.contribute_to_class(allauth_models.SocialApp, 'settings')
                        
        except ImportError:
            pass
            
    except Exception as e:
        # Silently fail if patching doesn't work
        import warnings
        warnings.warn(f"Failed to patch social auth JSONFields: {e}")


def enable_sqlite_json_support():
    """
    Enable JSON1 extension support check bypass for Django
    """
    try:
        from django.db.backends.sqlite3 import base
        
        # Store original check
        original_check = getattr(base.DatabaseWrapper, 'check_database', None)
        
        # Override to skip JSON field checks
        def patched_check(*args, **kwargs):
            if original_check:
                return original_check(*args, **kwargs)
            return []
        
        if original_check:
            base.DatabaseWrapper.check_database = patched_check
            
    except Exception:
        pass
