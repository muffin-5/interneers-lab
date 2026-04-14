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
        skip=0,
        limit=10,
        category_ids=None,
        brand=None,
        recent=False,
        sort_by="-updated_at",
        min_price=None,
        max_price=None,
        search=None,
    ):
        return ProductRepository.list_products(
            skip=skip,
            limit=limit,
            category_ids=category_ids,
            brand=brand,
            recent=recent,
            sort_by=sort_by,
            min_price=min_price,
            max_price=max_price,
            search=search,
        )

    @staticmethod
    def list_products_by_category(category_id, skip=0, limit=10, sort_by="-updated_at"):
        return ProductRepository.list_products_by_category(
            category_id=category_id, skip=skip, limit=limit, sort_by=sort_by
        )

    @staticmethod
    def update_product(product_id, data):
        return ProductRepository.update_product(product_id, data)

    @staticmethod
    def delete_product(product_id):
        return ProductRepository.delete_product(product_id)

    @staticmethod
    def assign_product_to_category(product_id, category_id):
        return ProductRepository.assign_product_to_category(product_id, category_id)

    @staticmethod
    def remove_product_from_category(product_id):
        return ProductRepository.remove_product_from_category(product_id)

    @staticmethod
    def bulk_create_products_from_csv(rows):
        return ProductRepository.bulk_create_products_from_csv(rows)
