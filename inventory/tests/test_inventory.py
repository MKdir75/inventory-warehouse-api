import pytest

from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APIClient

from inventory.models import Product, Stock, StockMovement
from warehouses.models import Warehouse


User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def manager_user(db):
    return User.objects.create_user(
        username="inventory_manager",
        email="manager@example.com",
        password="StrongPassword123!",
        role=User.Role.MANAGER,
    )


@pytest.fixture
def staff_user(db):
    return User.objects.create_user(
        username="inventory_staff",
        email="staff@example.com",
        password="StrongPassword123!",
        role=User.Role.STAFF,
    )


@pytest.fixture
def viewer_user(db):
    return User.objects.create_user(
        username="inventory_viewer",
        email="viewer@example.com",
        password="StrongPassword123!",
        role=User.Role.VIEWER,
    )


@pytest.fixture
def warehouse(db, manager_user):
    return Warehouse.objects.create(
        name="Main Warehouse",
        code="WH-INV-001",
        address="Dhaka",
        city="Dhaka",
        country="Bangladesh",
        manager=manager_user,
    )


@pytest.fixture
def product(db):
    return Product.objects.create(
        sku="PROD-001",
        name="Laptop",
        category="Electronics",
        unit="PCS",
        minimum_stock_level=5,
    )


