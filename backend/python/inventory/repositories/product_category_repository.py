from datetime import datetime
from mongoengine import ValidationError
from inventory.models.product import Product
from inventory.models.product_category import ProductCategory


class ProductCategoryRepository:
    @staticmethod
    def create_category(data):
        category = ProductCategory(**data)
        category.save()
        return category

    @staticmethod
    def list_categories():
        return ProductCategory.objects.order_by("-updated_at")

    @staticmethod
    def get_category(category_id):
        try:
            return ProductCategory.objects(id=category_id).first()
        except ValidationError:
            return None

    @staticmethod
    def update_category(category_id, data):
        try:
            category = ProductCategory.objects(id=category_id).first()
        except ValidationError:
            return None, "category_not_found"
        if not category:
            return None, "category_not_found"

        for key, value in data.items():
            setattr(category, key, value)

        category.updated_at = datetime.utcnow()
        category.save()
        return category

    @staticmethod
    def delete_category(category_id):
        try:
            category = ProductCategory.objects(id=category_id).first()
        except ValidationError:
            return False, "category_not_found"
        if not category:
            return False, "not_found"

        products_count = Product.objects(category=category).count()
        if products_count > 0:
            return False, "category_has_products"

        category.delete()
        return True, None
