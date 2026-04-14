from datetime import datetime

from django.core.management.base import BaseCommand

from inventory.models.product import Product
from inventory.models.product_category import ProductCategory


SEED_CATEGORIES = [
    {"title": "Electronics", "description": "Electronic devices and accessories"},
    {"title": "Home & Kitchen", "description": "Home and kitchen products"},
    {"title": "Accessories", "description": "General accessories"},
]

SEED_PRODUCTS = [
    {
        "name": "Gaming Laptop",
        "description": "High performance laptop",
        "price": 1299.99,
        "brand": "Dell",
        "quantity": 5,
        "category_title": "Electronics",
    },
    {
        "name": "Wireless Mouse",
        "description": "Ergonomic wireless mouse",
        "price": 49.99,
        "brand": "Logitech",
        "quantity": 25,
        "category_title": "Accessories",
    },
    {
        "name": "Blender",
        "description": "Kitchen blender",
        "price": 89.99,
        "brand": "Philips",
        "quantity": 10,
        "category_title": "Home & Kitchen",
    },
]


class Command(BaseCommand):
    help = "Seed deterministic categories/products for integration testing"

    def handle(self, *args, **options):
        created_categories = 0
        created_products = 0
        updated_products = 0

        categories_by_title = {}
        for row in SEED_CATEGORIES:
            category = ProductCategory.objects(title=row["title"]).first()
            if not category:
                category = ProductCategory(**row).save()
                created_categories += 1
            categories_by_title[row["title"]] = category

        for row in SEED_PRODUCTS:
            category = categories_by_title[row["category_title"]]
            product = Product.objects(name=row["name"], brand=row["brand"]).first()

            if not product:
                Product(
                    name=row["name"],
                    description=row["description"],
                    price=row["price"],
                    brand=row["brand"],
                    quantity=row["quantity"],
                    category=category,
                ).save()
                created_products += 1
                continue

            product.description = row["description"]
            product.price = row["price"]
            product.quantity = row["quantity"]
            product.category = category
            product.updated_at = datetime.utcnow()
            product.save()
            updated_products += 1

        self.stdout.write(
            self.style.SUCCESS(
                "Seeded integration data: "
                f"categories_created={created_categories}, "
                f"products_created={created_products}, "
                f"products_updated={updated_products}"
            )
        )
