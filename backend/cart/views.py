from decimal import Decimal, InvalidOperation

from rest_framework.response import Response
from rest_framework.views import APIView

from catalog.models import Product
from promotions.models import PromoCode

from .models import CartItem
from .services import calculate_cart, get_or_create_cart, validate_quantity


def serialize_cart(request, fulfillment=None, city="", address_text=""):
    cart = get_or_create_cart(request)
    data = calculate_cart(
        cart,
        fulfillment=fulfillment or request.query_params.get("fulfillment") or "delivery",
        city=city or request.query_params.get("city") or "",
        address_text=address_text or request.query_params.get("address") or "",
        user=request.user,
    )
    data.pop("_raw_items", None)
    data.pop("_zone", None)
    return data


class CartView(APIView):
    def get(self, request):
        return Response(serialize_cart(request))


class CartItemView(APIView):
    def post(self, request):
        cart = get_or_create_cart(request)
        product = Product.objects.filter(pk=request.data.get("product_id"), is_active=True).first()
        if not product:
            return Response({"detail": "Товар не найден"}, status=404)
        try:
            quantity = Decimal(str(request.data.get("quantity") or product.min_quantity))
            item = cart.items.filter(product=product).first()
            if item:
                quantity = item.quantity + quantity
            quantity = validate_quantity(product, quantity)
        except (InvalidOperation, ValueError) as exc:
            return Response({"detail": str(exc)}, status=400)
        CartItem.objects.update_or_create(cart=cart, product=product, defaults={"quantity": quantity})
        return Response(serialize_cart(request))

    def patch(self, request):
        cart = get_or_create_cart(request)
        item = cart.items.filter(pk=request.data.get("item_id")).select_related("product").first()
        if not item:
            return Response({"detail": "Позиция не найдена"}, status=404)
        try:
            quantity = Decimal(str(request.data.get("quantity")))
        except (InvalidOperation, TypeError, ValueError):
            return Response({"detail": "Некорректное количество"}, status=400)
        if quantity <= 0:
            item.delete()
            return Response(serialize_cart(request))
        try:
            quantity = validate_quantity(item.product, quantity)
        except (InvalidOperation, ValueError) as exc:
            return Response({"detail": str(exc)}, status=400)
        item.quantity = quantity
        item.save(update_fields=["quantity"])
        return Response(serialize_cart(request))

    def delete(self, request):
        cart = get_or_create_cart(request)
        cart.items.filter(pk=request.data.get("item_id") or request.query_params.get("item_id")).delete()
        return Response(serialize_cart(request))


class CartPromoView(APIView):
    def post(self, request):
        cart = get_or_create_cart(request)
        code = (request.data.get("code") or "").strip()
        if not code:
            cart.promo_code = ""
            cart.save(update_fields=["promo_code"])
            return Response(serialize_cart(request))
        promo = PromoCode.objects.filter(code__iexact=code).first()
        if not promo or not promo.is_valid_now():
            return Response({"detail": "Промокод недействителен"}, status=400)
        cart.promo_code = promo.code
        cart.save(update_fields=["promo_code"])
        return Response(serialize_cart(request))


class CartBonusView(APIView):
    def post(self, request):
        if not request.user.is_authenticated:
            return Response({"detail": "Списание бонусов доступно после входа"}, status=401)
        cart = get_or_create_cart(request)
        try:
            cart.bonus_to_spend = Decimal(str(request.data.get("amount") or 0))
        except InvalidOperation:
            return Response({"detail": "Некорректная сумма бонусов"}, status=400)
        cart.save(update_fields=["bonus_to_spend"])
        return Response(serialize_cart(request))
