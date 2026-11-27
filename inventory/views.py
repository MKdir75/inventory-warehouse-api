from django.db import transaction
from django.db.models import F

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from common.permissions.roles import IsManager, IsStaffOrAbove

from .models import Product, Stock, StockMovement
from .serializers import (
    ProductSerializer,
    StockSerializer,
    StockMovementSerializer,
    StockOperationSerializer,
)


class ProductViewSet(viewsets.ModelViewSet):

    queryset = Product.objects.all()

    serializer_class = ProductSerializer

    def get_permissions(self):

        if self.request.method in [
            "POST",
            "PUT",
            "PATCH",
            "DELETE",
        ]:
            permission_classes = [
                IsAuthenticated,
                IsManager,
            ]

        else:
            permission_classes = [
                IsAuthenticated,
            ]

        return [
            permission()
            for permission in permission_classes
        ]


class StockViewSet(viewsets.ReadOnlyModelViewSet):

    queryset = Stock.objects.select_related(
        "product",
        "warehouse",
    ).all()

    serializer_class = StockSerializer

    permission_classes = [
        IsAuthenticated,
    ]

    def get_queryset(self):

        queryset = super().get_queryset()

        product_id = self.request.query_params.get("product")
        warehouse_id = self.request.query_params.get("warehouse")
        low_stock = self.request.query_params.get("low_stock")

        if product_id:
            queryset = queryset.filter(
                product_id=product_id
            )

        if warehouse_id:
            queryset = queryset.filter(
                warehouse_id=warehouse_id
            )

        if low_stock == "true":
            queryset = queryset.filter(
                quantity__lte=F("product__minimum_stock_level")
            )

        return queryset

    def get_permissions(self):

        if self.action in [
            "stock_in",
            "stock_out",
            "adjust",
        ]:
            permission_classes = [
                IsAuthenticated,
                IsStaffOrAbove,
            ]

        else:
            permission_classes = [
                IsAuthenticated,
            ]

        return [
            permission()
            for permission in permission_classes
        ]

    def perform_stock_operation(
        self,
        request,
        operation,
    ):

        input_serializer = StockOperationSerializer(
            data=request.data,
            context={
                "operation": operation,
            },
        )

        input_serializer.is_valid(
            raise_exception=True
        )

        data = input_serializer.validated_data

        with transaction.atomic():

            stock, created = Stock.objects.get_or_create(
                product=data["product"],
                warehouse=data["warehouse"],
                defaults={
                    "quantity": 0,
                },
            )

            stock = Stock.objects.select_for_update().get(
                pk=stock.pk
            )

            previous_quantity = stock.quantity
            requested_quantity = data["quantity"]

            if operation == "stock_in":

                new_quantity = (
                    previous_quantity + requested_quantity
                )

                movement_type = StockMovement.MovementType.IN

                movement_quantity = requested_quantity

            elif operation == "stock_out":

                if requested_quantity > previous_quantity:
                    raise ValidationError({
                        "quantity": (
                            "Insufficient stock. "
                            f"Available quantity: {previous_quantity}."
                        )
                    })

                new_quantity = (
                    previous_quantity - requested_quantity
                )

                movement_type = StockMovement.MovementType.OUT

                movement_quantity = requested_quantity

            else:

                new_quantity = requested_quantity

                movement_type = (
                    StockMovement.MovementType.ADJUSTMENT
                )

                movement_quantity = abs(
                    new_quantity - previous_quantity
                )

            stock.quantity = new_quantity

            stock.save(
                update_fields=[
                    "quantity",
                    "updated_at",
                ]
            )

            StockMovement.objects.create(
                product=data["product"],
                warehouse=data["warehouse"],
                movement_type=movement_type,
                quantity=movement_quantity,
                previous_quantity=previous_quantity,
                new_quantity=new_quantity,
                reference=data.get("reference", ""),
                notes=data.get("notes", ""),
                created_by=request.user,
            )

        return Response(
            StockSerializer(stock).data,
            status=status.HTTP_200_OK,
        )

    @action(
        detail=False,
        methods=["post"],
        url_path="stock-in",
    )
    def stock_in(self, request):

        return self.perform_stock_operation(
            request,
            "stock_in",
        )

    @action(
        detail=False,
        methods=["post"],
        url_path="stock-out",
    )
    def stock_out(self, request):

        return self.perform_stock_operation(
            request,
            "stock_out",
        )

    @action(
        detail=False,
        methods=["post"],
        url_path="adjust",
    )
    def adjust(self, request):

        return self.perform_stock_operation(
            request,
            "adjust",
        )


class StockMovementViewSet(viewsets.ReadOnlyModelViewSet):

    queryset = StockMovement.objects.select_related(
        "product",
        "warehouse",
        "created_by",
    ).all()

    serializer_class = StockMovementSerializer

    permission_classes = [
        IsAuthenticated,
    ]

    def get_queryset(self):

        queryset = super().get_queryset()

        product_id = self.request.query_params.get("product")
        warehouse_id = self.request.query_params.get("warehouse")
        movement_type = self.request.query_params.get(
            "movement_type"
        )

        if product_id:
            queryset = queryset.filter(
                product_id=product_id
            )

        if warehouse_id:
            queryset = queryset.filter(
                warehouse_id=warehouse_id
            )

        if movement_type:
            queryset = queryset.filter(
                movement_type=movement_type.upper()
            )

        return queryset