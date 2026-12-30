from django.contrib import admin, messages
from django.http import HttpResponse
from django.utils.html import format_html

from .models import AuditLog, Order, OrderItem, OrderNote, OrderStatusHistory
from .services import change_status


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product_name", "sku", "unit_label", "price", "quantity", "line_total")
    can_delete = False


class OrderNoteInline(admin.TabularInline):
    model = OrderNote
    extra = 1


class OrderStatusHistoryInline(admin.TabularInline):
    model = OrderStatusHistory
    extra = 0
    readonly_fields = ("status", "changed_by", "comment", "created_at")
    can_delete = False


@admin.action(description="Подтвердить выбранные заказы")
def confirm_orders(modeladmin, request, queryset):
    for order in queryset:
        try:
            change_status(order, Order.Status.CONFIRMED, user=request.user, comment="Массовое подтверждение")
        except ValueError as exc:
            messages.error(request, f"{order.number}: {exc}")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "number",
        "created_at",
        "customer_name",
        "customer_phone",
        "status",
        "fulfillment",
        "payment_method",
        "payment_status",
        "leave_at_door",
        "replacement_policy",
        "total",
        "print_link",
    )
    list_filter = ("status", "fulfillment", "payment_method", "payment_status", "created_at")
    search_fields = ("number", "customer_phone", "customer_name", "customer_email")
    readonly_fields = (
        "number",
        "subtotal",
        "discount_amount",
        "bonus_spent",
        "bonus_accrued",
        "delivery_price",
        "total",
        "created_at",
        "updated_at",
        "idempotency_key",
    )
    inlines = [OrderItemInline, OrderNoteInline, OrderStatusHistoryInline]
    actions = [confirm_orders]
    date_hierarchy = "created_at"

    def print_link(self, obj):
        return format_html('<a href="/admin/orders/order/{}/print/" target="_blank">Печать</a>', obj.pk)

    print_link.short_description = "Печать"

    def save_model(self, request, obj, form, change):
        if change:
            previous = Order.objects.get(pk=obj.pk)
            new_status = obj.status
            obj.status = previous.status
            super().save_model(request, obj, form, change)
            if new_status != previous.status:
                try:
                    change_status(previous, new_status, user=request.user, comment="Изменено в админ-панели")
                except ValueError as exc:
                    messages.error(request, str(exc))
            return
        super().save_model(request, obj, form, change)

    def get_urls(self):
        from django.urls import path

        urls = super().get_urls()
        custom = [path("<int:pk>/print/", self.admin_site.admin_view(self.print_view), name="order-print")]
        return custom + urls

    def print_view(self, request, pk):
        order = Order.objects.prefetch_related("items").get(pk=pk)
        rows = "".join(
            f"<tr><td>{item.product_name}</td><td>{item.quantity}</td><td>{item.price}</td><td>{item.line_total}</td></tr>"
            for item in order.items.all()
        )
        html = f"""
        <html><head><meta charset="utf-8"><title>Заказ {order.number}</title></head>
        <body>
        <h1>Заказ {order.number}</h1>
        <p>{order.customer_name}, {order.customer_phone}</p>
        <p>{order.address_text}</p>
        <p>Статус: {order.get_status_display()}</p>
        <p>Курьеру: {order.courier_comment or "—"}</p>
        <p>Оставить у двери: {"да" if order.leave_at_door else "нет"}</p>
        <p>Если товара нет: {order.get_replacement_policy_display()}</p>
        <table border="1" cellpadding="6">{rows}</table>
        <p>Доставка: {order.delivery_price} ₽</p>
        <p>Итого: {order.total} ₽</p>
        </body></html>
        """
        return HttpResponse(html)


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "actor", "action", "object_type", "object_id")
    list_filter = ("action", "object_type")
    search_fields = ("object_id", "action")
    readonly_fields = ("actor", "action", "object_type", "object_id", "payload", "created_at")
