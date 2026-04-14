from django.test import TestCase
from rest_framework import serializers

from inventory.serializers.product_serializer import ProductSerializer
from inventory.serializers.product_category_serializer import ProductCategorySerializer
from inventory.tests.helpers import create_test_category, create_test_product


class ProductSerializerTests(TestCase):
    """Test ProductSerializer validation and output."""

    def test_product_serializer_valid_data(self):
        """Test serializer with valid product data."""
        data = {
            "name": "Laptop",
            "description": "Gaming laptop",
            "price": 999.99,
            "brand": "Dell",
            "quantity": 5,
        }
        serializer = ProductSerializer(data=data)
        self.assertTrue(serializer.is_valid())

    def test_product_serializer_brand_required(self):
        """Test serializer rejects missing brand."""
        data = {
            "name": "Mouse",
            "description": "Wireless",
            "price": 25.0,
            "quantity": 10,
        }
        serializer = ProductSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("brand", serializer.errors)

    def test_product_serializer_price_positive_validation(self):
        """Test serializer rejects non-positive price."""
        data = {
            "name": "Product",
            "price": -10.0,
            "brand": "Brand",
            "quantity": 5,
        }
        serializer = ProductSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("price", serializer.errors)

    def test_product_serializer_quantity_non_negative(self):
        """Test serializer rejects negative quantity."""
        data = {
            "name": "Product",
            "price": 10.0,
            "brand": "Brand",
            "quantity": -1,
        }
        serializer = ProductSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("quantity", serializer.errors)


class ProductCategorySerializerTests(TestCase):
    """Test ProductCategorySerializer validation."""

    def test_category_serializer_valid_data(self):
        """Test serializer with valid category data."""
        data = {"title": "Electronics", "description": "Electronic devices"}
        serializer = ProductCategorySerializer(data=data)
        self.assertTrue(serializer.is_valid())

    def test_category_serializer_title_required(self):
        """Test serializer rejects missing title."""
        data = {"description": "Some description"}
        serializer = ProductCategorySerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("title", serializer.errors)

    def test_category_serializer_empty_title_fails(self):
        """Test serializer rejects empty or whitespace title."""
        data = {"title": "   ", "description": "Description"}
        serializer = ProductCategorySerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("title", serializer.errors)
