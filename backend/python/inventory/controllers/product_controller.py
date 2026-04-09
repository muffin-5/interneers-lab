import csv
from email.policy import HTTP
import io
import stat

from isort import file
from rest_framework.decorators import api_view, parser_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser

from inventory.serializers.product_serializer import ProductSerializer
from inventory.utils.response import error_response, success_response
from inventory.services.product_service import ProductService


def _parse_pagination(request):
    page = int(request.GET.get("page", 1))
    limit = int(request.GET.get("limit", 10))
    page = max(page, 1)
    limit = max(1, min(limit, 50))
    skip = (page - 1) * limit
    return skip, limit, page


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

    try:
        skip, limit, page = _parse_pagination(request)

        raw_categories = request.GET.getlist("categories")
        if len(raw_categories) == 1 and "," in raw_categories[0]:
            category_ids = [
                x.strip() for x in raw_categories[0].split(",") if x.strip()
            ]
        else:
            category_ids = [x.strip() for x in raw_categories if x.strip()]

        brand = request.GET.get("brand")
        recent = request.GET.get("recent", "").lower() == "true"
        sort_by = request.GET.get("sort_by", "-updated_at")
        search = request.GET.get("search")

        min_price_raw = request.GET.get("min_price")
        max_price_raw = request.GET.get("max_price")
        min_price = float(min_price_raw) if min_price_raw is not None else None
        max_price = float(max_price_raw) if max_price_raw is not None else None

        products, total_items = ProductService().list_products(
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

        total_pages = (total_items + limit - 1) // limit
        serialized_products = [ProductSerializer(p).data for p in products]

        return Response(
            {
                "status": "success",
                "pagination": {
                    "current_page": page,
                    "limit": limit,
                    "total_items": total_items,
                    "total_pages": total_pages,
                    "has_next": page < total_pages,
                    "has_previous": page > 1,
                },
                "data": serialized_products,
            },
            status=status.HTTP_200_OK,
        )
    except ValueError as e:
        return error_response(
            "Invalid query parameter",
            str(e),
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    except Exception as e:
        return error_response(
            "Failed to retrieve products",
            str(e),
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


@api_view(["GET"])
def list_products_by_category(request, category_id):
    try:
        skip, limit, page = _parse_pagination(request)
        sort_by = request.GET.get("sort_by", "-updated_at")

        products, total_items = ProductService().list_products_by_category(
            category_id=category_id, skip=skip, limit=limit, sort_by=sort_by
        )

        if products is None:
            return error_response(
                "Category not found",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        total_pages = (total_items + limit - 1) // limit
        serialized_products = [ProductSerializer(p).data for p in products]

        return Response(
            {
                "status": "success",
                "pagination": {
                    "current_page": page,
                    "limit": limit,
                    "total_items": total_items,
                    "total_pages": total_pages,
                    "has_next": page < total_pages,
                    "has_previous": page > 1,
                },
                "data": serialized_products,
            },
            status=status.HTTP_200_OK,
        )
    except ValueError as e:
        return error_response(
            "Invalid query parameter",
            str(e),
            status_code=status.HTTP_400_BAD_REQUEST,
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


@api_view(["POST"])
def assign_product_category(request, pk):
    category_id = request.data.get("category_id")
    if not category_id:
        return error_response(
            "category_id is required",
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    product, error = ProductService().assign_product_to_category(pk, category_id)
    if error == "product_not_found":
        return error_response(
            "Product not found",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    elif error == "category_not_found":
        return error_response(
            "Category not found",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    return success_response(ProductSerializer(product).data)


@api_view(["DELETE"])
def remove_product_category(request, pk):
    product, error = ProductService().remove_product_from_category(pk)
    if error == "product_not_found":
        return error_response(
            "Product not found",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    return success_response(ProductSerializer(product).data)


@api_view(["POST"])
@parser_classes([MultiPartParser, FormParser])
def bulk_upload_products_csv(request):
    file_obj = request.FILES.get("file")
    if not file_obj:
        return error_response(
            "CSV file is required under 'file'",
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    try:
        decoded = file_obj.read().decode("utf-8")
        reader = csv.DictReader(io.StringIO(decoded))
        required_headers = {
            "name",
            "description",
            "price",
            "brand",
            "quantity",
            "category",
        }

        if not reader.fieldnames or not required_headers.issubset(
            set(reader.fieldnames)
        ):
            return error_response(
                "Invalid CSV headers",
                {
                    "required": sorted(required_headers),
                    "received": reader.fieldnames or [],
                },
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        rows = list(reader)
        result = ProductService().bulk_create_products_from_csv(rows)

        response_status = (
            status.HTTP_201_CREATED
            if not result["failed_rows"]
            else status.HTTP_207_MULTI_STATUS
        )
        return success_response(result, response_status)

    except Exception as exc:
        return error_response(
            "Failed to process CSV file",
            str(exc),
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
