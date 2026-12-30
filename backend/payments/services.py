import hashlib
import hmac
import uuid

from django.conf import settings

from orders.models import Order

from .models import Payment


def create_online_payment(order: Order) -> Payment:
    payment_id = uuid.uuid4().hex
    payment = Payment.objects.create(
        order=order,
        provider="mock",
        provider_payment_id=payment_id,
        amount=order.total,
        confirmation_url=f"/checkout/pay/{order.number}?payment={payment_id}",
    )
    return payment


def verify_webhook_signature(payload: bytes, signature: str) -> bool:
    expected = hmac.new(
        settings.PAYMENT_WEBHOOK_SECRET.encode(),
        payload,
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected, signature or "")


def mark_payment(payment: Payment, status: str, raw=None):
    if payment.status == Payment.Status.PAID and status == Payment.Status.PAID:
        return payment
    payment.status = status
    if raw is not None:
        payment.raw_payload = raw
    payment.save()
    order = payment.order
    mapping = {
        Payment.Status.PAID: Order.PaymentStatus.PAID,
        Payment.Status.FAILED: Order.PaymentStatus.FAILED,
        Payment.Status.REFUNDED: Order.PaymentStatus.REFUNDED,
        Payment.Status.PARTIAL_REFUND: Order.PaymentStatus.PARTIAL_REFUND,
        Payment.Status.PENDING: Order.PaymentStatus.PENDING,
    }
    order.payment_status = mapping.get(status, order.payment_status)
    order.save(update_fields=["payment_status", "updated_at"])
    return payment
