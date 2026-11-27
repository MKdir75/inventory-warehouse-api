from django.contrib import admin

from .models import PurchaseOrder, PurchaseOrderItem


class PurchaseOrderItemInline(admin.TabularInline):
    model = PurchaseOrderItem
    extra = 0
    readonly_fields = (
        "received_quantity",
        "created_at",
        "updated_at",
    )


@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(admin.ModelAdmin):

    list_display = (
        "order_number",
        "supplier",
        "warehouse",
        "status",
        "created_by",
        "expected_delivery_date",
        "created_at",
    )

    list_filter = (
        "status",
        "created_at",
        "expected_delivery_date",
    )

    search_fields = (
        "order_number",
        "supplier__name",
        "warehouse__name",
    )

    readonly_fields = (
        "order_number",
        "created_by",
        "ordered_at",
        "received_at",
        "created_at",
        "updated_at",
    )

    inlines = [PurchaseOrderItemInline]


@admin.register(PurchaseOrderItem)
class PurchaseOrderItemAdmin(admin.ModelAdmin):

    list_display = (
        "purchase_order",
        "product",
        "quantity",
        "received_quantity",
        "unit_cost",
    )

    list_filter = (
        "purchase_order__status",
    )

    search_fields = (
        "purchase_order__order_number",
        "product__name",
        "product__sku",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )