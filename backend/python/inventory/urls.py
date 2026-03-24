from django.urls import path
from .controllers import product_controller

urlpatterns = [
    path("products/", product_controller.list_products, name="list_products"),
    path("products/create/", product_controller.create_product, name="create_product"),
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
]
