import io

from django.test import TestCase
from rest_framework.test import APIClient

from inventory.models.product import Product
from inventory.tests.helpers import clean_test_db, create_test_category


class BulkCSVUploadAPITests(TestCase):
    """Test bulk CSV product upload endpoint."""

    def setUp(self):
        clean_test_db()
        self.client = APIClient()

    def test_bulk_upload_csv_success(self):
        """Test uploading valid CSV file."""
        csv_content = """name,description,price,brand,quantity,category
Laptop,Gaming laptop,999.99,Dell,5,
Mouse,Wireless mouse,25.50,Logitech,20,
Keyboard,Mechanical keyboard,75.00,Corsair,10,"""

        csv_file = io.BytesIO(csv_content.encode("utf-8"))
        csv_file.name = "products.csv"

        response = self.client.post(
            "/api/products/bulk-upload-csv/",
            {"file": csv_file},
            format="multipart",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["status"], "success")
        self.assertEqual(response.data["data"]["created_count"], 3)
        self.assertEqual(len(response.data["data"]["failed_rows"]), 0)

    def test_bulk_upload_csv_missing_file_fails(self):
        """Test uploading without file fails."""
        response = self.client.post(
            "/api/products/bulk-upload-csv/",
            {},
            format="multipart",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("CSV file is required", response.data["message"])

    def test_bulk_upload_csv_invalid_headers_fails(self):
        """Test uploading CSV with invalid headers fails."""
        csv_content = """product_name,description,price,brand,quantity,category
Laptop,Gaming laptop,999.99,Dell,5,"""

        csv_file = io.BytesIO(csv_content.encode("utf-8"))
        csv_file.name = "products.csv"

        response = self.client.post(
            "/api/products/bulk-upload-csv/",
            {"file": csv_file},
            format="multipart",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("Invalid CSV headers", response.data["message"])

    def test_bulk_upload_csv_partial_failure(self):
        """Test CSV with some invalid rows returns partial success."""
        csv_content = """name,description,price,brand,quantity,category
ValidProduct,Description,50.0,Brand,5,
InvalidProduct,Description,invalid_price,Brand,5,
AnotherValid,Another,30.0,AnotherBrand,10,"""

        csv_file = io.BytesIO(csv_content.encode("utf-8"))
        csv_file.name = "products.csv"

        response = self.client.post(
            "/api/products/bulk-upload-csv/",
            {"file": csv_file},
            format="multipart",
        )

        self.assertEqual(response.status_code, 207)
        self.assertEqual(response.data["data"]["created_count"], 2)
        self.assertEqual(len(response.data["data"]["failed_rows"]), 1)

    def test_bulk_upload_csv_missing_brand_fails_row(self):
        """Test CSV with missing brand in a row fails that row."""
        csv_content = """name,description,price,brand,quantity,category
Product1,Desc,50.0,Brand1,5,
ProductNoBrand,Desc,30.0,,10,"""

        csv_file = io.BytesIO(csv_content.encode("utf-8"))
        csv_file.name = "products.csv"

        response = self.client.post(
            "/api/products/bulk-upload-csv/",
            {"file": csv_file},
            format="multipart",
        )

        self.assertEqual(response.status_code, 207)
        self.assertEqual(response.data["data"]["created_count"], 1)
        self.assertEqual(len(response.data["data"]["failed_rows"]), 1)

    def test_bulk_upload_csv_with_category_id(self):
        """Test CSV upload with category assignment."""
        category = create_test_category(title="Electronics")
        csv_content = f"""name,description,price,brand,quantity,category
Laptop,Gaming laptop,999.99,Dell,5,{category.id}"""

        csv_file = io.BytesIO(csv_content.encode("utf-8"))
        csv_file.name = "products.csv"

        response = self.client.post(
            "/api/products/bulk-upload-csv/",
            {"file": csv_file},
            format="multipart",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["data"]["created_count"], 1)

        product = Product.objects.first()
        self.assertEqual(product.category.id, category.id)
