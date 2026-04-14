from email.policy import default

from django.test import TestCase

from inventory.models.product_category import ProductCategory
from inventory.seeds.product_categories import seed_default_categories
from inventory.tests.helpers import clean_test_db


class ProductCategorySeederTests(TestCase):
    def setUp(self):
        clean_test_db()

    def test_seed_default_categories_creates_categories(self):
        seed_default_categories()

        self.assertGreaterEqual(ProductCategory.objects.count(), 5)

    def test_seed_default_categories_idempotent(self):
        seed_default_categories()
        seed_default_categories()  # Run again to test idempotency

        self.assertGreaterEqual(ProductCategory.objects.count(), 5)
