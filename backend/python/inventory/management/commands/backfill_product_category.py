from datetime import datetime
from django.core.management.base import BaseCommand
from inventory.models.product import Product
from inventory.models.product_category import ProductCategory
from inventory.repositories.product_repository import ProductRepository


class Command(BaseCommand):
    help = "Backfill missing/null product categories with 'Uncategorized'"

    def handle(self, *args, **options):
        fallback_category = ProductCategory.objects(title="Uncategorized").first()
        if not fallback_category:
            fallback_category = ProductCategory(
                title="Uncategorized",
                description="Fallback category for legacy products",
            ).save()

        updated = 0
        products = Product.objects.filter(
            __raw__={
                "$or": [
                    {"category": {"$exists": False}},
                    {"category": None},
                    {"category": ""},
                ]
            }
        )

        for product in products:
            product.category = fallback_category
            product.updated_at = datetime.utcnow()
            product.save()
            updated += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Backfilled {updated} products with missing/null category 'Uncategorized"
            )
        )
