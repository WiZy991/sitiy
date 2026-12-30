from datetime import datetime, timedelta

from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from orders.models import Order

from .models import DeliverySlot, DeliveryZone, PickupPoint, ShopSettings


class DeliveryOptionsView(APIView):
    def get(self, request):
        settings = ShopSettings.load()
        date_str = request.query_params.get("date")
        try:
            day = datetime.strptime(date_str, "%Y-%m-%d").date() if date_str else timezone.localdate()
        except ValueError:
            day = timezone.localdate()
        now = timezone.localtime()
        slots = []
        for slot in DeliverySlot.objects.filter(is_active=True):
            used = Order.objects.filter(delivery_date=day, delivery_slot=slot).exclude(
                status=Order.Status.CANCELLED
            ).count()
            past = day < now.date() or (day == now.date() and slot.start_time <= now.time())
            full = used >= slot.capacity
            slots.append(
                {
                    "id": slot.id,
                    "label": str(slot),
                    "available": (not past) and (not full),
                    "remaining": 0 if past else max(slot.capacity - used, 0),
                    "reason": "past" if past else ("full" if full else ""),
                }
            )
        dates = [(timezone.localdate() + timedelta(days=i)).isoformat() for i in range(0, 7)]
        return Response(
            {
                "settings": {
                    "min_order_amount": settings.min_order_amount,
                    "city_delivery_price": settings.city_delivery_price,
                    "free_delivery_from": settings.free_delivery_from,
                    "pickup_enabled": settings.pickup_enabled,
                    "delivery_enabled": settings.delivery_enabled,
                    "work_hours": settings.work_hours,
                    "opens_at": settings.opens_at.strftime("%H:%M"),
                    "closes_at": settings.closes_at.strftime("%H:%M"),
                    "phone": settings.phone,
                    "email": settings.email,
                },
                "zones": list(
                    DeliveryZone.objects.filter(is_active=True).values(
                        "id", "name", "price", "free_from", "min_order_amount", "is_default"
                    )
                ),
                "pickup_points": list(
                    PickupPoint.objects.filter(is_active=True).values("id", "name", "address", "work_hours")
                ),
                "dates": dates,
                "slots": slots,
            }
        )
