from datetime import datetime, timedelta

from ..models.product_model import Product


class ProductRepository:

    @staticmethod
    def create_product(data):
        product = Product(**data)
        product.save()
        return product

    @staticmethod
    def get_product(product_id):
        return Product.objects(id=product_id).first()

    @staticmethod
    def list_products(
        skip=0,
        limit=10,
        category=None,
        brand=None,
        recent=False,
        sort_by="-updated_at",
    ):
        query = Product.objects
        if category:
            query = query.filter(category=category)
        if brand:
            query = query.filter(brand=brand)
        if recent:
            time_threshold = datetime.utcnow() - timedelta(days=7)
            query = query.filter(updated_at__gte=time_threshold)

        query = query.order_by(sort_by)
        total_items = query.count()
        products = query.skip(skip).limit(limit)
        return products, total_items

    @staticmethod
    def update_product(product_id, data):
        product = Product.objects(id=product_id).first()
        if not product:
            return None

        for key, value in data.items():
            setattr(product, key, value)

        product.updated_at = datetime.utcnow()
        product.save()
        return product

    @staticmethod
    def delete_product(product_id):
        product = Product.objects(id=product_id).first()
        if not product:
            return False

        product.delete()
        return True
