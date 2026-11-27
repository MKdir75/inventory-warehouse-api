from django.contrib import admin

from .models import Warehouse


@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "name",
        "code",
        "city",
        "country",
        "manager",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
        "city",
        "country",
    )

    search_fields = (
        "name",
        "code",
        "city",
        "country",
    )

    ordering = (
        "name",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )