from django.contrib import admin

from .models import Product, Stock, StockMovement


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "sku",
        "name",
        "category",
        "unit",
        "minimum_stock_level",
        "is_active",
    )

    list_filter = (
        "category",
        "is_active",
    )

    search_fields = (
        "sku",
        "name",
        "category",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )


@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "product",
        "warehouse",
        "quantity",
        "get_low_stock_status",
        "updated_at",
    )

    list_filter = (
        "warehouse",
        "product",
    )

    search_fields = (
        "product__name",
        "product__sku",
        "warehouse__name",
    )

    readonly_fields = (
        "updated_at",
    )

    @admin.display(description="Low Stock")
    def get_low_stock_status(self, obj):
        return obj.is_low_stock


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "product",
        "warehouse",
        "movement_type",
        "quantity",
        "previous_quantity",
        "new_quantity",
        "created_by",
        "created_at",
    )

    list_filter = (
        "movement_type",
        "warehouse",
        "created_at",
    )

    search_fields = (
        "product__name",
        "product__sku",
        "reference",
    )

    readonly_fields = (
        "product",
        "warehouse",
        "movement_type",
        "quantity",
        "previous_quantity",
        "new_quantity",
        "reference",
        "notes",
        "created_by",
        "created_at",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False