from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from common.permissions.roles import IsManager

from .models import Warehouse
from .serializers import WarehouseSerializer


class WarehouseViewSet(viewsets.ModelViewSet):

    queryset = Warehouse.objects.select_related(
        "manager"
    ).all()

    serializer_class = WarehouseSerializer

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