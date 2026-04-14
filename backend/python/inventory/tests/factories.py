from inventory.models.product import Product
from inventory.models.product_category import ProductCategory


class ProductFactory:
    """Factory for creating test products with defaults."""

    @staticmethod
    def create(**kwargs):
        defaults = {
            "name": kwargs.get("name", "Test Product"),
            "description": kwargs.get("description", "Test Description"),
            "price": kwargs.get("price", 10.0),
            "brand": kwargs.get("brand", "TestBrand"),
            "quantity": kwargs.get("quantity", 5),
            "category": kwargs.get("category", None),
        }
        return Product(**defaults).save()

    @staticmethod
    def create_batch(count, **kwargs):
        """Create multiple products."""
        return [ProductFactory.create(**kwargs) for _ in range(count)]


class ProductCategoryFactory:
    """Factory for creating test categories with defaults."""

    @staticmethod
    def create(**kwargs):
        defaults = {
            "title": kwargs.get("title", "Test Category"),
            "description": kwargs.get("description", "Test Description"),
        }
        return ProductCategory(**defaults).save()

    @staticmethod
    def create_batch(count, **kwargs):
        """Create multiple categories."""
        return [ProductCategoryFactory.create(**kwargs) for _ in range(count)]
