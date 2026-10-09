"""SalesDoc Sync CLI Command for Django."""
from django.core.management.base import BaseCommand, CommandError
from salesdoc_django.client import get_salesdoc_client
from salesdoc.exceptions import SalesDocError


class Command(BaseCommand):
    help = "SalesDoc API V2 dan ma'lumotlarni sinxronizatsiya qilish yoki ko'zdan kechirish."

    def add_arguments(self, parser) -> None:
        parser.add_argument(
            "--resource",
            type=str,
            choices=["products", "clients", "stock", "warehouses", "filials"],
            default="products",
            help="Sinxronizatsiya qilinadigan resurs turi.",
        )
        parser.add_argument(
            "--limit",
            type=int,
            default=10,
            help="Ko'rsatiladigan yoki yuklanadigan elementlar soni (standart: 10).",
        )

    def handle(self, *args: object, **options: object) -> None:
        resource = options.get("resource")
        limit = options.get("limit", 10)

        self.stdout.write(self.style.NOTICE(f"SalesDoc '{resource}' yuklanmoqda (limit={limit})..."))
        client = get_salesdoc_client()

        try:
            if resource == "products":
                count = 0
                for prod in client.products.iter_all():
                    self.stdout.write(f"  [{prod.code_1c or prod.sd_id}] {prod.name}")
                    count += 1
                    if count >= limit:
                        break
                self.stdout.write(self.style.SUCCESS(f"✓ {count} ta mahsulot muvaffaqiyatli o'qildi."))

            elif resource == "clients":
                count = 0
                for c in client.clients.iter_all():
                    self.stdout.write(f"  [{c.code_1c or c.sd_id}] {c.name} - Manzil: {c.address or 'N/A'}")
                    count += 1
                    if count >= limit:
                        break
                self.stdout.write(self.style.SUCCESS(f"✓ {count} ta mijoz muvaffaqiyatli o'qildi."))

            elif resource == "stock":
                count = 0
                for s in client.stock.iter_stock():
                    self.stdout.write(f"  Tovar: {s.product_code_1c or s.product_id} | Qoldiq: {s.qty}")
                    count += 1
                    if count >= limit:
                        break
                self.stdout.write(self.style.SUCCESS(f"✓ {count} ta ombor qoldig'i o'qildi."))

            elif resource == "warehouses":
                whs, _ = client.stock.get_warehouses(limit=limit)
                for w in whs:
                    self.stdout.write(f"  [{w.code_1c or w.sd_id}] {w.name}")
                self.stdout.write(self.style.SUCCESS(f"✓ {len(whs)} ta ombor o'qildi."))

            elif resource == "filials":
                filials = client.references.get_filials()
                for f in filials:
                    self.stdout.write(f"  Filial: {f}")
                self.stdout.write(self.style.SUCCESS(f"✓ {len(filials)} ta filial o'qildi."))

        except SalesDocError as exc:
            raise CommandError(f"SalesDoc sinxronizatsiya xatosi: {exc}") from exc
        except Exception as exc:
            raise CommandError(f"Kutilmagan xatolik: {exc}") from exc
