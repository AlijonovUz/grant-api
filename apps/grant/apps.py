from django.apps import AppConfig


class GrantConfig(AppConfig):
    name = "apps.grant"

    def ready(self):
        import apps.grant.signals
