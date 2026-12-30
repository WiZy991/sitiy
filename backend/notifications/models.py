from django.db import models


class NotificationTemplate(models.Model):
    class Channel(models.TextChoices):
        EMAIL = "email", "Email"
        SMS = "sms", "SMS"

    class Event(models.TextChoices):
        ORDER_CREATED_CUSTOMER = "order_created_customer", "Заказ принят — покупатель"
        ORDER_CREATED_STAFF = "order_created_staff", "Новый заказ — сотрудники"
        ORDER_STATUS = "order_status", "Смена статуса"
        ORDER_CANCELLED = "order_cancelled", "Заказ отменён"

    event = models.CharField(max_length=40, choices=Event.choices, unique=True)
    channel = models.CharField(max_length=16, choices=Channel.choices, default=Channel.EMAIL)
    subject = models.CharField(max_length=180)
    body = models.TextField()
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Шаблон уведомления"
        verbose_name_plural = "Шаблоны уведомлений"

    def __str__(self):
        return self.get_event_display()


class NotificationLog(models.Model):
    event = models.CharField(max_length=40)
    recipient = models.CharField(max_length=180)
    subject = models.CharField(max_length=180, blank=True)
    body = models.TextField(blank=True)
    success = models.BooleanField(default=False)
    error = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Журнал уведомлений"
        verbose_name_plural = "Журнал уведомлений"
        ordering = ["-created_at"]
