import uuid

from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator


def generate_order_number():
    return f"PO-{uuid.uuid4().hex[:12].upper()}"


class PurchaseOrder(models.Model):

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        ORDERED = "ORDERED", "Ordered"
        PARTIALLY_RECEIVED = "PARTIALLY_RECEIVED", "Partially Received"
        RECEIVED = "RECEIVED", "Received"
        CANCELLED = "CANCELLED", "Cancelled"

    order_number = models.CharField(
        max_length=20,
        unique=True,
        default=generate_order_number,
        editable=False,
    )

    supplier = models.ForeignKey(
        "suppliers.Supplier",
        on_delete=models.PROTECT,
        related_name="purchase_orders",
    )

    warehouse = models.ForeignKey(
        "warehouses.Warehouse",
        on_delete=models.PROTECT,
        related_name="purchase_orders",
    )

    status = models.CharField(
        max_length=25,
        choices=Status.choices,
        default=Status.DRAFT,
        db_index=True,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="created_purchase_orders",
    )

    expected_delivery_date = models.DateField(
        null=True,
        blank=True,
    )

    ordered_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    received_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    notes = models.TextField(
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "created_at"]),
            models.Index(fields=["supplier", "status"]),
        ]

    def __str__(self):
        return self.order_number

    @property
    def total_amount(self):
        return sum(
            item.line_total
            for item in self.items.all()
        )


class PurchaseOrderItem(models.Model):

    purchase_order = models.ForeignKey(
        PurchaseOrder,
        on_delete=models.CASCADE,
        related_name="items",
    )

    product = models.ForeignKey(
        "inventory.Product",
        on_delete=models.PROTECT,
        related_name="purchase_order_items",
    )

    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
    )

    received_quantity = models.PositiveIntegerField(
        default=0,
    )

    unit_cost = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(
                fields=["purchase_order", "product"],
                name="unique_product_per_purchase_order",
            ),
            models.CheckConstraint(
                condition=models.Q(quantity__gte=1),
                name="purchase_item_quantity_positive",
            ),
            models.CheckConstraint(
                condition=models.Q(received_quantity__gte=0),
                name="purchase_item_received_nonnegative",
            ),
            models.CheckConstraint(
                condition=models.Q(
                    received_quantity__lte=models.F("quantity")
                ),
                name="purchase_item_received_not_exceed_ordered",
            ),
        ]

    def __str__(self):
        return (
            f"{self.purchase_order.order_number} - "
            f"{self.product.name}"
        )

    @property
    def line_total(self):
        return self.quantity * self.unit_cost

    @property
    def remaining_quantity(self):
        return self.quantity - self.received_quantity