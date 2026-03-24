from ..repositories.product_repository import ProductRepository


class ProductService:

    @staticmethod
    def create_product(data):
        return ProductRepository.create_product(data)

    @staticmethod
    def get_product(product_id):
        return ProductRepository.get_product(product_id)

    @staticmethod
    def list_products(
        skip=0, limit=10, category=None, brand=None, recent=False, sort_by="-updated_at"
    ):
        return ProductRepository.list_products(
            skip=skip,
            limit=limit,
            category=category,
            brand=brand,
            recent=recent,
            sort_by=sort_by,
        )

    @staticmethod
    def update_product(product_id, data):
        return ProductRepository.update_product(product_id, data)

    @staticmethod
    def delete_product(product_id):
        return ProductRepository.delete_product(product_id)
