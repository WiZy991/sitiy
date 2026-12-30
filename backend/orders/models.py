from django.conf import settings
from django.db import models


class Order(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Новый"
        CONFIRMED = "confirmed", "Подтверждён"
        ASSEMBLING = "assembling", "Собирается"
        READY = "ready", "Готов к выдаче / Передан курьеру"
        DONE = "done", "Выполнен"
        CANCELLED = "cancelled", "Отменён"

    class Fulfillment(models.TextChoices):
        DELIVERY = "delivery", "Доставка"
        PICKUP = "pickup", "Самовывоз"

    class PaymentMethod(models.TextChoices):
        CASH = "cash", "Наличные при получении"
        CARD = "card", "Карта при получении"
        QR = "qr", "QR при получении"

    class PaymentStatus(models.TextChoices):
        PENDING = "pending", "Ожидает"
        PAID = "paid", "Оплачен"
        FAILED = "failed", "Ошибка"
        REFUNDED = "refunded", "Возврат"
        PARTIAL_REFUND = "partial_refund", "Частичный возврат"

    number = models.CharField("Номер", max_length=32, unique=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="orders"
    )
    status = models.CharField("Статус", max_length=20, choices=Status.choices, default=Status.NEW)
    fulfillment = models.CharField("Способ получения", max_length=16, choices=Fulfillment.choices)
    payment_method = models.CharField("Способ оплаты", max_length=16, choices=PaymentMethod.choices)
    payment_status = models.CharField("Статус оплаты", max_length=20, choices=PaymentStatus.choices, default=PaymentStatus.PENDING)
    customer_name = models.CharField("Имя", max_length=120)
    customer_phone = models.CharField("Телефон", max_length=20)
    customer_email = models.EmailField("Email", blank=True)
    city = models.CharField(max_length=80, blank=True)
    street = models.CharField(max_length=160, blank=True)
    house = models.CharField(max_length=20, blank=True)
    building = models.CharField(max_length=20, blank=True)
    apartment = models.CharField(max_length=20, blank=True)
    entrance = models.CharField(max_length=20, blank=True)
    floor = models.CharField(max_length=20, blank=True)
    intercom = models.CharField(max_length=40, blank=True)
    address_text = models.CharField("Адрес", max_length=400, blank=True)
    pickup_point = models.ForeignKey(
        "delivery.PickupPoint", on_delete=models.SET_NULL, null=True, blank=True
    )
    delivery_zone = models.ForeignKey(
        "delivery.DeliveryZone", on_delete=models.SET_NULL, null=True, blank=True
    )
    delivery_date = models.DateField(null=True, blank=True)
    delivery_slot = models.ForeignKey(
        "delivery.DeliverySlot", on_delete=models.SET_NULL, null=True, blank=True
    )
    comment = models.TextField("Комментарий", blank=True)
    courier_comment = models.TextField("Комментарий курьеру", blank=True)
    leave_at_door = models.BooleanField("Оставить у двери", default=False)
    replacement_policy = models.CharField(
        "Если товара нет",
        max_length=20,
        choices=[("call", "Позвонить и согласовать"), ("skip", "Убрать без звонка")],
        default="call",
    )
    change_from = models.CharField("Сдача с", max_length=40, blank=True)
    contact_channel = models.CharField("Канал связи", max_length=20, default="phone")
    promo_code = models.CharField(max_length=40, blank=True)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    bonus_spent = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    bonus_accrued = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    delivery_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField("Итого", max_digits=10, decimal_places=2, default=0)
    privacy_accepted = models.BooleanField(default=False)
    offer_accepted = models.BooleanField(default=False)
    idempotency_key = models.CharField(max_length=64, unique=True, null=True, blank=True)
    cancel_reason = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField("Создан", auto_now_add=True)
    updated_at = models.DateTimeField("Обновлён", auto_now=True)

    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["number"]),
            models.Index(fields=["customer_phone"]),
            models.Index(fields=["status", "created_at"]),
        ]

    def __str__(self):
        return self.number


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey("catalog.Product", on_delete=models.SET_NULL, null=True)
    product_name = models.CharField(max_length=180)
    sku = models.CharField(max_length=40)
    unit_label = models.CharField(max_length=40, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.DecimalField(max_digits=8, decimal_places=2)
    line_total = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        verbose_name = "Позиция заказа"
        verbose_name_plural = "Позиции заказа"


class OrderStatusHistory(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="status_history")
    status = models.CharField(max_length=20, choices=Order.Status.choices)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    comment = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "История статуса"
        verbose_name_plural = "История статусов"
        ordering = ["created_at"]


class OrderNote(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="notes")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Внутренняя заметка"
        verbose_name_plural = "Внутренние заметки"
        ordering = ["-created_at"]


class AuditLog(models.Model):
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=80)
    object_type = models.CharField(max_length=80)
    object_id = models.CharField(max_length=40)
    payload = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Журнал действий"
        verbose_name_plural = "Журнал действий"
        ordering = ["-created_at"]
