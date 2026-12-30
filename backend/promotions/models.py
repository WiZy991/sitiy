from django.db import models
from django.utils import timezone


class PromoCode(models.Model):
    class DiscountType(models.TextChoices):
        PERCENT = "percent", "Процент"
        FIXED = "fixed", "Фиксированная сумма"

    code = models.CharField("Код", max_length=40, unique=True)
    discount_type = models.CharField(max_length=16, choices=DiscountType.choices, default=DiscountType.PERCENT)
    discount_value = models.DecimalField("Размер скидки", max_digits=10, decimal_places=2)
    min_order_amount = models.DecimalField("Мин. сумма", max_digits=10, decimal_places=2, default=0)
    max_uses = models.PositiveIntegerField("Лимит применений", null=True, blank=True)
    used_count = models.PositiveIntegerField("Использован", default=0)
    starts_at = models.DateTimeField("Начало", null=True, blank=True)
    ends_at = models.DateTimeField("Окончание", null=True, blank=True)
    is_active = models.BooleanField("Активен", default=True)
    categories = models.ManyToManyField("catalog.Category", blank=True)
    products = models.ManyToManyField("catalog.Product", blank=True)

    class Meta:
        verbose_name = "Промокод"
        verbose_name_plural = "Промокоды"

    def __str__(self):
        return self.code

    def is_valid_now(self):
        now = timezone.now()
        if not self.is_active:
            return False
        if self.starts_at and now < self.starts_at:
            return False
        if self.ends_at and now > self.ends_at:
            return False
        if self.max_uses is not None and self.used_count >= self.max_uses:
            return False
        return True


class Banner(models.Model):
    class Theme(models.TextChoices):
        LIGHT = "light", "Светлый текст"
        DARK = "dark", "Тёмный текст"

    title = models.CharField("Заголовок", max_length=160)
    kicker = models.CharField("Надзаголовок", max_length=80, blank=True)
    subtitle = models.CharField("Подзаголовок", max_length=255, blank=True)
    image = models.ImageField("Изображение", upload_to="slides/", blank=True)
    link = models.CharField("Ссылка", max_length=255, blank=True)
    button_text = models.CharField("Текст кнопки", max_length=40, default="Заказать")
    theme = models.CharField("Тема текста", max_length=12, choices=Theme.choices, default=Theme.LIGHT)
    bg_color = models.CharField("Цвет фона", max_length=16, default="#8c2b28")
    sort_order = models.PositiveIntegerField("Порядок", default=0)
    is_active = models.BooleanField("Показывать", default=True)
    starts_at = models.DateTimeField("Показывать с", null=True, blank=True)
    ends_at = models.DateTimeField("Показывать до", null=True, blank=True)

    class Meta:
        verbose_name = "Слайд карусели"
        verbose_name_plural = "Карусель на главной"
        ordering = ["sort_order", "id"]

    def __str__(self):
        return self.title

    def is_visible_now(self):
        now = timezone.now()
        if not self.is_active:
            return False
        if self.starts_at and now < self.starts_at:
            return False
        if self.ends_at and now > self.ends_at:
            return False
        return True
