from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        CUSTOMER = "customer", "Покупатель"
        OWNER = "owner", "Владелец"
        ADMIN = "admin", "Администратор"
        ORDER_MANAGER = "order_manager", "Менеджер заказов"
        CONTENT_MANAGER = "content_manager", "Контент-менеджер"
        WAREHOUSE = "warehouse", "Складской сотрудник"

    phone = models.CharField("Телефон", max_length=20, unique=True, null=True, blank=True)
    role = models.CharField("Роль", max_length=32, choices=Role.choices, default=Role.CUSTOMER)
    bonus_balance = models.DecimalField("Бонусный баланс", max_digits=10, decimal_places=2, default=0)
    marketing_consent = models.BooleanField("Согласие на рассылку", default=False)

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        return self.get_full_name() or self.phone or self.username


class Address(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="addresses")
    title = models.CharField("Название", max_length=80, default="Дом")
    city = models.CharField("Город", max_length=80, default="Владивосток")
    street = models.CharField("Улица", max_length=160)
    house = models.CharField("Дом", max_length=20)
    building = models.CharField("Корпус", max_length=20, blank=True)
    apartment = models.CharField("Квартира", max_length=20, blank=True)
    entrance = models.CharField("Подъезд", max_length=20, blank=True)
    floor = models.CharField("Этаж", max_length=20, blank=True)
    intercom = models.CharField("Домофон", max_length=40, blank=True)
    comment = models.CharField("Комментарий", max_length=255, blank=True)
    is_default = models.BooleanField("По умолчанию", default=False)

    class Meta:
        verbose_name = "Адрес"
        verbose_name_plural = "Адреса"

    def __str__(self):
        return f"{self.city}, {self.street}, {self.house}"

    def as_text(self):
        parts = [self.city, f"ул. {self.street}", f"д. {self.house}"]
        if self.building:
            parts.append(f"корп. {self.building}")
        if self.apartment:
            parts.append(f"кв. {self.apartment}")
        if self.entrance:
            parts.append(f"подъезд {self.entrance}")
        if self.floor:
            parts.append(f"этаж {self.floor}")
        if self.intercom:
            parts.append(f"домофон {self.intercom}")
        return ", ".join(parts)


class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="favorites")
    product = models.ForeignKey("catalog.Product", on_delete=models.CASCADE, related_name="favorited_by")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Избранное"
        verbose_name_plural = "Избранное"
        unique_together = ("user", "product")
