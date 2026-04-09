from django.test import TestCase
from rest_framework.test import APIClient

from inventory.models.product import Product
from inventory.tests.helpers import (
    clean_test_db,
    create_test_category,
    create_test_product,
)


class ProductCRUDAPITests(TestCase):
    """Test Product CRUD endpoints."""

    def setUp(self):
        clean_test_db()
        self.client = APIClient()

    def test_create_product_success(self):
        """Test creating a product with all required fields."""
        payload = {
            "name": "Laptop",
            "description": "Gaming laptop",
            "price": 999.99,
            "brand": "Dell",
            "quantity": 5,
        }
        response = self.client.post("/api/products/create/", payload, format="json")

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["status"], "success")
        self.assertEqual(response.data["data"]["name"], "Laptop")

    def test_create_product_without_brand_fails(self):
        """Test creating product without brand fails."""
        payload = {
            "name": "Mouse",
            "description": "Wireless",
            "price": 25.0,
            "quantity": 10,
        }
        response = self.client.post("/api/products/create/", payload, format="json")

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["status"], "error")

    def test_create_product_invalid_price_fails(self):
        """Test creating product with invalid price fails."""
        payload = {
            "name": "Product",
            "price": -10.0,
            "brand": "Brand",
            "quantity": 5,
        }
        response = self.client.post("/api/products/create/", payload, format="json")

        self.assertEqual(response.status_code, 400)

    def test_list_products_success(self):
        """Test listing products."""
        create_test_product(name="Product 1")
        create_test_product(name="Product 2")

        # Verify products were created before testing list
        all_products = Product.objects
        self.assertEqual(all_products.count(), 2, "Both products should be created")

        response = self.client.get("/api/products/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["data"]), 2)

    def test_list_products_pagination(self):
        """Test pagination parameters."""
        for i in range(15):
            create_test_product(name=f"Product {i}")

        response = self.client.get("/api/products/?page=1&limit=10")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["data"]), 10)
        self.assertEqual(response.data["pagination"]["total_items"], 15)

    def test_get_product_success(self):
        """Test fetching a single product."""
        product = create_test_product(name="Specific Product")

        response = self.client.get(f"/api/products/{product.id}/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["data"]["name"], "Specific Product")

    def test_get_product_not_found(self):
        """Test fetching non-existent product returns 404."""
        response = self.client.get("/api/products/invalid_id/")

        self.assertEqual(response.status_code, 404)

    def test_update_product_success(self):
        """Test updating a product."""
        product = create_test_product(name="Old Name", price=10.0, brand="OldBrand")
        payload = {
            "name": "New Name",
            "price": 15.0,
            "brand": "NewBrand",
            "quantity": 10,
        }

        response = self.client.put(
            f"/api/products/{product.id}/update/", payload, format="json"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["data"]["name"], "New Name")

    def test_delete_product_success(self):
        """Test deleting a product."""
        product = create_test_product()

        response = self.client.delete(f"/api/products/{product.id}/delete/")

        self.assertEqual(response.status_code, 204)


class ProductCategoryAssignmentAPITests(TestCase):
    """Test assigning and removing product categories."""

    def setUp(self):
        clean_test_db()
        self.client = APIClient()

    def test_assign_product_to_category_success(self):
        """Test assigning a product to a category."""
        category = create_test_category(title="Electronics")
        product = create_test_product()

        payload = {"category_id": str(category.id)}
        response = self.client.post(
            f"/api/products/{product.id}/assign-category/", payload, format="json"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "success")

    def test_assign_product_invalid_category_fails(self):
        """Test assigning product with invalid category ID fails."""
        product = create_test_product()

        payload = {"category_id": "invalid_id"}
        response = self.client.post(
            f"/api/products/{product.id}/assign-category/", payload, format="json"
        )

        self.assertEqual(response.status_code, 404)

    def test_assign_product_invalid_product_fails(self):
        """Test assigning invalid product to category fails."""
        category = create_test_category()

        payload = {"category_id": str(category.id)}
        response = self.client.post(
            f"/api/products/invalid_id/assign-category/", payload, format="json"
        )

        self.assertEqual(response.status_code, 404)

    def test_remove_product_from_category_success(self):
        """Test removing product from category."""
        category = create_test_category()
        product = create_test_product(category=category)

        response = self.client.delete(f"/api/products/{product.id}/remove-category/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "success")

    def test_remove_product_not_found_fails(self):
        """Test removing category from non-existent product fails."""
        response = self.client.delete("/api/products/invalid_id/remove-category/")

        self.assertEqual(response.status_code, 404)
