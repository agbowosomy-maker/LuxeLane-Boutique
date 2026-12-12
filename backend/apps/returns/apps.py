from django.apps import AppConfig


class ReturnsConfig(AppConfig):
    django_auto_field = "django.db.models.BigAutoField"
    name = 'apps.returns'
