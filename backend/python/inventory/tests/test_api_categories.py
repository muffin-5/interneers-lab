from django.test import TestCase
from rest_framework.test import APIClient

from inventory.models.product import Product
from inventory.models.product_category import ProductCategory
from inventory.tests.helpers import (
    clean_test_db,
    create_test_category,
    create_test_product,
)


class CategoryCRUDAPITests(TestCase):
    """Test ProductCategory CRUD endpoints."""

    def setUp(self):
        clean_test_db()
        self.client = APIClient()

    def test_create_category_success(self):
        """Test creating a category succeeds."""
        payload = {"title": "Food", "description": "All food items"}
        response = self.client.post("/api/categories/create/", payload, format="json")

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["status"], "success")
        self.assertEqual(response.data["data"]["title"], "Food")

    def test_create_category_duplicate_title_fails(self):
        """Test creating category with duplicate title fails."""
        create_test_category(title="Unique Title")
        payload = {"title": "Unique Title", "description": "Different description"}

        response = self.client.post("/api/categories/create/", payload, format="json")

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["status"], "error")

    def test_list_categories_success(self):
        """Test listing categories."""
        create_test_category(title="Category 1")
        create_test_category(title="Category 2")

        response = self.client.get("/api/categories/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "success")
        self.assertGreaterEqual(len(response.data["data"]), 2)

    def test_get_category_success(self):
        """Test fetching a single category."""
        category = create_test_category(title="Electronics")

        response = self.client.get(f"/api/categories/{category.id}/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "success")
        self.assertEqual(response.data["data"]["title"], "Electronics")

    def test_get_category_not_found(self):
        """Test fetching non-existent category returns 404."""
        response = self.client.get("/api/categories/invalid_id/")

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.data["status"], "error")

    def test_update_category_success(self):
        """Test updating a category."""
        category = create_test_category(title="Old Title")
        payload = {"title": "New Title", "description": "New description"}

        response = self.client.put(
            f"/api/categories/{category.id}/update/", payload, format="json"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["data"]["title"], "New Title")

    def test_delete_category_success(self):
        """Test deleting a category with no products."""
        category = create_test_category()

        response = self.client.delete(f"/api/categories/{category.id}/delete/")

        self.assertEqual(response.status_code, 204)

    def test_delete_category_with_products_fails(self):
        """Test deleting category with assigned products fails."""
        category = create_test_category()
        create_test_product(category=category)

        response = self.client.delete(f"/api/categories/{category.id}/delete/")

        self.assertEqual(response.status_code, 409)
        self.assertIn("Cannot delete", response.data["message"])


class ListProductsByCategoryTests(TestCase):
    """Test fetching products by category."""

    def setUp(self):
        clean_test_db()
        self.client = APIClient()

    def test_list_products_by_category_success(self):
        """Test listing products in a category."""
        category = create_test_category(title="Kitchen")
        create_test_product(name="Pan", category=category)
        create_test_product(name="Knife", category=category)

        response = self.client.get(f"/api/categories/{category.id}/products/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "success")
        self.assertEqual(len(response.data["data"]), 2)

    def test_list_products_by_invalid_category_fails(self):
        """Test listing products in non-existent category."""
        response = self.client.get("/api/categories/invalid_id/products/")

        self.assertEqual(response.status_code, 404)
