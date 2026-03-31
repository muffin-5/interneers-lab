from dns import serial
from rest_framework.decorators import api_view
from rest_framework import status

from inventory.serializers.product_category_serializer import ProductCategorySerializer
from inventory.services.product_category_service import ProductCategoryService
from inventory.utils.response import error_response, success_response
from mongoengine.errors import ValidationError, NotUniqueError


@api_view(["POST"])
def create_category(request):
    serializer = ProductCategorySerializer(data=request.data)
    if not serializer.is_valid():
        return error_response(
            "Invalid category data",
            serializer.errors,
            status.HTTP_400_BAD_REQUEST,
        )

    try:
        category = ProductCategoryService.create_category(serializer.validated_data)
        return success_response(
            ProductCategorySerializer(category).data,
            status.HTTP_201_CREATED,
        )
    except NotUniqueError:
        return error_response(
            "Category title already exists",
            {"title": ["Category with this title already exists."]},
            status.HTTP_400_BAD_REQUEST,
        )
    except ValidationError as e:
        return error_response(
            "Invalid category data",
            str(e),
            status.HTTP_400_BAD_REQUEST,
        )
    except Exception as e:
        return error_response(
            "Error creating category",
            str(e),
            status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


@api_view(["GET"])
def list_categories(request):
    categories = ProductCategoryService.list_categories()
    data = [ProductCategorySerializer(c).data for c in categories]
    return success_response(data, status.HTTP_200_OK)


@api_view(["GET"])
def get_category(request, category_id):
    category = ProductCategoryService.get_category(category_id)
    if not category:
        return error_response(
            "Category not found",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    return success_response(
        ProductCategorySerializer(category).data,
        status.HTTP_200_OK,
    )


@api_view(["PUT"])
def update_category(request, category_id):
    serializer = ProductCategorySerializer(data=request.data)
    if not serializer.is_valid():
        return error_response(
            "Invalid category data",
            serializer.errors,
            status.HTTP_400_BAD_REQUEST,
        )

    try:
        category = ProductCategoryService.update_category(
            category_id, serializer.validated_data
        )
        if not category:
            return error_response(
                "Category not found",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        return success_response(
            ProductCategorySerializer(category).data,
            status.HTTP_200_OK,
        )
    except Exception as e:
        return error_response(
            "Error updating category",
            str(e),
            status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


@api_view(["DELETE"])
def delete_category(request, category_id):
    try:
        success, error_code = ProductCategoryService.delete_category(category_id)
        if not success:
            if error_code == ("not_found", "category_not_found"):
                return error_response(
                    "Category not found",
                    status_code=status.HTTP_404_NOT_FOUND,
                )
            elif error_code == "category_has_products":
                return error_response(
                    "Cannot delete category with assigned products",
                    status_code=status.HTTP_409_CONFLICT,
                )

        return success_response(
            {"message": "Category deleted successfully"},
            status.HTTP_204_NO_CONTENT,
        )
    except Exception as e:
        return error_response(
            "Error deleting category",
            str(e),
            status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
