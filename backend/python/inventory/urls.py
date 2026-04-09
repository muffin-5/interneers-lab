from django.urls import path

from inventory.controllers import product_category_controller
from .controllers import product_controller

urlpatterns = [
    # Product APIs
    path("products/", product_controller.list_products, name="list_products"),
    path("products/create/", product_controller.create_product, name="create_product"),
    path(
        "products/bulk-upload-csv/",
        product_controller.bulk_upload_products_csv,
        name="bulk_upload_products_csv",
    ),
    path("products/<str:pk>/", product_controller.get_product, name="get_product"),
    path(
        "products/<str:pk>/update/",
        product_controller.update_product,
        name="update_product",
    ),
    path(
        "products/<str:pk>/delete/",
        product_controller.delete_product,
        name="delete_product",
    ),
    # Product Advanced APIs
    path(
        "products/<str:pk>/assign-category/",
        product_controller.assign_product_category,
        name="assign_product_category",
    ),
    path(
        "products/<str:pk>/remove-category/",
        product_controller.remove_product_category,
        name="remove_product_category",
    ),
    # Category CRUD APIs
    path(
        "categories/",
        product_category_controller.list_categories,
        name="list_categories",
    ),
    path(
        "categories/create/",
        product_category_controller.create_category,
        name="create_category",
    ),
    path(
        "categories/<str:category_id>/",
        product_category_controller.get_category,
        name="get_category",
    ),
    path(
        "categories/<str:category_id>/update/",
        product_category_controller.update_category,
        name="update_category",
    ),
    path(
        "categories/<str:category_id>/delete/",
        product_category_controller.delete_category,
        name="delete_category",
    ),
    # Category nested data API
    path(
        "categories/<str:category_id>/products/",
        product_controller.list_products_by_category,
        name="list_products_by_category",
    ),
]
