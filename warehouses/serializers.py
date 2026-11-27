from django.contrib.auth import get_user_model

from rest_framework import serializers

from .models import Warehouse


User = get_user_model()


class WarehouseSerializer(serializers.ModelSerializer):

    manager_username = serializers.CharField(
        source="manager.username",
        read_only=True,
        default=None,
    )

    class Meta:
        model = Warehouse

        fields = [
            "id",
            "name",
            "code",
            "address",
            "city",
            "country",
            "manager",
            "manager_username",
            "is_active",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "manager_username",
            "created_at",
            "updated_at",
        ]

    def validate_code(self, value):

        return value.strip().upper()

    def validate_manager(self, manager):

        if manager is None:
            return manager

        if manager.role not in [
            User.Role.ADMIN,
            User.Role.MANAGER,
        ]:
            raise serializers.ValidationError(
                "Only ADMIN or MANAGER users can manage a warehouse."
            )

        return manager