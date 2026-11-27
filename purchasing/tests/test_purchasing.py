import pytest

from decimal import Decimal
from django.urls import reverse
from rest_framework.test import APIClient

from accounts.models import User
from inventory.models import Product, Stock, StockMovement
from suppliers.models import Supplier
from warehouses.models import Warehouse
from purchasing.models import PurchaseOrder, PurchaseOrderItem


@pytest.fixture
def admin_user(db):
    return User.objects.create_user(
        username="purchase_admin",
        email="purchase_admin@example.com",
        password="TestPassword123!",
        role="ADMIN",
    )


@pytest.fixture
def staff_user(db):
    return User.objects.create_user(
        username="purchase_staff",
        email="purchase_staff@example.com",
        password="TestPassword123!",
        role="STAFF",
    )


@pytest.fixture
def viewer_user(db):
    return User.objects.create_user(
        username="purchase_viewer",
        email="purchase_viewer@example.com",
        password="TestPassword123!",
        role="VIEWER",
    )


@pytest.fixture
def supplier(db):
    return Supplier.objects.create(
        supplier_code="SUP-001",
        name="Test Supplier",
    )


@pytest.fixture
def warehouse(db):
    return Warehouse.objects.create(
        name="Main Warehouse",
        code="WH-001",
        address="Dhaka",
        city="Dhaka",
        country="Bangladesh",
    )


@pytest.fixture
def product(db):
    return Product.objects.create(
        sku="PROD-001",
        name="Test Product",
        category="Electronics",
        unit="piece",
        minimum_stock_level=10,
    )


@pytest.fixture
def purchase_order(db, admin_user, supplier, warehouse, product):
    order = PurchaseOrder.objects.create(
        supplier=supplier,
        warehouse=warehouse,
        created_by=admin_user,
        notes="Test purchase order",
    )

    PurchaseOrderItem.objects.create(
        purchase_order=order,
        product=product,
        quantity=10,
        unit_cost=Decimal("100.00"),
    )

    return order


@pytest.fixture
def api_client():
    return APIClient()


@pytest.mark.django_db
def test_admin_can_create_purchase_order(
    api_client,
    admin_user,
    supplier,
    warehouse,
    product,
):
    api_client.force_authenticate(user=admin_user)

    url = reverse("purchase-order-list")

    payload = {
        "supplier": supplier.id,
        "warehouse": warehouse.id,
        "notes": "First purchase order",
        "items": [
            {
                "product": product.id,
                "quantity": 10,
                "unit_cost": "100.00",
            }
        ],
    }

    response = api_client.post(
        url,
        payload,
        format="json",
    )

    assert response.status_code == 201
    assert PurchaseOrder.objects.count() == 1
    assert PurchaseOrderItem.objects.count() == 1

    order = PurchaseOrder.objects.first()

    assert order.status == PurchaseOrder.Status.DRAFT
    assert order.created_by == admin_user


@pytest.mark.django_db
def test_viewer_cannot_create_purchase_order(
    api_client,
    viewer_user,
    supplier,
    warehouse,
    product,
):
    api_client.force_authenticate(user=viewer_user)

    url = reverse("purchase-order-list")

    payload = {
        "supplier": supplier.id,
        "warehouse": warehouse.id,
        "items": [
            {
                "product": product.id,
                "quantity": 5,
                "unit_cost": "50.00",
            }
        ],
    }

    response = api_client.post(
        url,
        payload,
        format="json",
    )

    assert response.status_code == 403
    assert PurchaseOrder.objects.count() == 0


@pytest.mark.django_db
def test_admin_can_submit_purchase_order(
    api_client,
    admin_user,
    purchase_order,
):
    api_client.force_authenticate(user=admin_user)

    url = reverse(
        "purchase-order-submit",
        kwargs={"pk": purchase_order.id},
    )

    response = api_client.post(url)

    assert response.status_code == 200

    purchase_order.refresh_from_db()

    assert purchase_order.status == PurchaseOrder.Status.ORDERED
    assert purchase_order.ordered_at is not None


