from django.test import TestCase
from django.core.management import call_command
from rest_framework.test import APIClient

from inventory.tests.helpers import clean_test_db


class ProductApiEndToEndFlowTests(TestCase):
    """End-to-end API flow tests against the real local Mongo-backed stack."""

    def setUp(self):
        clean_test_db()
        self.client = APIClient()

    def test_product_category_full_flow(self):
        # 1) Create category
        category_payload = {
            "title": "Integration Category",
            "description": "Created during E2E test",
        }
        category_response = self.client.post(
            "/api/categories/create/", category_payload, format="json"
        )
        self.assertEqual(category_response.status_code, 201)
        category_id = category_response.data["data"]["id"]

        # 2) Create product
        product_payload = {
            "name": "Integration Product",
            "description": "Integration flow item",
            "price": 199.99,
            "brand": "FlowBrand",
            "quantity": 7,
        }
        create_product_response = self.client.post(
            "/api/products/create/", product_payload, format="json"
        )
        self.assertEqual(create_product_response.status_code, 201)
        product_id = create_product_response.data["data"]["id"]

        # 3) Assign category
        assign_response = self.client.post(
            f"/api/products/{product_id}/assign-category/",
            {"category_id": category_id},
            format="json",
        )
        self.assertEqual(assign_response.status_code, 200)
        self.assertEqual(assign_response.data["data"]["category"], category_id)

        # 4) List products with rich filters
        list_filtered_response = self.client.get(
            f"/api/products/?categories={category_id}&search=integration&brand=FlowBrand"
        )
        self.assertEqual(list_filtered_response.status_code, 200)
        self.assertEqual(list_filtered_response.data["pagination"]["total_items"], 1)
        self.assertEqual(list_filtered_response.data["data"][0]["id"], product_id)

        # Also verify nested category-products API in the same flow
        list_by_category_response = self.client.get(
            f"/api/categories/{category_id}/products/"
        )
        self.assertEqual(list_by_category_response.status_code, 200)
        self.assertEqual(list_by_category_response.data["pagination"]["total_items"], 1)

        # 5) Remove category from product
        remove_response = self.client.delete(
            f"/api/products/{product_id}/remove-category/"
        )
        self.assertEqual(remove_response.status_code, 200)
        self.assertIsNone(remove_response.data["data"]["category"])

        # 6) Verify final state with get product
        get_response = self.client.get(f"/api/products/{product_id}/")
        self.assertEqual(get_response.status_code, 200)
        self.assertIsNone(get_response.data["data"]["category"])

    def test_seeded_data_is_usable_in_api_flow(self):
        call_command("seed_integration_data")

        response = self.client.get("/api/products/?search=laptop&brand=Dell")

        self.assertEqual(response.status_code, 200)
        self.assertGreaterEqual(response.data["pagination"]["total_items"], 1)
        product_names = [item["name"] for item in response.data["data"]]
        self.assertIn("Gaming Laptop", product_names)
