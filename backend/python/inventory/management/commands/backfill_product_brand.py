from django.core.management.base import BaseCommand
from inventory.models.product import Product


class Command(BaseCommand):
    help = "Backfill missing/blank product brands with 'Unknown'"

    def handle(self, *args, **options):
        updated = 0
        products = Product.objects.filter(
            __raw__={
                "$or": [{"brand": {"$exists": False}}, {"brand": ""}, {"brand": None}]
            }
        )

        for product in products:
            product.brand = "Unknown"
            product.save()
            updated += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Backfilled {updated} products with missing/blank brands"
            )
        )
