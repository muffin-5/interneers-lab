from datetime import datetime, timedelta
from mongoengine import ValidationError
from inventory.models.product_category import ProductCategory
from ..models.product import Product
from mongoengine.queryset.visitor import Q


class ProductRepository:
    ALLOWED_SORT_FIELDS = {"name", "price", "quantity", "created_at", "updated_at"}

    @staticmethod
    def _validate_sort_by(sort_by: str):
        raw = sort_by[1:] if sort_by.startswith("-") else sort_by
        if raw not in ProductRepository.ALLOWED_SORT_FIELDS:
            raise ValueError(
                f"Invalid sort_by '{sort_by}'. Allowed fields: "
                f"{', '.join(sorted(ProductRepository.ALLOWED_SORT_FIELDS))}"
            )

    @staticmethod
    def create_product(data):
        product = Product(**data)
        product.save()
        return product

    @staticmethod
    def get_product(product_id):
        try:
            return Product.objects(id=product_id).first()
        except ValidationError:
            return None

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
        ProductRepository._validate_sort_by(sort_by)

        if min_price is not None and min_price < 0:
            raise ValueError("min_price must be >= 0")
        if max_price is not None and max_price < 0:
            raise ValueError("max_price must be >= 0")
        if min_price is not None and max_price is not None and min_price > max_price:
            raise ValueError("min_price cannot be greater than max_price")

        query = Product.objects

        if category_ids:
            categories = []
            for category_id in category_ids:
                try:
                    category = ProductCategory.objects(id=category_id).first()
                except ValidationError:
                    raise ValueError(f"Invalid category id: {category_id}")
                if not category:
                    raise ValueError(f"Category not found for id: {category_id}")
                categories.append(category)

            query = query.filter(category__in=categories)

        if brand:
            query = query.filter(brand__iexact=brand)

        if min_price is not None:
            query = query.filter(price__gte=min_price)

        if max_price is not None:
            query = query.filter(price__lte=max_price)

        if search:
            search = search.strip()
            if search:
                query = query.filter(
                    Q(name__icontains=search) | Q(description__icontains=search)
                )

        if recent:
            time_threshold = datetime.utcnow() - timedelta(days=7)
            query = query.filter(updated_at__gte=time_threshold)

        query = query.order_by(sort_by)
        total_items = query.count()
        products = query.skip(skip).limit(limit)
        return products, total_items

    @staticmethod
    def list_products_by_category(category_id, skip=0, limit=10, sort_by="-updated_at"):
        ProductRepository._validate_sort_by(sort_by)

        try:
            category = ProductCategory.objects(id=category_id).first()
        except ValidationError:
            return None, 0

        if not category:
            return None, 0

        query = Product.objects(category=category).order_by(sort_by)
        total_items = query.count()
        products = query.skip(skip).limit(limit)
        return products, total_items

    @staticmethod
    def update_product(product_id, data):
        try:
            product = Product.objects(id=product_id).first()
        except ValidationError:
            return None

        if not product:
            return None

        for key, value in data.items():
            setattr(product, key, value)

        product.updated_at = datetime.utcnow()
        product.save()
        return product

    @staticmethod
    def delete_product(product_id):
        try:
            product = Product.objects(id=product_id).first()
        except ValidationError:
            return False

        if not product:
            return False

        product.delete()
        return True

    @staticmethod
    def assign_product_to_category(product_id, category_id):
        try:
            product = Product.objects(id=product_id).first()
        except ValidationError:
            return None, "product_not_found"
        if not product:
            return None, "product_not_found"

        try:
            category = ProductCategory.objects(id=category_id).first()
        except ValidationError:
            return None, "category_not_found"
        if not category:
            return None, "category_not_found"

        product.category = category
        product.updated_at = datetime.utcnow()
        product.save()
        return product, None

    @staticmethod
    def remove_product_from_category(product_id):
        try:
            product = Product.objects(id=product_id).first()
        except ValidationError:
            return None, "product_not_found"
        if not product:
            return None, "product_not_found"

        product.category = None
        product.updated_at = datetime.utcnow()
        product.save()
        return product, None

    @staticmethod
    def bulk_create_products_from_csv(rows):
        created_count = 0
        failed_rows = []

        for idx, row in enumerate(rows, start=1):
            try:
                category = None
                category_id = row.get("category")
                if category_id:
                    category = ProductCategory.objects(id=category_id).first()
                    if not category:
                        raise ValueError("Invalid category id")

                payload = {
                    "name": row.get("name", "").strip(),
                    "description": row.get("description", "").strip(),
                    "price": float(row.get("price", 0)),
                    "quantity": int(row.get("quantity", 0)),
                    "brand": row.get("brand", "").strip(),
                    "category": category,
                }

                if not payload["brand"]:
                    raise ValueError("Brand is required")

                product = Product(**payload)
                product.save()
                created_count += 1
            except Exception as exc:
                failed_rows.append({"row_number": idx, "row": row, "error": str(exc)})

        return {"created_count": created_count, "failed_rows": failed_rows}
