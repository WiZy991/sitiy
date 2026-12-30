from django.contrib import admin

from config.admin_mixins import SingletonAdminMixin

from .models import DeliverySlot, DeliveryZone, PickupPoint, ShopSettings


@admin.register(ShopSettings)
class ShopSettingsAdmin(SingletonAdminMixin, admin.ModelAdmin):
    fieldsets = (
        ("Заказ", {"fields": ("min_order_amount", "delivery_enabled", "pickup_enabled")}),
        ("Доставка", {"fields": ("city_delivery_price", "free_delivery_from")}),
        ("Контакты и часы", {"fields": ("phone", "email", "work_hours", "opens_at", "closes_at")}),
    )


@admin.register(DeliveryZone)
class DeliveryZoneAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "free_from", "is_default", "is_active")
    list_editable = ("price", "is_active")
    fieldsets = (
        ("Зона", {"fields": ("name", "city", "extra_keywords")}),
        ("Тариф", {"fields": ("price", "free_from", "min_order_amount")}),
        ("Показ", {"fields": ("is_default", "is_active", "sort_order")}),
    )


@admin.register(PickupPoint)
class PickupPointAdmin(admin.ModelAdmin):
    list_display = ("name", "address", "work_hours", "is_active")
    list_editable = ("is_active",)
    fieldsets = (("Точка", {"fields": ("name", "address", "work_hours", "is_active")}),)


@admin.register(DeliverySlot)
class DeliverySlotAdmin(admin.ModelAdmin):
    list_display = ("start_time", "end_time", "capacity", "is_active")
    list_editable = ("capacity", "is_active")
    fieldsets = (("Интервал", {"fields": ("start_time", "end_time", "capacity", "is_active")}),)
