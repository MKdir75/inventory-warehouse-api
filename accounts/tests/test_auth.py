import pytest

from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status


User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def test_user(db):
    return User.objects.create_user(
        username="testuser",
        email="test@example.com",
        password="StrongPassword123!",
    )


@pytest.mark.django_db
def test_user_registration(api_client):

    payload = {
        "username": "newuser",
        "email": "new@example.com",
        "password": "StrongPassword123!",
        "password2": "StrongPassword123!",
    }

    response = api_client.post(
        "/api/auth/register/",
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_201_CREATED

    assert User.objects.filter(
        username="newuser"
    ).exists()

    user = User.objects.get(username="newuser")

    assert user.role == User.Role.VIEWER


@pytest.mark.django_db
def test_registration_password_mismatch(api_client):

    payload = {
        "username": "newuser",
        "email": "new@example.com",
        "password": "StrongPassword123!",
        "password2": "DifferentPassword123!",
    }

    response = api_client.post(
        "/api/auth/register/",
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
def test_user_login(api_client, test_user):

    payload = {
        "username": "testuser",
        "password": "StrongPassword123!",
    }

    response = api_client.post(
        "/api/auth/login/",
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK

    assert "access" in response.data
    assert "refresh" in response.data


@pytest.mark.django_db
def test_user_profile(api_client, test_user):

    api_client.force_authenticate(user=test_user)

    response = api_client.get("/api/auth/profile/")

    assert response.status_code == status.HTTP_200_OK

    assert response.data["username"] == "testuser"
    assert response.data["email"] == "test@example.com"
    assert response.data["role"] == "VIEWER"


@pytest.mark.django_db
def test_unauthenticated_profile(api_client):

    response = api_client.get("/api/auth/profile/")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_token_refresh(api_client, test_user):

    login_response = api_client.post(
        "/api/auth/login/",
        {
            "username": "testuser",
            "password": "StrongPassword123!",
        },
        format="json",
    )

    refresh_token = login_response.data["refresh"]

    response = api_client.post(
        "/api/auth/token/refresh/",
        {"refresh": refresh_token},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    assert "access" in response.data


@pytest.mark.django_db
def test_user_cannot_change_own_role(
    api_client,
    test_user,
):
    api_client.force_authenticate(user=test_user)

    response = api_client.patch(
        "/api/auth/profile/",
        {
            "role": "ADMIN",
        },
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK

    test_user.refresh_from_db()

    assert test_user.role == User.Role.VIEWER
    assert response.data["role"] == User.Role.VIEWER


@pytest.mark.django_db
def test_registration_cannot_assign_admin_role(api_client):

    payload = {
        "username": "malicious_user",
        "email": "malicious@example.com",
        "password": "StrongPassword123!",
        "password2": "StrongPassword123!",
        "role": "ADMIN",
    }

    response = api_client.post(
        "/api/auth/register/",
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_201_CREATED

    user = User.objects.get(
        username="malicious_user"
    )

    assert user.role == User.Role.VIEWER
