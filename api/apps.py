from django.apps import AppConfig


class ApiConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'api'
    verbose_name = 'API'
    
    def ready(self):
        """
        Perform initialization tasks when the app is ready.
        This is a good place to register signals or perform other setup.
        """
        # Import signals to register them
        try:
            import api.signals  # noqa
        except ImportError:
            pass
