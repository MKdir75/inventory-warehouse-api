import pytest

from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APIClient

from warehouses.models import Warehouse


User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def admin_user(db):
    return User.objects.create_user(
        username="admin",
        email="admin@example.com",
        password="StrongPassword123!",
        role=User.Role.ADMIN,
    )


@pytest.fixture
def manager_user(db):
    return User.objects.create_user(
        username="manager",
        email="manager@example.com",
        password="StrongPassword123!",
        role=User.Role.MANAGER,
    )


@pytest.fixture
def viewer_user(db):
    return User.objects.create_user(
        username="viewer",
        email="viewer@example.com",
        password="StrongPassword123!",
        role=User.Role.VIEWER,
    )


@pytest.fixture
def warehouse(db, manager_user):
    return Warehouse.objects.create(
        name="Main Warehouse",
        code="WH-001",
        address="Dhaka",
        city="Dhaka",
        country="Bangladesh",
        manager=manager_user,
    )


@pytest.mark.django_db
def test_authenticated_user_can_list_warehouses(
    api_client,
    viewer_user,
    warehouse,
):
    api_client.force_authenticate(user=viewer_user)

    response = api_client.get(
        reverse("warehouse-list")
    )

    assert response.status_code == status.HTTP_200_OK


@pytest.mark.django_db
def test_manager_can_create_warehouse(
    api_client,
    manager_user,
):
    api_client.force_authenticate(user=manager_user)

    payload = {
        "name": "Second Warehouse",
        "code": "WH-002",
        "address": "Chattogram",
        "city": "Chattogram",
        "country": "Bangladesh",
    }

    response = api_client.post(
        reverse("warehouse-list"),
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_201_CREATED

    assert Warehouse.objects.filter(
        code="WH-002"
    ).exists()


@pytest.mark.django_db
def test_viewer_cannot_create_warehouse(
    api_client,
    viewer_user,
):
    api_client.force_authenticate(user=viewer_user)

    payload = {
        "name": "Restricted Warehouse",
        "code": "WH-003",
        "address": "Dhaka",
        "city": "Dhaka",
        "country": "Bangladesh",
    }

    response = api_client.post(
        reverse("warehouse-list"),
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
def test_warehouse_code_must_be_unique(
    api_client,
    manager_user,
    warehouse,
):
    api_client.force_authenticate(user=manager_user)

    payload = {
        "name": "Duplicate Warehouse",
        "code": "WH-001",
        "address": "Dhaka",
        "city": "Dhaka",
        "country": "Bangladesh",
    }

    response = api_client.post(
        reverse("warehouse-list"),
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
def test_unauthenticated_user_cannot_list_warehouses(
    api_client,
):
    response = api_client.get(
        reverse("warehouse-list")
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED