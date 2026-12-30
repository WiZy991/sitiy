from datetime import datetime
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from accounts.utils import normalize_phone
from cart.services import calculate_cart, money
from catalog.models import Product
from delivery.models import DeliverySlot, PickupPoint, ShopSettings
from loyalty.models import BonusTransaction, LoyaltySettings
from notifications.services import notify_order_created
from promotions.models import PromoCode

from .models import AuditLog, Order, OrderItem, OrderStatusHistory


ALLOWED_TRANSITIONS = {
    Order.Status.NEW: {Order.Status.CONFIRMED, Order.Status.CANCELLED},
    Order.Status.CONFIRMED: {Order.Status.ASSEMBLING, Order.Status.CANCELLED},
    Order.Status.ASSEMBLING: {Order.Status.READY, Order.Status.CANCELLED},
    Order.Status.READY: {Order.Status.DONE, Order.Status.CANCELLED},
    Order.Status.DONE: set(),
    Order.Status.CANCELLED: set(),
}


def generate_order_number():
    today = timezone.localdate().strftime("%Y%m%d")
    prefix = f"SY-{today}-"
    last = Order.objects.filter(number__startswith=prefix).order_by("-number").first()
    seq = 1
    if last:
        seq = int(last.number.split("-")[-1]) + 1
    return f"{prefix}{seq:04d}"


def address_text(data):
    parts = [data.get("city") or "Владивосток"]
    if data.get("street"):
        parts.append(f"ул. {data['street']}")
    if data.get("house"):
        parts.append(f"д. {data['house']}")
    if data.get("building"):
        parts.append(f"корп. {data['building']}")
    if data.get("apartment"):
        parts.append(f"кв. {data['apartment']}")
    if data.get("entrance"):
        parts.append(f"подъезд {data['entrance']}")
    if data.get("floor"):
        parts.append(f"этаж {data['floor']}")
    if data.get("intercom"):
        parts.append(f"домофон {data['intercom']}")
    return ", ".join(parts)


@transaction.atomic
def checkout(request, cart, payload, idempotency_key=None):
    if idempotency_key:
        existing = Order.objects.filter(idempotency_key=idempotency_key).first()
        if existing:
            return existing, False

    fulfillment = payload["fulfillment"]
    settings = ShopSettings.load()
    if fulfillment == Order.Fulfillment.DELIVERY and not settings.delivery_enabled:
        raise ValueError("Доставка временно недоступна")
    if fulfillment == Order.Fulfillment.PICKUP and not settings.pickup_enabled:
        raise ValueError("Самовывоз временно недоступен")

    calc = calculate_cart(
        cart,
        fulfillment=fulfillment,
        city=payload.get("city", ""),
        address_text=address_text(payload) if fulfillment == Order.Fulfillment.DELIVERY else "",
        user=request.user,
    )
    if not calc["can_checkout"]:
        raise ValueError("Корзина изменилась или не выполнены условия заказа")

    phone = normalize_phone(payload["customer_phone"])
    pickup_point = None
    if fulfillment == Order.Fulfillment.PICKUP:
        pickup_point = PickupPoint.objects.filter(pk=payload.get("pickup_point_id"), is_active=True).first()
        if not pickup_point:
            raise ValueError("Выберите точку самовывоза")

    slot = None
    delivery_date = payload.get("delivery_date")
    if payload.get("delivery_slot_id"):
        slot = DeliverySlot.objects.filter(pk=payload["delivery_slot_id"], is_active=True).first()
        if not slot:
            raise ValueError("Выбранный интервал недоступен")
        if delivery_date:
            now = timezone.localtime()
            if delivery_date < now.date() or (delivery_date == now.date() and slot.start_time <= now.time()):
                raise ValueError("Выбранный интервал уже прошёл")
            used = Order.objects.filter(
                delivery_date=delivery_date, delivery_slot=slot
            ).exclude(status=Order.Status.CANCELLED).count()
            if used >= slot.capacity:
                raise ValueError("На выбранный интервал больше нет свободных слотов")

    order = Order.objects.create(
        number=generate_order_number(),
        user=request.user if request.user.is_authenticated else None,
        fulfillment=fulfillment,
        payment_method=payload["payment_method"],
        customer_name=payload["customer_name"].strip(),
        customer_phone=phone,
        customer_email=payload.get("customer_email", ""),
        city=payload.get("city", ""),
        street=payload.get("street", ""),
        house=payload.get("house", ""),
        building=payload.get("building", ""),
        apartment=payload.get("apartment", ""),
        entrance=payload.get("entrance", ""),
        floor=payload.get("floor", ""),
        intercom=payload.get("intercom", ""),
        address_text=address_text(payload) if fulfillment == Order.Fulfillment.DELIVERY else (pickup_point.address if pickup_point else ""),
        pickup_point=pickup_point,
        delivery_zone=calc["_zone"],
        delivery_date=delivery_date,
        delivery_slot=slot,
        comment=payload.get("comment", ""),
        courier_comment=payload.get("courier_comment", ""),
        leave_at_door=payload.get("leave_at_door", False),
        replacement_policy=payload.get("replacement_policy", "call"),
        change_from=payload.get("change_from", ""),
        contact_channel=payload.get("contact_channel", "phone"),
        promo_code=cart.promo_code if calc["promo_applied"] else "",
        subtotal=calc["subtotal"],
        discount_amount=calc["discount_amount"],
        bonus_spent=calc["bonus_spent"],
        delivery_price=calc["delivery_price"],
        total=calc["total"],
        privacy_accepted=True,
        offer_accepted=True,
        idempotency_key=idempotency_key,
        payment_status=Order.PaymentStatus.PENDING,
    )

    for item in calc["_raw_items"]:
        if item["status"] in {"unavailable", "out_of_stock"}:
            continue
        product = Product.objects.select_for_update().get(pk=item["product_id"])
        if product.stock < item["quantity"]:
            raise ValueError(f"Недостаточно товара: {product.name}")
        product.stock = product.stock - item["quantity"]
        product.popularity += int(item["quantity"])
        product.save(update_fields=["stock", "popularity"])
        OrderItem.objects.create(
            order=order,
            product=product,
            product_name=product.name,
            sku=product.sku,
            unit_label=product.display_unit,
            price=item["price"],
            quantity=item["quantity"],
            line_total=item["line_total"],
        )

    OrderStatusHistory.objects.create(order=order, status=Order.Status.NEW, comment="Заказ создан")

    if calc["promo_applied"] and cart.promo_code:
        promo = PromoCode.objects.select_for_update().filter(code__iexact=cart.promo_code).first()
        if promo:
            promo.used_count += 1
            promo.save(update_fields=["used_count"])

    if request.user.is_authenticated and calc["bonus_spent"] > 0:
        user = request.user
        user.bonus_balance = money(user.bonus_balance - calc["bonus_spent"])
        user.save(update_fields=["bonus_balance"])
        BonusTransaction.objects.create(
            user=user,
            order=order,
            kind=BonusTransaction.Kind.SPEND,
            amount=calc["bonus_spent"],
            comment=f"Списание по заказу {order.number}",
        )

    cart.items.all().delete()
    cart.promo_code = ""
    cart.bonus_to_spend = 0
    cart.save(update_fields=["promo_code", "bonus_to_spend"])

    AuditLog.objects.create(
        actor=request.user if request.user.is_authenticated else None,
        action="order_created",
        object_type="order",
        object_id=order.number,
        payload={"total": str(order.total)},
    )
    notify_order_created(order)
    return order, True


