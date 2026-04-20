from inventory.repositories.product_category_repository import ProductCategoryRepository


class ProductCategoryService:
    @staticmethod
    def create_category(data):
        return ProductCategoryRepository.create_category(data)

    @staticmethod
    def list_categories():
        return ProductCategoryRepository.list_categories()

    @staticmethod
    def get_category(category_id):
        return ProductCategoryRepository.get_category(category_id)

    @staticmethod
    def update_category(category_id, data):
        return ProductCategoryRepository.update_category(category_id, data)

    @staticmethod
    def delete_category(category_id):
        return ProductCategoryRepository.delete_category(category_id)
