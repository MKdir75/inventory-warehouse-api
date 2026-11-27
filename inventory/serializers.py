from rest_framework import serializers

from warehouses.models import Warehouse

from .models import Product, Stock, StockMovement


class ProductSerializer(serializers.ModelSerializer):

    class Meta:
        model = Product

        fields = [
            "id",
            "sku",
            "name",
            "description",
            "category",
            "unit",
            "minimum_stock_level",
            "is_active",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]

    def validate_sku(self, value):
        return value.strip().upper()


class StockSerializer(serializers.ModelSerializer):

    product_name = serializers.CharField(
        source="product.name",
        read_only=True,
    )

    product_sku = serializers.CharField(
        source="product.sku",
        read_only=True,
    )

    warehouse_name = serializers.CharField(
        source="warehouse.name",
        read_only=True,
    )

    is_low_stock = serializers.BooleanField(
        read_only=True,
    )

    class Meta:
        model = Stock

        fields = [
            "id",
            "product",
            "product_name",
            "product_sku",
            "warehouse",
            "warehouse_name",
            "quantity",
            "is_low_stock",
            "updated_at",
        ]

        read_only_fields = fields


class StockMovementSerializer(serializers.ModelSerializer):

    product_name = serializers.CharField(
        source="product.name",
        read_only=True,
    )

    warehouse_name = serializers.CharField(
        source="warehouse.name",
        read_only=True,
    )

    created_by_username = serializers.CharField(
        source="created_by.username",
        read_only=True,
        default=None,
    )

    class Meta:
        model = StockMovement

        fields = [
            "id",
            "product",
            "product_name",
            "warehouse",
            "warehouse_name",
            "movement_type",
            "quantity",
            "previous_quantity",
            "new_quantity",
            "reference",
            "notes",
            "created_by",
            "created_by_username",
            "created_at",
        ]

        read_only_fields = fields


class StockOperationSerializer(serializers.Serializer):

    product = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.filter(is_active=True),
    )

    warehouse = serializers.PrimaryKeyRelatedField(
        queryset=Warehouse.objects.filter(is_active=True),
    )

    quantity = serializers.IntegerField(
        min_value=0,
    )

    reference = serializers.CharField(
        max_length=100,
        required=False,
        allow_blank=True,
    )

    notes = serializers.CharField(
        required=False,
        allow_blank=True,
    )

    def validate(self, attrs):

        operation = self.context.get("operation")

        if operation in ["stock_in", "stock_out"] and attrs["quantity"] <= 0:
            raise serializers.ValidationError({
                "quantity": "Quantity must be greater than zero."
            })

        return attrs