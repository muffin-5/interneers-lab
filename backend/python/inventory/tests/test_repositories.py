from django.test import TestCase

from inventory.repositories.product_repository import ProductRepository
from inventory.repositories.product_category_repository import ProductCategoryRepository
from inventory.tests.helpers import (
    clean_test_db,
    create_test_category,
    create_test_product,
)


class ProductRepositoryTests(TestCase):
    """Test ProductRepository layer logic."""

    def setUp(self):
        clean_test_db()

    def test_list_products_with_invalid_sort_by_fails(self):
        """Test that invalid sort_by field raises error."""
        with self.assertRaises(ValueError):
            ProductRepository.list_products(sort_by="invalid_field")

    def test_list_products_by_category_success(self):
        """Test listing products for a specific category."""
        category = create_test_category()
        create_test_product(name="Product1", category=category)
        create_test_product(name="Product2", category=category)

        products, total = ProductRepository.list_products_by_category(category.id)

        self.assertEqual(total, 2)
        self.assertEqual(len(list(products)), 2)

    def test_list_products_by_invalid_category_returns_none(self):
        """Test listing products for invalid category."""
        products, total = ProductRepository.list_products_by_category("invalid_id")

        self.assertIsNone(products)
        self.assertEqual(total, 0)

    def test_assign_product_to_category_success(self):
        """Test assigning product to category."""
        category = create_test_category()
        product = create_test_product()

        result_product, err = ProductRepository.assign_product_to_category(
            product.id, category.id
        )

        self.assertIsNone(err)
        self.assertEqual(result_product.category.id, category.id)

    def test_assign_invalid_product_fails(self):
        """Test assigning non-existent product fails."""
        category = create_test_category()

        product, err = ProductRepository.assign_product_to_category(
            "invalid_id", category.id
        )

        self.assertEqual(err, "product_not_found")
        self.assertIsNone(product)

    def test_remove_product_from_category_success(self):
        """Test removing product from category."""
        category = create_test_category()
        product = create_test_product(category=category)

        result_product, err = ProductRepository.remove_product_from_category(product.id)

        self.assertIsNone(result_product.category)
        self.assertIsNone(err)

    def test_list_products_with_category_ids_filters_correctly(self):
        """Test filtering products by multiple category IDs."""
        category1 = create_test_category(title="Electronics")
        category2 = create_test_category(title="Kitchen")
        create_test_product(name="Laptop", category=category1)
        create_test_product(name="Blender", category=category2)
        create_test_product(name="Uncategorized")

        products, total = ProductRepository.list_products(
            category_ids=[str(category1.id), str(category2.id)]
        )

        self.assertEqual(total, 2)
        self.assertEqual(len(list(products)), 2)

    def test_list_products_invalid_category_id_raises_value_error(self):
        """Test that invalid category ID raises error."""
        with self.assertRaises(ValueError):
            ProductRepository.list_products(category_ids=["invalid_id"])

    def test_list_prodcuts_invalid_min_max_price_raises_value_error(self):
        """Test that invalid min/max price raises error."""
        with self.assertRaises(ValueError):
            ProductRepository.list_products(min_price=100, max_price=10)


class ProductCategoryRepositoryTests(TestCase):
    """Test ProductCategoryRepository layer logic."""

    def setUp(self):
        clean_test_db()

    def test_delete_category_with_products_fails(self):
        """Test deleting category with assigned products fails."""
        category = create_test_category()
        create_test_product(category=category)

        success, err = ProductCategoryRepository.delete_category(category.id)

        self.assertFalse(success)
        self.assertEqual(err, "category_has_products")

    def test_delete_empty_category_success(self):
        """Test deleting category with no products succeeds."""
        category = create_test_category()

        success, err = ProductCategoryRepository.delete_category(category.id)

        self.assertTrue(success)
        self.assertIsNone(err)

    def test_delete_invalid_category_fails(self):
        """Test deleting non-existent category fails."""
        success, err = ProductCategoryRepository.delete_category("invalid_id")

        self.assertFalse(success)
        self.assertEqual(err, "category_not_found")
