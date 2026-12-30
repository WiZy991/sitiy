from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from cart.models import Cart, CartItem
from cart.services import calculate_cart
from catalog.models import Category, Product
from delivery.models import DeliveryZone, PickupPoint, ShopSettings
from notifications.models import NotificationTemplate
from orders.models import Order
from orders.services import change_status
from promotions.models import PromoCode


class StoreFlowTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Супы", slug="supy")
        self.product = Product.objects.create(
            category=self.category,
            name="Борщ",
            slug="borshch",
            sku="SUP-TEST",
            price=Decimal("300.00"),
            stock=Decimal("5"),
            min_quantity=Decimal("1"),
            quantity_step=Decimal("1"),
        )
        ShopSettings.objects.create(min_order_amount=100, city_delivery_price=400, free_delivery_from=3000)
        DeliveryZone.objects.create(name="Город", price=400, free_from=3000, is_default=True)
        self.pickup = PickupPoint.objects.create(name="Калинина", address="ул. Калинина, 11А")
        NotificationTemplate.objects.create(
            event=NotificationTemplate.Event.ORDER_CREATED_CUSTOMER,
            subject="Заказ {number}",
            body="{name} {total}",
        )
        NotificationTemplate.objects.create(
            event=NotificationTemplate.Event.ORDER_CREATED_STAFF,
            subject="Новый {number}",
            body="{phone}",
        )
        self.client = APIClient()

    def test_cart_recalculates_on_server(self):
        response = self.client.post("/api/v1/cart/items/", {"product_id": self.product.id, "quantity": 2}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Decimal(response.data["subtotal"]), Decimal("600.00"))
        self.assertEqual(Decimal(str(response.data["items"][0]["price"])), Decimal("300.00"))

    def test_client_price_is_ignored(self):
        response = self.client.post(
            "/api/v1/cart/items/",
            {"product_id": self.product.id, "quantity": 1, "price": 1},
            format="json",
        )
        self.assertEqual(Decimal(response.data["subtotal"]), Decimal("300.00"))

    def test_promo_and_free_delivery(self):
        PromoCode.objects.create(code="SYTYY10", discount_type="percent", discount_value=10, min_order_amount=100)
        self.product.price = Decimal("4000")
        self.product.stock = Decimal("2")
        self.product.save()
        self.client.post("/api/v1/cart/items/", {"product_id": self.product.id, "quantity": 1}, format="json")
        response = self.client.post("/api/v1/cart/promo/", {"code": "SYTYY10"}, format="json")
        self.assertEqual(Decimal(response.data["discount_amount"]), Decimal("400.00"))
        self.assertEqual(Decimal(response.data["delivery_price"]), Decimal("0.00"))
        self.assertEqual(Decimal(response.data["total"]), Decimal("3600.00"))

    def test_guest_checkout_reserves_stock(self):
        self.client.post("/api/v1/cart/items/", {"product_id": self.product.id, "quantity": 2}, format="json")
        response = self.client.post(
            "/api/v1/orders/checkout/",
            {
                "customer_name": "Иван",
                "customer_phone": "89940000002",
                "customer_email": "ivan@example.com",
                "fulfillment": "pickup",
                "payment_method": "cash",
                "pickup_point_id": self.pickup.id,
                "privacy_accepted": True,
                "offer_accepted": True,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201, response.data)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, Decimal("3"))
        order = Order.objects.get(number=response.data["number"])
        self.assertEqual(order.total, Decimal("600.00"))
        self.assertEqual(order.items.count(), 1)

    def test_cancel_restores_stock(self):
        self.client.post("/api/v1/cart/items/", {"product_id": self.product.id, "quantity": 1}, format="json")
        response = self.client.post(
            "/api/v1/orders/checkout/",
            {
                "customer_name": "Иван",
                "customer_phone": "+79940000003",
                "fulfillment": "pickup",
                "payment_method": "card",
                "pickup_point_id": self.pickup.id,
                "privacy_accepted": True,
                "offer_accepted": True,
            },
            format="json",
        )
        order = Order.objects.get(number=response.data["number"])
        User = get_user_model()
        staff = User.objects.create_user(username="staff", password="pass", is_staff=True)
        change_status(order, Order.Status.CANCELLED, user=staff, comment="Нет курьера")
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, Decimal("5"))

    def test_online_payment_is_rejected(self):
        self.client.post("/api/v1/cart/items/", {"product_id": self.product.id, "quantity": 1}, format="json")
        response = self.client.post(
            "/api/v1/orders/checkout/",
            {
                "customer_name": "Иван",
                "customer_phone": "89940000004",
                "fulfillment": "pickup",
                "payment_method": "online",
                "pickup_point_id": self.pickup.id,
                "privacy_accepted": True,
                "offer_accepted": True,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 400)

    def test_limited_stock_warning(self):
        cart = Cart.objects.create(session_key="abc")
        CartItem.objects.create(cart=cart, product=self.product, quantity=Decimal("9"))
        data = calculate_cart(cart, fulfillment="pickup")
        self.assertEqual(data["items"][0]["status"], "limited")
        self.assertEqual(data["items"][0]["quantity"], Decimal("5"))
        self.assertTrue(data["can_checkout"])
