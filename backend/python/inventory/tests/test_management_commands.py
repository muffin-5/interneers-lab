from datetime import datetime
from django.test import TestCase
from django.core.management import call_command
from io import StringIO

from inventory.models.product import Product
from inventory.models.product_category import ProductCategory
from inventory.tests.helpers import clean_test_db


class BackfillProductBrandCommandTests(TestCase):
    def setUp(self):
        clean_test_db()

    def test_backfill_brand_updates_missing_brands(self):
        collection = Product._get_collection()
        now = datetime.utcnow()

        # Insert legacy invalid docs directly, bypassing model validation.
        collection.insert_many(
            [
                {
                    "name": "Product1",
                    "description": "Desc",
                    "price": 10.0,
                    "quantity": 5,
                    "created_at": now,
                    "updated_at": now,
                    # brand missing
                },
                {
                    "name": "Product2",
                    "description": "Desc",
                    "price": 20.0,
                    "quantity": 10,
                    "brand": "",
                    "created_at": now,
                    "updated_at": now,
                },
                {
                    "name": "Product3",
                    "description": "Desc",
                    "price": 30.0,
                    "quantity": 15,
                    "brand": "ExistingBrand",
                    "created_at": now,
                    "updated_at": now,
                },
            ]
        )

        out = StringIO()
        call_command("backfill_product_brand", stdout=out)

        p1 = Product.objects(name="Product1").first()
        p2 = Product.objects(name="Product2").first()
        p3 = Product.objects(name="Product3").first()

        self.assertEqual(p1.brand, "Unknown")
        self.assertEqual(p2.brand, "Unknown")
        self.assertEqual(p3.brand, "ExistingBrand")


class BackfillProductCategoryCommandTests(TestCase):
    def setUp(self):
        clean_test_db()

    def test_backfill_category_updates_missing_or_null_categories(self):
        collection = Product._get_collection()
        now = datetime.utcnow()

        existing_category = ProductCategory(
            title="Electronics",
            description="Electronics category",
        ).save()

        collection.insert_many(
            [
                {
                    "name": "LegacyNoCategory",
                    "description": "Old product without category",
                    "price": 10.0,
                    "quantity": 5,
                    "brand": "BrandA",
                    "created_at": now,
                    "updated_at": now,
                },
                {
                    "name": "LegacyNullCategory",
                    "description": "Old product with null category",
                    "price": 20.0,
                    "quantity": 8,
                    "brand": "BrandB",
                    "created_at": now,
                    "updated_at": now,
                },
                {
                    "name": "AlreadysCategorized",
                    "description": "Should remain unchanged",
                    "price": 30.0,
                    "quantity": 12,
                    "brand": "BrandC",
                    "category": existing_category.id,
                    "created_at": now,
                    "updated_at": now,
                },
            ]
        )

        out = StringIO()
        call_command("backfill_product_category", stdout=out)

        fallback = ProductCategory.objects(title="Uncategorized").first()
        p1 = Product.objects(name="LegacyNoCategory").first()
        p2 = Product.objects(name="LegacyNullCategory").first()
        p3 = Product.objects(name="AlreadysCategorized").first()

        self.assertIsNotNone(fallback)
        self.assertEqual(p1.category.id, fallback.id)
        self.assertEqual(p2.category.id, fallback.id)
        self.assertEqual(p3.category.id, existing_category.id)

    def test_backfill_category_is_idempotent(self):
        collection = Product._get_collection()
        now = datetime.utcnow()

        collection.insert_one(
            {
                "name": "LegacyNoCategory",
                "description": "Old product without category",
                "price": 15.0,
                "quantity": 7,
                "brand": "BrandX",
                "created_at": now,
                "updated_at": now,
            }
        )

        call_command("backfill_product_category")
        call_command("backfill_product_category")

        uncategorized = ProductCategory.objects(title="Uncategorized")
        product = Product.objects(name="LegacyNoCategory").first()

        self.assertEqual(uncategorized.count(), 1)
        self.assertIsNotNone(product.category)
        self.assertEqual(product.category.title, "Uncategorized")
