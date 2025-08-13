from django.apps import AppConfig


class AuditConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'audit'
    verbose_name = 'Auditoria'
    
    def ready(self):
        """
        Perform initialization tasks when the app is ready.
        This is a good place to register signals or perform other setup.
        """
        # Import signals to register them
        try:
            import audit.signals  # noqa
        except ImportError:
            pass
