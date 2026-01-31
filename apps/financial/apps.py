from django.apps import AppConfig
from django.db.models.signals import post_migrate


def populate_default_profits(sender, **kwargs):
    """Populate default profits after migration is complete"""
    from django.core.management import call_command
    try:
        call_command('calculate_profits', '--all', verbosity=0)
    except Exception:
        # Silently fail if no data yet
        pass


class FinancialConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.financial'

    def ready(self):
        """Initialize financial module - set up signals and populate default profits"""
        import apps.financial.signals  # noqa
        
        # Use post_migrate signal to avoid database access during app initialization
        post_migrate.connect(populate_default_profits, sender=self)
