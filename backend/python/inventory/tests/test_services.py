from django.test import TestCase

from inventory.services.product_service import ProductService
from inventory.services.product_category_service import ProductCategoryService
from inventory.tests.helpers import (
    clean_test_db,
    create_test_category,
    create_test_product,
)


class ProductServiceTests(TestCase):
    """Test ProductService layer logic."""

    def setUp(self):
        clean_test_db()

    def test_create_product_success(self):
        """Test service creates product correctly."""
        payload = {
            "name": "Test Product",
            "description": "Test",
            "price": 50.0,
            "brand": "TestBrand",
            "quantity": 10,
        }
        product = ProductService.create_product(payload)

        self.assertIsNotNone(product.id)
        self.assertEqual(product.name, "Test Product")

    def test_get_product_success(self):
        """Test retrieving product."""
        product = create_test_product(name="Retrieve Me")

        result = ProductService.get_product(product.id)

        self.assertEqual(result.id, product.id)
        self.assertEqual(result.name, "Retrieve Me")


class ProductCategoryServiceTests(TestCase):
    """Test ProductCategoryService layer logic."""

    def setUp(self):
        clean_test_db()

    def test_create_category_success(self):
        """Test service creates category correctly."""
        payload = {"title": "Electronics", "description": "All electronics"}
        category = ProductCategoryService.create_category(payload)

        self.assertIsNotNone(category.id)
        self.assertEqual(category.title, "Electronics")

    def test_list_categories_success(self):
        """Test listing all categories."""
        create_test_category(title="Cat1")
        create_test_category(title="Cat2")

        categories = ProductCategoryService.list_categories()
        categories_list = list(categories)

        self.assertEqual(len(categories_list), 2)
