from django.contrib import admin
from django.urls import path, include
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny


@api_view(["GET"])
@permission_classes([AllowAny])
def health_check(request):
    return Response({
        "status": "healthy",
        "service": "Inventory & Warehouse Management API",
    })


urlpatterns = [
    path("admin/", admin.site.urls),

    path("api/health/", health_check),

    path("api/auth/", include("accounts.urls")),
    path("api/warehouses/", include("warehouses.urls")),
    path("api/suppliers/", include("suppliers.urls")),
    path("api/inventory/", include("inventory.urls")),
    path("api/purchasing/", include("purchasing.urls")),
]
