from django.apps import AppConfig


class TemplatesAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'templates_app'
    verbose_name = 'Modelos de Mensagem'
    
    def ready(self):
        """
        Perform initialization tasks when the app is ready.
        This is a good place to register signals or perform other setup.
        """
        # Import signals to register them
        try:
            import templates_app.signals  # noqa
        except ImportError:
            pass
