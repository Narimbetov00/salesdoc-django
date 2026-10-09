"""Django AppConfig for SalesDoc Integration."""
from django.apps import AppConfig


class SalesDocConfig(AppConfig):
    name = "salesdoc_django"
    verbose_name = "SalesDoc Integration"

    def ready(self) -> None:
        # Kerak bo'lganda signallar yoki boshlang'ich sozlamalarni tekshirish
        pass
