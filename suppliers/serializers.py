from rest_framework import serializers

from inventory.models import Product

from .models import Supplier


class SupplierSerializer(serializers.ModelSerializer):

    products = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.filter(is_active=True),
        many=True,
        required=False,
    )

    product_names = serializers.SlugRelatedField(
        source="products",
        slug_field="name",
        many=True,
        read_only=True,
    )

    class Meta:
        model = Supplier

        fields = [
            "id",
            "supplier_code",
            "name",
            "contact_person",
            "email",
            "phone",
            "address",
            "city",
            "country",
            "products",
            "product_names",
            "notes",
            "is_active",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "product_names",
            "created_at",
            "updated_at",
        ]

    def validate_supplier_code(self, value):
        return value.strip().upper()

    def validate_name(self, value):
        return value.strip()