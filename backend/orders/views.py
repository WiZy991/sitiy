from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from rest_framework.views import APIView

from cart.services import calculate_cart, get_or_create_cart

from .models import Order
from .serializers import CheckoutSerializer, OrderSerializer
from .services import checkout


class CheckoutThrottle(AnonRateThrottle):
    scope = "checkout"


class CheckoutPreviewView(APIView):
    def post(self, request):
        cart = get_or_create_cart(request)
        data = calculate_cart(
            cart,
            fulfillment=request.data.get("fulfillment") or "delivery",
            city=request.data.get("city") or "",
            address_text=request.data.get("address") or "",
            user=request.user,
        )
        data.pop("_raw_items", None)
        data.pop("_zone", None)
        return Response(data)


class CheckoutView(APIView):
    throttle_classes = [CheckoutThrottle]

    def post(self, request):
        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        cart = get_or_create_cart(request)
        try:
            order, created = checkout(
                request,
                cart,
                serializer.validated_data,
                idempotency_key=request.headers.get("Idempotency-Key"),
            )
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=400)
        request.session["last_order"] = order.number
        payload = OrderSerializer(order).data
        payload["created"] = created
        return Response(payload, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class OrderDetailView(APIView):
    def get(self, request, number):
        order = Order.objects.filter(number=number).prefetch_related("items", "status_history", "payments").first()
        if not order:
            return Response({"detail": "Заказ не найден"}, status=404)
        if request.user.is_authenticated and (request.user.is_staff or order.user_id == request.user.id):
            return Response(OrderSerializer(order).data)
        phone = request.query_params.get("phone")
        if phone and order.customer_phone.endswith(phone[-10:]):
            return Response(OrderSerializer(order).data)
        if request.session.get("last_order") == order.number:
            return Response(OrderSerializer(order).data)
        return Response({"detail": "Недостаточно прав для просмотра заказа"}, status=403)


class AccountOrderListView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return (
            Order.objects.filter(user=self.request.user)
            .prefetch_related("items", "status_history", "payments")
            .order_by("-created_at")
        )


class RepeatOrderView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, number):
        order = Order.objects.filter(number=number, user=request.user).prefetch_related("items").first()
        if not order:
            return Response({"detail": "Заказ не найден"}, status=404)
        cart = get_or_create_cart(request)
        from cart.models import CartItem
        from cart.services import validate_quantity

        warnings = []
        for item in order.items.all():
            if not item.product or not item.product.in_stock:
                warnings.append(f"{item.product_name}: недоступен")
                continue
            try:
                quantity = validate_quantity(item.product, item.quantity)
            except ValueError as exc:
                warnings.append(f"{item.product_name}: {exc}")
                continue
            CartItem.objects.update_or_create(
                cart=cart, product=item.product, defaults={"quantity": quantity}
            )
        from cart.views import serialize_cart

        data = serialize_cart(request)
        data["repeat_warnings"] = warnings
        return Response(data)
