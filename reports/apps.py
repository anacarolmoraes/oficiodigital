from django.apps import AppConfig


class ReportsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'reports'
    verbose_name = 'Relatórios'
    
    def ready(self):
        """
        Perform initialization tasks when the app is ready.
        This is a good place to register signals or perform other setup.
        """
        # Import signals to register them
        try:
            import reports.signals  # noqa
        except ImportError:
            pass
