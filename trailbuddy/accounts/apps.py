from django.apps import AppConfig
from django.db.models.signals import post_migrate


class AccountsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'trailbuddy.accounts'

    def ready(self):
        import trailbuddy.accounts.signals
        from trailbuddy.accounts.groups import create_groups_after_migrate

        post_migrate.connect(create_groups_after_migrate, sender=self)
