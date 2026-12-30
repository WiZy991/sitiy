from datetime import time

from django.db import models


class ShopSettings(models.Model):
    min_order_amount = models.DecimalField("Минимальная сумма заказа", max_digits=10, decimal_places=2, default=100)
    city_delivery_price = models.DecimalField("Доставка по городу", max_digits=10, decimal_places=2, default=400)
    free_delivery_from = models.DecimalField("Бесплатная доставка от", max_digits=10, decimal_places=2, default=3000)
    pickup_enabled = models.BooleanField("Самовывоз включён", default=True)
    delivery_enabled = models.BooleanField("Доставка включена", default=True)
    work_hours = models.CharField("Часы работы", max_length=80, default="ежедневно с 8:00 до 22:00")
    opens_at = models.TimeField("Открытие", default=time(8, 0))
    closes_at = models.TimeField("Закрытие", default=time(22, 0))
    phone = models.CharField("Телефон", max_length=32, default="+7 994 000-08-18")
    email = models.EmailField("Email", default="hello@sitiy.local")

    class Meta:
        verbose_name = "Настройки магазина"
        verbose_name_plural = "Настройки магазина"

    def __str__(self):
        return "Настройки магазина"

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class DeliveryZone(models.Model):
    name = models.CharField("Название", max_length=120)
    city = models.CharField("Город", max_length=80, default="Владивосток")
    price = models.DecimalField("Стоимость", max_digits=10, decimal_places=2)
    free_from = models.DecimalField("Бесплатно от", max_digits=10, decimal_places=2, null=True, blank=True)
    min_order_amount = models.DecimalField("Мин. заказ", max_digits=10, decimal_places=2, null=True, blank=True)
    extra_keywords = models.CharField(
        "Ключевые слова адреса",
        max_length=255,
        blank=True,
        help_text="Районы или улицы через запятую. Пусто — зона по умолчанию для города.",
    )
    is_default = models.BooleanField("Зона по умолчанию", default=False)
    is_active = models.BooleanField("Активна", default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Зона доставки"
        verbose_name_plural = "Зоны доставки"
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name


class PickupPoint(models.Model):
    name = models.CharField("Название", max_length=120)
    address = models.CharField("Адрес", max_length=255)
    work_hours = models.CharField("Часы работы", max_length=80, default="8:00–22:00")
    is_active = models.BooleanField("Активна", default=True)

    class Meta:
        verbose_name = "Точка самовывоза"
        verbose_name_plural = "Точки самовывоза"

    def __str__(self):
        return self.name


class DeliverySlot(models.Model):
    start_time = models.TimeField("Начало")
    end_time = models.TimeField("Конец")
    capacity = models.PositiveIntegerField("Лимит заказов", default=20)
    is_active = models.BooleanField("Активен", default=True)

    class Meta:
        verbose_name = "Интервал доставки"
        verbose_name_plural = "Интервалы доставки"
        ordering = ["start_time"]

    def __str__(self):
        return f"{self.start_time.strftime('%H:%M')}–{self.end_time.strftime('%H:%M')}"