@pytest.mark.django_db
def test_staff_can_receive_purchase_items(
    api_client,
    staff_user,
    purchase_order,
    product,
    warehouse,
):
    purchase_order.status = PurchaseOrder.Status.ORDERED
    purchase_order.save()

    api_client.force_authenticate(user=staff_user)

    item = purchase_order.items.first()

    url = reverse(
        "purchase-order-receive",
        kwargs={"pk": purchase_order.id},
    )

    response = api_client.post(
        url,
        {
            "item_id": item.id,
            "quantity": 5,
        },
        format="json",
    )

    assert response.status_code == 200

    item.refresh_from_db()

    stock = Stock.objects.get(
        product=product,
        warehouse=warehouse,
    )

    assert item.received_quantity == 5
    assert stock.quantity == 5

    assert StockMovement.objects.filter(
        product=product,
        warehouse=warehouse,
        movement_type="IN",
        quantity=5,
    ).exists()

    purchase_order.refresh_from_db()

    assert (
        purchase_order.status
        == PurchaseOrder.Status.PARTIALLY_RECEIVED
    )


@pytest.mark.django_db
def test_purchase_order_becomes_received_when_all_items_received(
    api_client,
    staff_user,
    purchase_order,
):
    purchase_order.status = PurchaseOrder.Status.ORDERED
    purchase_order.save()

    api_client.force_authenticate(user=staff_user)

    item = purchase_order.items.first()

    url = reverse(
        "purchase-order-receive",
        kwargs={"pk": purchase_order.id},
    )

    response = api_client.post(
        url,
        {
            "item_id": item.id,
            "quantity": 10,
        },
        format="json",
    )

    assert response.status_code == 200

    purchase_order.refresh_from_db()

    assert purchase_order.status == PurchaseOrder.Status.RECEIVED
    assert purchase_order.received_at is not None


@pytest.mark.django_db
def test_cannot_receive_more_than_ordered_quantity(
    api_client,
    staff_user,
    purchase_order,
):
    purchase_order.status = PurchaseOrder.Status.ORDERED
    purchase_order.save()

    api_client.force_authenticate(user=staff_user)

    item = purchase_order.items.first()

    url = reverse(
        "purchase-order-receive",
        kwargs={"pk": purchase_order.id},
    )

    response = api_client.post(
        url,
        {
            "item_id": item.id,
            "quantity": 11,
        },
        format="json",
    )

    assert response.status_code == 400

    item.refresh_from_db()

    assert item.received_quantity == 0


@pytest.mark.django_db
def test_viewer_cannot_receive_purchase_items(
    api_client,
    viewer_user,
    purchase_order,
):
    purchase_order.status = PurchaseOrder.Status.ORDERED
    purchase_order.save()

    api_client.force_authenticate(user=viewer_user)

    item = purchase_order.items.first()

    url = reverse(
        "purchase-order-receive",
        kwargs={"pk": purchase_order.id},
    )

    response = api_client.post(
        url,
        {
            "item_id": item.id,
            "quantity": 1,
        },
        format="json",
    )

    assert response.status_code == 403


@pytest.mark.django_db
def test_unauthenticated_user_cannot_list_purchase_orders(
    api_client,
):
    url = reverse("purchase-order-list")

    response = api_client.get(url)

    assert response.status_code == 401


@pytest.mark.django_db
def test_purchase_order_total_amount(
    purchase_order,
):
    assert purchase_order.total_amount == Decimal("1000.00")


@pytest.mark.django_db
def test_purchase_order_cannot_be_edited_after_submission(
    api_client,
    admin_user,
    purchase_order,
):
    purchase_order.status = PurchaseOrder.Status.ORDERED
    purchase_order.save()

    api_client.force_authenticate(user=admin_user)

    url = reverse(
        "purchase-order-detail",
        kwargs={"pk": purchase_order.id},
    )

    response = api_client.patch(
        url,
        {
            "notes": "Trying to edit submitted order",
        },
        format="json",
    )

    assert response.status_code == 400