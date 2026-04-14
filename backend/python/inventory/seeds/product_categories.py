from inventory.models.product_category import ProductCategory

DEFAULT_CATEGORIES = [
    {"title": "Electronics", "description": "Electronic devices and accessories"},
    {"title": "Clothing", "description": "Apparel and fashion items"},
    {"title": "Books", "description": "Books and reading materials"},
    {"title": "Home & Kitchen", "description": "Home and living products"},
    {"title": "Accessories", "description": "General accessories"},
]


def seed_default_categories():
    for category_data in DEFAULT_CATEGORIES:
        title = category_data["title"]
        existing = ProductCategory.objects(title=title).first()

        if not existing:
            ProductCategory(**category_data).save()
