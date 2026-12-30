from django.conf import settings
from django.core.mail import send_mail

from orders.models import Order

from .models import NotificationLog, NotificationTemplate


def render_template(template: NotificationTemplate, order: Order) -> tuple[str, str]:
    context = {
        "number": order.number,
        "name": order.customer_name,
        "phone": order.customer_phone,
        "total": order.total,
        "status": order.get_status_display(),
        "address": order.address_text,
    }
    subject = template.subject.format(**context)
    body = template.body.format(**context)
    return subject, body


def send_email(recipient, subject, body, event):
    log = NotificationLog(event=event, recipient=recipient, subject=subject, body=body)
    try:
        send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [recipient], fail_silently=False)
        log.success = True
    except Exception as exc:  # noqa: BLE001
        log.success = False
        log.error = str(exc)
    log.save()
    return log.success


def notify_order_created(order: Order):
    customer_tpl = NotificationTemplate.objects.filter(
        event=NotificationTemplate.Event.ORDER_CREATED_CUSTOMER, is_active=True
    ).first()
    staff_tpl = NotificationTemplate.objects.filter(
        event=NotificationTemplate.Event.ORDER_CREATED_STAFF, is_active=True
    ).first()
    if customer_tpl and order.customer_email:
        subject, body = render_template(customer_tpl, order)
        send_email(order.customer_email, subject, body, customer_tpl.event)
    elif customer_tpl:
        NotificationLog.objects.create(
            event=customer_tpl.event,
            recipient=order.customer_phone,
            subject=customer_tpl.subject,
            body="Email не указан, уведомление зафиксировано для SMS/мессенджера",
            success=True,
        )
    if staff_tpl:
        subject, body = render_template(staff_tpl, order)
        send_email(settings.STAFF_NOTIFY_EMAIL, subject, body, staff_tpl.event)


def notify_order_status(order: Order):
    event = (
        NotificationTemplate.Event.ORDER_CANCELLED
        if order.status == Order.Status.CANCELLED
        else NotificationTemplate.Event.ORDER_STATUS
    )
    template = NotificationTemplate.objects.filter(event=event, is_active=True).first()
    if not template:
        return
    if order.customer_email:
        subject, body = render_template(template, order)
        send_email(order.customer_email, subject, body, template.event)
    else:
        NotificationLog.objects.create(
            event=template.event,
            recipient=order.customer_phone,
            subject=template.subject,
            body=f"Статус заказа {order.number}: {order.get_status_display()}",
            success=True,
        )
