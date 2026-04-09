from django.apps import AppConfig


class InventoryConfig(AppConfig):
    name = "inventory"

    def ready(self):
        from .seeds.product_categories import seed_default_categories

        seed_default_categories()
