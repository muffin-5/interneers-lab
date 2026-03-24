from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from inventory.serializers.product_serializer import ProductSerializer
from inventory.utils.response import error_response, success_response
from inventory.services.product_service import ProductService


@api_view(["POST"])
def create_product(request):
    serializer = ProductSerializer(data=request.data)

    if serializer.is_valid():
        try:
            product = ProductService().create_product(serializer.validated_data)
            response_data = ProductSerializer(product).data
            return success_response(response_data, status.HTTP_201_CREATED)

        except Exception as e:
            return error_response(
                "Error creating product",
                str(e),
                status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    return error_response(
        "Invalid product data",
        serializer.errors,
        status.HTTP_400_BAD_REQUEST,
    )


@api_view(["GET"])
def list_products(request):
    # add pagination to list_products
    try:
        page = int(request.GET.get("page", 1))
        limit = min(int(request.GET.get("limit", 10)), 50)
        page = max(page, 1)
        limit = max(1, min(limit, 50))
        category = request.GET.get("category")
        brand = request.GET.get("brand")
        recent = request.GET.get("recent", "").lower() == "true"
        sort_by = request.GET.get("sort_by", "-updated_at")
    except ValueError:
        return error_response(
            "Invalid pagination parameters. Must be positive integers.",
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    skip = (page - 1) * limit

    try:
        products, total_items = ProductService().list_products(
            skip,
            limit,
            category,
            brand,
            recent,
            sort_by,
        )
        total_pages = (total_items + limit - 1) // limit
        serialized_products = [ProductSerializer(p).data for p in products]

        return Response(
            {
                "pagination": {
                    "current_page": page,
                    "limit": limit,
                    "total_items": total_items,
                    "total_pages": total_pages,
                    "has_next": page < total_pages,
                    "has_previous": page > 1,
                },
                "data": serialized_products,
            }
        )
    except Exception as e:
        return error_response(
            "Failed to retrieve products",
            str(e),
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


@api_view(["GET"])
def get_product(request, pk):
    product = ProductService().get_product(pk)
    if not product:
        return error_response(
            "Product not found",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    return success_response(ProductSerializer(product).data)


@api_view(["PUT"])
def update_product(request, pk):
    serializer = ProductSerializer(data=request.data)

    if serializer.is_valid():
        product = ProductService().update_product(pk, serializer.validated_data)

        if not product:
            return error_response(
                "Product not found",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        return success_response(ProductSerializer(product).data)

    return error_response(
        "Invalid product data",
        serializer.errors,
        status.HTTP_400_BAD_REQUEST,
    )


@api_view(["DELETE"])
def delete_product(request, pk):
    success = ProductService().delete_product(pk)

    if not success:
        return error_response(
            "Product not found",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    return success_response(None, status.HTTP_204_NO_CONTENT)
