from rest_framework import serializers

from .models import PurchaseOrder, PurchaseOrderItem
from inventory.models import Product
from suppliers.models import Supplier
from warehouses.models import Warehouse


class PurchaseOrderItemSerializer(serializers.ModelSerializer):

    product_name = serializers.CharField(
        source="product.name",
        read_only=True,
    )

    product_sku = serializers.CharField(
        source="product.sku",
        read_only=True,
    )

    line_total = serializers.DecimalField(
        max_digits=14,
        decimal_places=2,
        read_only=True,
    )

    remaining_quantity = serializers.IntegerField(
        read_only=True,
    )

    class Meta:
        model = PurchaseOrderItem

        fields = [
            "id",
            "product",
            "product_name",
            "product_sku",
            "quantity",
            "received_quantity",
            "remaining_quantity",
            "unit_cost",
            "line_total",
        ]

        read_only_fields = [
            "id",
            "received_quantity",
        ]

    def validate_product(self, value):
        if not value.is_active:
            raise serializers.ValidationError(
                "Inactive products cannot be ordered."
            )

        return value

    def validate_quantity(self, value):
        if value < 1:
            raise serializers.ValidationError(
                "Order quantity must be greater than zero."
            )

        return value

    def validate_unit_cost(self, value):
        if value < 0:
            raise serializers.ValidationError(
                "Unit cost cannot be negative."
            )

        return value


class PurchaseOrderSerializer(serializers.ModelSerializer):

    items = PurchaseOrderItemSerializer(
        many=True,
    )

    supplier_name = serializers.CharField(
        source="supplier.name",
        read_only=True,
    )

    warehouse_name = serializers.CharField(
        source="warehouse.name",
        read_only=True,
    )

    created_by_username = serializers.CharField(
        source="created_by.username",
        read_only=True,
    )

    total_amount = serializers.DecimalField(
        max_digits=16,
        decimal_places=2,
        read_only=True,
    )

    class Meta:
        model = PurchaseOrder

        fields = [
            "id",
            "order_number",
            "supplier",
            "supplier_name",
            "warehouse",
            "warehouse_name",
            "status",
            "created_by",
            "created_by_username",
            "expected_delivery_date",
            "ordered_at",
            "received_at",
            "notes",
            "items",
            "total_amount",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "order_number",
            "status",
            "created_by",
            "ordered_at",
            "received_at",
            "created_at",
            "updated_at",
        ]

    def validate_supplier(self, value):
        if not value.is_active:
            raise serializers.ValidationError(
                "Inactive suppliers cannot be used."
            )

        return value

    def validate_warehouse(self, value):
        if not value.is_active:
            raise serializers.ValidationError(
                "Inactive warehouses cannot be used."
            )

        return value

    def validate_items(self, items):
        if not items:
            raise serializers.ValidationError(
                "A purchase order must contain at least one item."
            )

        product_ids = [
            item["product"].id
            for item in items
        ]

        if len(product_ids) != len(set(product_ids)):
            raise serializers.ValidationError(
                "Duplicate products are not allowed in one purchase order."
            )

        return items

    def validate(self, attrs):
        if self.instance:
            if self.instance.status != PurchaseOrder.Status.DRAFT:
                raise serializers.ValidationError(
                    "Only draft purchase orders can be edited."
                )

        return attrs

    def create(self, validated_data):
        items_data = validated_data.pop("items")

        purchase_order = PurchaseOrder.objects.create(
            **validated_data
        )

        PurchaseOrderItem.objects.bulk_create([
            PurchaseOrderItem(
                purchase_order=purchase_order,
                **item_data,
            )
            for item_data in items_data
        ])

        return purchase_order

    def update(self, instance, validated_data):
        items_data = validated_data.pop("items", None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()

        if items_data is not None:
            instance.items.all().delete()

            PurchaseOrderItem.objects.bulk_create([
                PurchaseOrderItem(
                    purchase_order=instance,
                    **item_data,
                )
                for item_data in items_data
            ])

        return instance


class ReceivePurchaseItemSerializer(serializers.Serializer):

    item_id = serializers.IntegerField(
        min_value=1,
    )

    quantity = serializers.IntegerField(
        min_value=1,
    )

    def validate(self, attrs):
        purchase_order = self.context["purchase_order"]

        try:
            item = PurchaseOrderItem.objects.get(
                id=attrs["item_id"],
                purchase_order=purchase_order,
            )
        except PurchaseOrderItem.DoesNotExist:
            raise serializers.ValidationError({
                "item_id": "This item does not belong to this purchase order."
            })

        if attrs["quantity"] > item.remaining_quantity:
            raise serializers.ValidationError({
                "quantity": (
                    f"Only {item.remaining_quantity} units remain "
                    "to be received."
                )
            })

        attrs["item"] = item

        return attrs