@transaction.atomic
def change_status(order: Order, new_status: str, user=None, comment=""):
    if new_status not in dict(Order.Status.choices):
        raise ValueError("Неизвестный статус")
    if new_status not in ALLOWED_TRANSITIONS.get(order.status, set()):
        raise ValueError("Недопустимый переход статуса")
    old_status = order.status
    order.status = new_status
    if new_status == Order.Status.CANCELLED:
        order.cancel_reason = comment
        restore_stock(order)
        reverse_bonuses(order)
    if new_status == Order.Status.DONE:
        accrue_bonuses(order)
        order.payment_status = Order.PaymentStatus.PAID
    order.save()
    OrderStatusHistory.objects.create(order=order, status=new_status, changed_by=user, comment=comment)
    AuditLog.objects.create(
        actor=user,
        action="order_status_changed",
        object_type="order",
        object_id=order.number,
        payload={"from": old_status, "to": new_status, "comment": comment},
    )
    from notifications.services import notify_order_status

    notify_order_status(order)
    return order


def restore_stock(order: Order):
    for item in order.items.select_related("product"):
        if item.product:
            product = Product.objects.select_for_update().get(pk=item.product_id)
            product.stock = product.stock + item.quantity
            product.save(update_fields=["stock"])


def reverse_bonuses(order: Order):
    if not order.user:
        return
    user = order.user
    if order.bonus_spent:
        user.bonus_balance = money(user.bonus_balance + order.bonus_spent)
        BonusTransaction.objects.create(
            user=user,
            order=order,
            kind=BonusTransaction.Kind.CANCEL,
            amount=order.bonus_spent,
            comment=f"Возврат списания по заказу {order.number}",
        )
    if order.bonus_accrued:
        user.bonus_balance = money(max(user.bonus_balance - order.bonus_accrued, Decimal("0")))
        BonusTransaction.objects.create(
            user=user,
            order=order,
            kind=BonusTransaction.Kind.CANCEL,
            amount=-order.bonus_accrued,
            comment=f"Отмена начисления по заказу {order.number}",
        )
        order.bonus_accrued = 0
    user.save(update_fields=["bonus_balance"])


def accrue_bonuses(order: Order):
    loyalty = LoyaltySettings.load()
    if not loyalty.is_enabled or not order.user or order.bonus_accrued:
        return
    eligible = money(0)
    for item in order.items.select_related("product"):
        if item.product and item.product.bonus_excluded:
            continue
        eligible += item.line_total
    eligible = max(eligible - order.discount_amount - order.bonus_spent, Decimal("0"))
    amount = money(eligible * loyalty.cashback_percent / Decimal("100"))
    if amount <= 0:
        return
    user = order.user
    user.bonus_balance = money(user.bonus_balance + amount)
    user.save(update_fields=["bonus_balance"])
    order.bonus_accrued = amount
    BonusTransaction.objects.create(
        user=user,
        order=order,
        kind=BonusTransaction.Kind.ACCRUAL,
        amount=amount,
        comment=f"Кешбэк по заказу {order.number}",
    )