@pytest.mark.django_db
def test_manager_can_create_product(
    api_client,
    manager_user,
):
    api_client.force_authenticate(user=manager_user)

    payload = {
        "sku": "PROD-002",
        "name": "Keyboard",
        "description": "Mechanical keyboard",
        "category": "Electronics",
        "unit": "PCS",
        "minimum_stock_level": 10,
    }

    response = api_client.post(
        reverse("product-list"),
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_201_CREATED

    assert Product.objects.filter(
        sku="PROD-002"
    ).exists()


@pytest.mark.django_db
def test_viewer_cannot_create_product(
    api_client,
    viewer_user,
):
    api_client.force_authenticate(user=viewer_user)

    payload = {
        "sku": "PROD-003",
        "name": "Mouse",
        "unit": "PCS",
    }

    response = api_client.post(
        reverse("product-list"),
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
def test_staff_can_add_stock(
    api_client,
    staff_user,
    product,
    warehouse,
):
    api_client.force_authenticate(user=staff_user)

    payload = {
        "product": product.id,
        "warehouse": warehouse.id,
        "quantity": 20,
        "reference": "PURCHASE-001",
        "notes": "Initial stock",
    }

    response = api_client.post(
        reverse("stock-stock-in"),
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK

    stock = Stock.objects.get(
        product=product,
        warehouse=warehouse,
    )

    assert stock.quantity == 20

    assert StockMovement.objects.filter(
        movement_type=StockMovement.MovementType.IN,
        new_quantity=20,
    ).exists()


@pytest.mark.django_db
def test_staff_can_remove_stock(
    api_client,
    staff_user,
    product,
    warehouse,
):
    Stock.objects.create(
        product=product,
        warehouse=warehouse,
        quantity=20,
    )

    api_client.force_authenticate(user=staff_user)

    payload = {
        "product": product.id,
        "warehouse": warehouse.id,
        "quantity": 5,
        "reference": "SALE-001",
    }

    response = api_client.post(
        reverse("stock-stock-out"),
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK

    stock = Stock.objects.get(
        product=product,
        warehouse=warehouse,
    )

    assert stock.quantity == 15


@pytest.mark.django_db
def test_stock_out_rejects_insufficient_quantity(
    api_client,
    staff_user,
    product,
    warehouse,
):
    Stock.objects.create(
        product=product,
        warehouse=warehouse,
        quantity=5,
    )

    api_client.force_authenticate(user=staff_user)

    payload = {
        "product": product.id,
        "warehouse": warehouse.id,
        "quantity": 10,
    }

    response = api_client.post(
        reverse("stock-stock-out"),
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST

    stock = Stock.objects.get(
        product=product,
        warehouse=warehouse,
    )

    assert stock.quantity == 5


@pytest.mark.django_db
def test_viewer_cannot_add_stock(
    api_client,
    viewer_user,
    product,
    warehouse,
):
    api_client.force_authenticate(user=viewer_user)

    payload = {
        "product": product.id,
        "warehouse": warehouse.id,
        "quantity": 10,
    }

    response = api_client.post(
        reverse("stock-stock-in"),
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
def test_low_stock_filter(
    api_client,
    viewer_user,
    product,
    warehouse,
):
    Stock.objects.create(
        product=product,
        warehouse=warehouse,
        quantity=3,
    )

    api_client.force_authenticate(user=viewer_user)

    response = api_client.get(
        reverse("stock-list"),
        {"low_stock": "true"},
    )

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data["results"]) == 1


@pytest.mark.django_db
def test_unauthenticated_user_cannot_view_stock(
    api_client,
):
    response = api_client.get(
        reverse("stock-list")
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED



@pytest.mark.django_db
def test_staff_cannot_create_product(
    api_client,
    staff_user,
):
    api_client.force_authenticate(user=staff_user)

    payload = {
        "sku": "PROD-STAFF",
        "name": "Staff Product",
        "unit": "PCS",
    }

    response = api_client.post(
        reverse("product-list"),
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
def test_manager_can_add_stock(
    api_client,
    manager_user,
    product,
    warehouse,
):
    api_client.force_authenticate(user=manager_user)

    payload = {
        "product": product.id,
        "warehouse": warehouse.id,
        "quantity": 15,
    }

    response = api_client.post(
        reverse("stock-stock-in"),
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK

    stock = Stock.objects.get(
        product=product,
        warehouse=warehouse,
    )

    assert stock.quantity == 15


@pytest.mark.django_db
def test_admin_can_create_product(
    api_client,
    db,
):
    admin_user = User.objects.create_user(
        username="inventory_admin",
        email="admin@example.com",
        password="StrongPassword123!",
        role=User.Role.ADMIN,
    )

    api_client.force_authenticate(user=admin_user)

    payload = {
        "sku": "PROD-ADMIN",
        "name": "Admin Product",
        "unit": "PCS",
    }

    response = api_client.post(
        reverse("product-list"),
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_201_CREATED

    assert Product.objects.filter(
        sku="PROD-ADMIN"
    ).exists()


@pytest.mark.django_db
def test_admin_can_add_stock(
    api_client,
    product,
    warehouse,
    db,
):
    admin_user = User.objects.create_user(
        username="stock_admin",
        email="stockadmin@example.com",
        password="StrongPassword123!",
        role=User.Role.ADMIN,
    )

    api_client.force_authenticate(user=admin_user)

    payload = {
        "product": product.id,
        "warehouse": warehouse.id,
        "quantity": 25,
    }

    response = api_client.post(
        reverse("stock-stock-in"),
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK

    stock = Stock.objects.get(
        product=product,
        warehouse=warehouse,
    )

    assert stock.quantity == 25


@pytest.mark.django_db
def test_viewer_cannot_remove_stock(
    api_client,
    viewer_user,
    product,
    warehouse,
):
    Stock.objects.create(
        product=product,
        warehouse=warehouse,
        quantity=20,
    )

    api_client.force_authenticate(user=viewer_user)

    payload = {
        "product": product.id,
        "warehouse": warehouse.id,
        "quantity": 5,
    }

    response = api_client.post(
        reverse("stock-stock-out"),
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN

    stock = Stock.objects.get(
        product=product,
        warehouse=warehouse,
    )

    assert stock.quantity == 20


@pytest.mark.django_db
def test_viewer_cannot_adjust_stock(
    api_client,
    viewer_user,
    product,
    warehouse,
):
    Stock.objects.create(
        product=product,
        warehouse=warehouse,
        quantity=20,
    )

    api_client.force_authenticate(user=viewer_user)

    payload = {
        "product": product.id,
        "warehouse": warehouse.id,
        "quantity": 50,
    }

    response = api_client.post(
        reverse("stock-adjust"),
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN

    stock = Stock.objects.get(
        product=product,
        warehouse=warehouse,
    )

    assert stock.quantity == 20
