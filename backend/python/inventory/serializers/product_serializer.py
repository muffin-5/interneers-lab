from rest_framework import serializers
from inventory.models.product_category import ProductCategory


class ProductSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    name = serializers.CharField(max_length=200)
    description = serializers.CharField(required=False)
    category = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    price = serializers.FloatField()
    brand = serializers.CharField(max_length=100)
    quantity = serializers.IntegerField()
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Price must be a positive number.")
        return value

    def validate_quantity(self, value):
        if value < 0:
            raise serializers.ValidationError(
                "Quantity must be a non-negative integer."
            )
        return value

    def validate_name(self, value):
        if not value.strip():
            raise serializers.ValidationError("Name cannot be empty.")
        return value.strip()

    def validate_brand(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Brand is required and cannot be empty.")
        return value.strip()

    def validate_category(self, value):
        if value in (None, ""):
            return None

        category = ProductCategory.objects(id=value).first()
        if not category:
            raise serializers.ValidationError("Invalid category ID.")
        return category

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["category"] = (
            str(instance.category.id) if getattr(instance, "category", None) else None
        )
        data["category_title"] = (
            instance.category.title if getattr(instance, "category", None) else None
        )
        return data
