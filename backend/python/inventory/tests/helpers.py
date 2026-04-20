from rest_framework.test import APIClient
from inventory.models.product import Product
from inventory.models.product_category import ProductCategory


def clean_test_db():
    """Clear all test data from MongoDB collections."""
    Product.drop_collection()
    ProductCategory.drop_collection()


def get_api_client():
    """Return a fresh API test client."""
    return APIClient()


def create_test_category(title="Test Category", description="Test Description"):
    """Create and return a test ProductCategory."""
    return ProductCategory(title=title, description=description).save()


def create_test_product(
    name="Test Product", price=10.0, brand="TestBrand", quantity=5, category=None
):
    """Create and return a test Product."""
    return Product(
        name=name,
        description="Test Product Description",
        price=price,
        brand=brand,
        quantity=quantity,
        category=category,
    ).save()
