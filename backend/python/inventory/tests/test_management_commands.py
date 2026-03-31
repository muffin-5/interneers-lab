from datetime import datetime
from django.test import TestCase
from django.core.management import call_command
from io import StringIO

from inventory.models.product import Product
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
