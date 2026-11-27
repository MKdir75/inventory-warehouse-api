from django.db import transaction
from django.db.models import Prefetch, F
from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from common.permissions.roles import IsManager, IsStaffOrAbove

from inventory.models import Stock, StockMovement

from .models import PurchaseOrder, PurchaseOrderItem
from .serializers import (
    PurchaseOrderSerializer,
    ReceivePurchaseItemSerializer,
)


class PurchaseOrderViewSet(viewsets.ModelViewSet):

    serializer_class = PurchaseOrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            PurchaseOrder.objects
            .select_related(
                "supplier",
                "warehouse",
                "created_by",
            )
            .prefetch_related(
                Prefetch(
                    "items",
                    queryset=PurchaseOrderItem.objects.select_related(
                        "product"
                    ),
                )
            )
        )

    def get_permissions(self):
        if self.action in [
            "create",
            "update",
            "partial_update",
            "destroy",
            "submit",
            "cancel",
        ]:
            return [IsManager()]

        if self.action == "receive":
            return [IsStaffOrAbove()]

        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    def destroy(self, request, *args, **kwargs):
        purchase_order = self.get_object()

        if purchase_order.status != PurchaseOrder.Status.DRAFT:
            raise ValidationError(
                "Only draft purchase orders can be deleted. "
                "Use the cancel action for other orders."
            )

        return super().destroy(request, *args, **kwargs)

    @action(
        detail=True,
        methods=["post"],
    )
    def submit(self, request, pk=None):
        purchase_order = self.get_object()

        if purchase_order.status != PurchaseOrder.Status.DRAFT:
            raise ValidationError(
                "Only draft purchase orders can be submitted."
            )

        if not purchase_order.items.exists():
            raise ValidationError(
                "A purchase order must contain at least one item."
            )

        purchase_order.status = PurchaseOrder.Status.ORDERED
        purchase_order.ordered_at = timezone.now()

        purchase_order.save(
            update_fields=[
                "status",
                "ordered_at",
                "updated_at",
            ]
        )

        return Response(
            PurchaseOrderSerializer(
                purchase_order,
                context={"request": request},
            ).data,
            status=status.HTTP_200_OK,
        )

    @action(
        detail=True,
        methods=["post"],
    )
    def receive(self, request, pk=None):

        with transaction.atomic():

            purchase_order = get_object_or_404(
                PurchaseOrder.objects.select_for_update(),
                pk=pk,
            )

            if purchase_order.status not in [
                PurchaseOrder.Status.ORDERED,
                PurchaseOrder.Status.PARTIALLY_RECEIVED,
            ]:
                raise ValidationError(
                    "Only ordered or partially received "
                    "purchase orders can receive items."
                )

            serializer = ReceivePurchaseItemSerializer(
                data=request.data,
                context={
                    "purchase_order": purchase_order,
                },
            )

            serializer.is_valid(raise_exception=True)

            item_id = serializer.validated_data["item_id"]
            received_quantity = serializer.validated_data["quantity"]

            item = get_object_or_404(
                PurchaseOrderItem.objects.select_for_update(),
                pk=item_id,
                purchase_order=purchase_order,
            )

            if received_quantity > item.remaining_quantity:
                raise ValidationError({
                    "quantity": (
                        f"Only {item.remaining_quantity} units "
                        "can be received."
                    )
                })

            stock, _ = Stock.objects.get_or_create(
                product=item.product,
                warehouse=purchase_order.warehouse,
                defaults={
                    "quantity": 0,
                },
            )

            stock = Stock.objects.select_for_update().get(
                pk=stock.pk,
            )

            previous_quantity = stock.quantity

            stock.quantity += received_quantity

            stock.save(
                update_fields=[
                    "quantity",
                    "updated_at",
                ]
            )

            item.received_quantity += received_quantity

            item.save(
                update_fields=[
                    "received_quantity",
                    "updated_at",
                ]
            )

            StockMovement.objects.create(
                product=item.product,
                warehouse=purchase_order.warehouse,
                movement_type="IN",
                quantity=received_quantity,
                previous_quantity=previous_quantity,
                new_quantity=stock.quantity,
                reference=purchase_order.order_number,
                notes=(
                    f"Purchase order receiving: "
                    f"{purchase_order.order_number}"
                ),
                created_by=request.user,
            )

            all_items_received = not purchase_order.items.filter(
                received_quantity__lt=F("quantity")
            ).exists()

            if all_items_received:
                purchase_order.status = PurchaseOrder.Status.RECEIVED
                purchase_order.received_at = timezone.now()
            else:
                purchase_order.status = (
                    PurchaseOrder.Status.PARTIALLY_RECEIVED
                )

            purchase_order.save(
                update_fields=[
                    "status",
                    "received_at",
                    "updated_at",
                ]
            )

        return Response(
            {
                "message": "Purchase item received successfully.",
                "received_quantity": received_quantity,
                "stock_quantity": stock.quantity,
                "purchase_order": PurchaseOrderSerializer(
                    purchase_order,
                    context={"request": request},
                ).data,
            },
            status=status.HTTP_200_OK,
        )

    @action(
        detail=True,
        methods=["post"],
    )
    def cancel(self, request, pk=None):

        purchase_order = self.get_object()

        if purchase_order.status in [
            PurchaseOrder.Status.RECEIVED,
            PurchaseOrder.Status.CANCELLED,
        ]:
            raise ValidationError(
                "This purchase order cannot be cancelled."
            )

        purchase_order.status = PurchaseOrder.Status.CANCELLED

        purchase_order.save(
            update_fields=[
                "status",
                "updated_at",
            ]
        )

        return Response(
            {
                "message": "Purchase order cancelled successfully.",
                "order_number": purchase_order.order_number,
                "status": purchase_order.status,
            },
            status=status.HTTP_200_OK,
        )