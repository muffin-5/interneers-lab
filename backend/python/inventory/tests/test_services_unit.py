from django.test import SimpleTestCase
from unittest.mock import patch

from inventory.services.product_service import ProductService
from inventory.services.product_category_service import ProductCategoryService


class ProductServiceUnitTests(SimpleTestCase):
    """Unit tests for ProductService with mocked repository calls."""

    @patch("inventory.services.product_service.ProductRepository.create_product")
    def test_create_product_calls_repository(self, mock_create_product):
        payload = {
            "name": "Test Product",
            "description": "Test",
            "price": 50.0,
            "brand": "TestBrand",
            "quantity": 10,
        }
        expected = {"id": "p1", **payload}
        mock_create_product.return_value = expected

        result = ProductService.create_product(payload)

        mock_create_product.assert_called_once_with(payload)
        self.assertEqual(result, expected)

    @patch("inventory.services.product_service.ProductRepository.get_product")
    def test_get_product_calls_repository(self, mock_get_product):
        expected = {"id": "p1", "name": "Retrieve Me"}
        mock_get_product.return_value = expected

        result = ProductService.get_product("p1")

        mock_get_product.assert_called_once_with("p1")
        self.assertEqual(result, expected)

    @patch("inventory.services.product_service.ProductRepository.list_products")
    def test_list_products_with_rich_filters_calls_repository(self, mock_list_products):
        expected = ([{"id": "p1"}], 1)
        mock_list_products.return_value = expected

        result = ProductService.list_products(
            skip=0,
            limit=10,
            category_ids=["c1", "c2"],
            brand="Dell",
            recent=True,
            sort_by="-updated_at",
            min_price=100,
            max_price=500,
            search="laptop",
        )

        mock_list_products.assert_called_once_with(
            skip=0,
            limit=10,
            category_ids=["c1", "c2"],
            brand="Dell",
            recent=True,
            sort_by="-updated_at",
            min_price=100,
            max_price=500,
            search="laptop",
        )
        self.assertEqual(result, expected)

    @patch("inventory.services.product_service.ProductRepository.update_product")
    def test_update_product_calls_repository(self, mock_update_product):
        payload = {
            "name": "Updated Name",
            "price": 10.0,
            "brand": "Brand",
            "quantity": 1,
        }
        expected = {"id": "p1", **payload}
        mock_update_product.return_value = expected

        result = ProductService.update_product("p1", payload)

        mock_update_product.assert_called_once_with("p1", payload)
        self.assertEqual(result, expected)

    @patch("inventory.services.product_service.ProductRepository.delete_product")
    def test_delete_product_calls_repository(self, mock_delete_product):
        mock_delete_product.return_value = True

        result = ProductService.delete_product("p1")

        mock_delete_product.assert_called_once_with("p1")
        self.assertTrue(result)


class ProductCategoryServiceUnitTests(SimpleTestCase):
    """Unit tests for ProductCategoryService with mocked repository calls."""

    @patch(
        "inventory.services.product_category_service.ProductCategoryRepository.create_category"
    )
    def test_create_category_calls_repository(self, mock_create_category):
        payload = {"title": "Electronics", "description": "All electronics"}
        expected = {"id": "c1", **payload}
        mock_create_category.return_value = expected

        result = ProductCategoryService.create_category(payload)

        mock_create_category.assert_called_once_with(payload)
        self.assertEqual(result, expected)

    @patch(
        "inventory.services.product_category_service.ProductCategoryRepository.list_categories"
    )
    def test_list_categories_calls_repository(self, mock_list_categories):
        expected = [
            {"id": "c1", "title": "Cat1"},
            {"id": "c2", "title": "Cat2"},
        ]
        mock_list_categories.return_value = expected

        result = ProductCategoryService.list_categories()

        mock_list_categories.assert_called_once_with()
        self.assertEqual(result, expected)

    @patch(
        "inventory.services.product_category_service.ProductCategoryRepository.get_category"
    )
    def test_get_category_calls_repository(self, mock_get_category):
        expected = {"id": "c1", "title": "Electronics"}
        mock_get_category.return_value = expected

        result = ProductCategoryService.get_category("c1")

        mock_get_category.assert_called_once_with("c1")
        self.assertEqual(result, expected)

    @patch(
        "inventory.services.product_category_service.ProductCategoryRepository.update_category"
    )
    def test_update_category_calls_repository(self, mock_update_category):
        payload = {"title": "Updated", "description": "Updated description"}
        expected = {"id": "c1", **payload}
        mock_update_category.return_value = expected

        result = ProductCategoryService.update_category("c1", payload)

        mock_update_category.assert_called_once_with("c1", payload)
        self.assertEqual(result, expected)

    @patch(
        "inventory.services.product_category_service.ProductCategoryRepository.delete_category"
    )
    def test_delete_category_calls_repository(self, mock_delete_category):
        expected = (True, None)
        mock_delete_category.return_value = expected

        result = ProductCategoryService.delete_category("c1")

        mock_delete_category.assert_called_once_with("c1")
        self.assertEqual(result, expected)
