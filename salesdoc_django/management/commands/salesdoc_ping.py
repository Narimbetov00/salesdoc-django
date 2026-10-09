"""SalesDoc Ping Management Command."""
from django.core.management.base import BaseCommand, CommandError
from salesdoc_django.client import get_salesdoc_client
from salesdoc.exceptions import SalesDocError


class Command(BaseCommand):
    help = "SalesDoc API V2 ulanishini va token faolligini tekshirish."

    def handle(self, *args: object, **options: object) -> None:
        self.stdout.write(self.style.NOTICE("SalesDoc API ga ulanish tekshirilmoqda..."))
        try:
            client = get_salesdoc_client(force_new=True)
            res = client.ping()
            self.stdout.write(self.style.SUCCESS("✓ SalesDoc API ga ulanish muvaffaqiyatli!"))
            self.stdout.write(f"  - Endpoint : {res.get('endpoint')}")
            self.stdout.write(f"  - User ID  : {res.get('user_id')}")
            self.stdout.write(f"  - Filial ID: {res.get('filial_id')}")
        except SalesDocError as exc:
            raise CommandError(f"SalesDoc ulanish xatosi: {exc}") from exc
        except Exception as exc:
            raise CommandError(f"Kutilmagan xatolik: {exc}") from exc
