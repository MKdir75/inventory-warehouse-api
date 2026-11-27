from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from common.permissions.roles import IsManager

from .models import Supplier
from .serializers import SupplierSerializer


class SupplierViewSet(viewsets.ModelViewSet):

    queryset = Supplier.objects.prefetch_related(
        "products"
    ).all()

    serializer_class = SupplierSerializer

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