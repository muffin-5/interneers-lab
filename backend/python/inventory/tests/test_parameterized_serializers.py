from typing import Any, cast

from django.test import SimpleTestCase

from inventory.serializers.product_category_serializer import (
    ProductCategorySerializer,
)
from inventory.serializers.product_serializer import ProductSerializer


class ParameterizedSerializerTests(SimpleTestCase):
    """Parameterized unit tests for serializer validation."""

    def test_product_serializer_invalid_cases(self):
        cases = [
            {
                "name": "empty_name",
                "payload": {
                    "name": "   ",
                    "description": "Test",
                    "price": 50.0,
                    "brand": "Brand",
                    "quantity": 1,
                },
                "field": "name",
            },
            {
                "name": "non_positive_price",
                "payload": {
                    "name": "Product",
                    "description": "Test",
                    "price": 0,
                    "brand": "Brand",
                    "quantity": 1,
                },
                "field": "price",
            },
            {
                "name": "negative_quantity",
                "payload": {
                    "name": "Product",
                    "description": "Test",
                    "price": 10.0,
                    "brand": "Brand",
                    "quantity": -1,
                },
                "field": "quantity",
            },
            {
                "name": "blank_brand",
                "payload": {
                    "name": "Product",
                    "description": "Test",
                    "price": 10.0,
                    "brand": "   ",
                    "quantity": 1,
                },
                "field": "brand",
            },
        ]

        for case in cases:
            with self.subTest(case=case["name"]):
                serializer = ProductSerializer(data=case["payload"])
                self.assertFalse(serializer.is_valid())
                self.assertIn(case["field"], serializer.errors)

    def test_product_category_serializer_parameterized_titles(self):
        cases = [
            {"title": "Electronics", "valid": True, "normalized": "Electronics"},
            {"title": "  Books  ", "valid": True, "normalized": "Books"},
            {"title": "", "valid": False},
            {"title": "   ", "valid": False},
        ]

        for case in cases:
            with self.subTest(title=case["title"]):
                serializer = ProductCategorySerializer(
                    data={"title": case["title"], "description": "Category"}
                )
                if case["valid"]:
                    self.assertTrue(serializer.is_valid())
                    validated_data = cast(dict[str, Any], serializer.validated_data)
                    self.assertEqual(validated_data["title"], case["normalized"])
                else:
                    self.assertFalse(serializer.is_valid())
                    self.assertIn("title", serializer.errors)
