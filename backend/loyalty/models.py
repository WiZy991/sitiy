from django.conf import settings
from django.db import models


class LoyaltySettings(models.Model):
    is_enabled = models.BooleanField("Программа включена", default=True)
    cashback_percent = models.DecimalField("Кешбэк, %", max_digits=5, decimal_places=2, default=3)
    max_spend_percent = models.DecimalField("Макс. списание, %", max_digits=5, decimal_places=2, default=100)
    bonus_ttl_days = models.PositiveIntegerField("Срок действия бонусов, дней", default=180)
    welcome_bonus = models.DecimalField("Приветственные бонусы", max_digits=10, decimal_places=2, default=0)

    class Meta:
        verbose_name = "Настройки лояльности"
        verbose_name_plural = "Настройки лояльности"

    def __str__(self):
        return "Настройки лояльности"

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class BonusTransaction(models.Model):
    class Kind(models.TextChoices):
        ACCRUAL = "accrual", "Начисление"
        SPEND = "spend", "Списание"
        CANCEL = "cancel", "Отмена"
        EXPIRE = "expire", "Сгорание"
        WELCOME = "welcome", "Приветственные"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bonus_transactions")
    order = models.ForeignKey("orders.Order", on_delete=models.SET_NULL, null=True, blank=True)
    kind = models.CharField(max_length=16, choices=Kind.choices)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    comment = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Бонусная операция"
        verbose_name_plural = "Бонусные операции"
        ordering = ["-created_at"]
