from django.contrib import admin

from .models import Supplier


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "supplier_code",
        "name",
        "contact_person",
        "email",
        "phone",
        "city",
        "country",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
        "city",
        "country",
    )

    search_fields = (
        "supplier_code",
        "name",
        "contact_person",
        "email",
        "phone",
    )

    filter_horizontal = (
        "products",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )