import pytest

from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APIClient

from inventory.models import Product
from suppliers.models import Supplier


User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def manager_user(db):
    return User.objects.create_user(
        username="supplier_manager",
        email="manager@example.com",
        password="StrongPassword123!",
        role=User.Role.MANAGER,
    )


@pytest.fixture
def viewer_user(db):
    return User.objects.create_user(
        username="supplier_viewer",
        email="viewer@example.com",
        password="StrongPassword123!",
        role=User.Role.VIEWER,
    )


@pytest.fixture
def product(db):
    return Product.objects.create(
        sku="SUP-PROD-001",
        name="Laptop",
        category="Electronics",
        unit="PCS",
        minimum_stock_level=5,
    )


@pytest.fixture
def supplier(db, product):
    supplier = Supplier.objects.create(
        supplier_code="SUP-001",
        name="ABC Electronics",
        contact_person="John",
        email="abc@example.com",
        phone="01700000000",
        city="Dhaka",
        country="Bangladesh",
    )

    supplier.products.add(product)

    return supplier


@pytest.mark.django_db
def test_manager_can_create_supplier(
    api_client,
    manager_user,
):
    api_client.force_authenticate(user=manager_user)

    payload = {
        "supplier_code": "sup-002",
        "name": "XYZ Electronics",
        "contact_person": "David",
        "email": "xyz@example.com",
        "phone": "01800000000",
        "city": "Dhaka",
        "country": "Bangladesh",
    }

    response = api_client.post(
        reverse("supplier-list"),
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_201_CREATED

    assert Supplier.objects.filter(
        supplier_code="SUP-002"
    ).exists()


@pytest.mark.django_db
def test_viewer_cannot_create_supplier(
    api_client,
    viewer_user,
):
    api_client.force_authenticate(user=viewer_user)

    payload = {
        "supplier_code": "SUP-003",
        "name": "Restricted Supplier",
    }

    response = api_client.post(
        reverse("supplier-list"),
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
def test_authenticated_user_can_list_suppliers(
    api_client,
    viewer_user,
    supplier,
):
    api_client.force_authenticate(user=viewer_user)

    response = api_client.get(
        reverse("supplier-list")
    )

    assert response.status_code == status.HTTP_200_OK


@pytest.mark.django_db
def test_supplier_can_be_assigned_products(
    api_client,
    manager_user,
    product,
):
    api_client.force_authenticate(user=manager_user)

    payload = {
        "supplier_code": "SUP-004",
        "name": "Tech Supplier",
        "products": [product.id],
    }

    response = api_client.post(
        reverse("supplier-list"),
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_201_CREATED

    created_supplier = Supplier.objects.get(
        supplier_code="SUP-004"
    )

    assert created_supplier.products.filter(
        id=product.id
    ).exists()


@pytest.mark.django_db
def test_supplier_code_must_be_unique(
    api_client,
    manager_user,
    supplier,
):
    api_client.force_authenticate(user=manager_user)

    payload = {
        "supplier_code": "SUP-001",
        "name": "Duplicate Supplier",
    }

    response = api_client.post(
        reverse("supplier-list"),
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
def test_unauthenticated_user_cannot_list_suppliers(
    api_client,
):
    response = api_client.get(
        reverse("supplier-list")
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED