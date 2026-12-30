from decimal import Decimal, ROUND_HALF_UP

from django.db import transaction

from catalog.models import Product
from delivery.models import DeliveryZone, ShopSettings
from loyalty.models import LoyaltySettings
from promotions.models import PromoCode

from .models import Cart, CartItem

TWOPLACES = Decimal("0.01")


def money(value) -> Decimal:
    return Decimal(value).quantize(TWOPLACES, rounding=ROUND_HALF_UP)


def get_or_create_cart(request) -> Cart:
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
        session_key = request.session.session_key
        if session_key:
            guest = Cart.objects.filter(session_key=session_key, user__isnull=True).first()
            if guest:
                merge_carts(guest, cart)
        return cart
    if not request.session.session_key:
        request.session.create()
    cart, _ = Cart.objects.get_or_create(session_key=request.session.session_key, user=None)
    return cart


@transaction.atomic
def merge_carts(source: Cart, target: Cart):
    for item in source.items.select_related("product"):
        existing = target.items.filter(product=item.product).first()
        if existing:
            existing.quantity = existing.quantity + item.quantity
            existing.save(update_fields=["quantity"])
        else:
            CartItem.objects.create(cart=target, product=item.product, quantity=item.quantity)
    if source.promo_code and not target.promo_code:
        target.promo_code = source.promo_code
        target.save(update_fields=["promo_code"])
    source.delete()


def validate_quantity(product: Product, quantity: Decimal) -> Decimal:
    quantity = Decimal(quantity)
    if quantity < product.min_quantity:
        raise ValueError(f"Минимальное количество: {product.min_quantity}")
    step = product.quantity_step or Decimal("1")
    remainder = (quantity - product.min_quantity) % step
    if remainder != 0:
        raise ValueError(f"Количество должно быть кратно {step}")
    if quantity > product.stock:
        raise ValueError("Недостаточно товара на складе")
    return quantity


def resolve_zone(city: str, address_text: str):
    zones = DeliveryZone.objects.filter(is_active=True)
    haystack = f"{city} {address_text}".lower()
    for zone in zones.exclude(extra_keywords=""):
        keywords = [k.strip().lower() for k in zone.extra_keywords.split(",") if k.strip()]
        if any(keyword in haystack for keyword in keywords):
            return zone
    return zones.filter(is_default=True).first() or zones.filter(city__iexact=city).first()


def calc_delivery_price(subtotal_after_discounts: Decimal, fulfillment: str, zone: DeliveryZone | None):
    settings = ShopSettings.load()
    if fulfillment != "delivery":
        return money(0), None
    if not settings.delivery_enabled:
        raise ValueError("Доставка временно недоступна")
    if zone is None:
        zone = DeliveryZone.objects.filter(is_active=True, is_default=True).first()
    price = zone.price if zone else settings.city_delivery_price
    free_from = zone.free_from if zone and zone.free_from is not None else settings.free_delivery_from
    if free_from and subtotal_after_discounts >= free_from:
        price = Decimal("0")
    return money(price), zone


def apply_promo(cart: Cart, items_payload, subtotal: Decimal):
    if not cart.promo_code:
        return money(0), None, ""
    promo = PromoCode.objects.filter(code__iexact=cart.promo_code).first()
    if not promo or not promo.is_valid_now():
        return money(0), None, "Промокод недействителен"
    if subtotal < promo.min_order_amount:
        return money(0), promo, f"Промокод действует от {promo.min_order_amount} ₽"
    eligible = subtotal
    product_ids = set(promo.products.values_list("id", flat=True))
    category_ids = set(promo.categories.values_list("id", flat=True))
    if product_ids or category_ids:
        eligible = money(0)
        for item in items_payload:
            product = item["product"]
            if product.id in product_ids or product.category_id in category_ids:
                eligible += item["line_total"]
        if eligible <= 0:
            return money(0), promo, "Промокод не применим к товарам в корзине"
    if promo.discount_type == PromoCode.DiscountType.PERCENT:
        discount = eligible * promo.discount_value / Decimal("100")
    else:
        discount = min(promo.discount_value, eligible)
    return money(discount), promo, ""


def calculate_cart(cart: Cart, fulfillment="delivery", city="", address_text="", user=None):
    warnings = []
    items_payload = []
    subtotal = money(0)
    for item in cart.items.select_related("product", "product__category"):
        product = item.product
        quantity = item.quantity
        status = "ok"
        message = ""
        if not product.is_active or not product.is_available:
            status = "unavailable"
            message = "Товар недоступен"
        elif product.stock <= 0:
            status = "out_of_stock"
            message = "Товар закончился"
        elif quantity > product.stock:
            status = "limited"
            message = f"Доступно только {product.stock}"
            quantity = product.stock
        elif quantity < product.min_quantity:
            status = "limited"
            message = f"Минимальное количество: {product.min_quantity}"
            quantity = product.min_quantity
        line_total = money(product.price * quantity) if status != "unavailable" and status != "out_of_stock" else money(0)
        if status == "ok":
            subtotal += line_total
        else:
            warnings.append({"sku": product.sku, "name": product.name, "message": message})
            if status == "limited":
                subtotal += line_total
        image = product.images.filter(is_main=True).first() or product.images.first()
        items_payload.append(
            {
                "id": item.id,
                "product_id": product.id,
                "slug": product.slug,
                "name": product.name,
                "sku": product.sku,
                "price": money(product.price),
                "old_price": money(product.old_price) if product.old_price else None,
                "quantity": quantity,
                "unit_label": product.display_unit,
                "line_total": line_total,
                "status": status,
                "message": message,
                "image": image.image.url if image else "",
                "product": product,
            }
        )

    discount, promo, promo_message = apply_promo(cart, items_payload, subtotal)
    if promo_message:
        warnings.append({"sku": "", "name": "Промокод", "message": promo_message})

    loyalty = LoyaltySettings.load()
    bonus_spent = money(0)
    max_bonus = money(0)
    if user and user.is_authenticated and loyalty.is_enabled:
        payable_before_bonus = max(subtotal - discount, money(0))
        max_bonus = money(payable_before_bonus * loyalty.max_spend_percent / Decimal("100"))
        max_bonus = min(max_bonus, money(user.bonus_balance), payable_before_bonus)
        requested = money(cart.bonus_to_spend or 0)
        bonus_spent = min(requested, max_bonus)

    after_discounts = max(subtotal - discount - bonus_spent, money(0))
    zone = None
    delivery_price = money(0)
    delivery_error = ""
    try:
        if fulfillment == "delivery":
            zone = resolve_zone(city or "Владивосток", address_text)
        delivery_price, zone = calc_delivery_price(after_discounts, fulfillment, zone)
    except ValueError as exc:
        delivery_error = str(exc)
        warnings.append({"sku": "", "name": "Доставка", "message": delivery_error})

    settings = ShopSettings.load()
    min_order = zone.min_order_amount if zone and zone.min_order_amount is not None else settings.min_order_amount
    total = after_discounts + delivery_price
    public_items = []
    for item in items_payload:
        public = {k: v for k, v in item.items() if k != "product"}
        public_items.append(public)

    return {
        "items": public_items,
        "warnings": warnings,
        "promo_code": cart.promo_code,
        "promo_applied": bool(promo and discount > 0),
        "subtotal": subtotal,
        "discount_amount": discount,
        "bonus_spent": bonus_spent,
        "bonus_available": max_bonus,
        "delivery_price": delivery_price,
        "delivery_zone": zone.name if zone else "",
        "min_order_amount": money(min_order),
        "free_delivery_from": money(
            zone.free_from if zone and zone.free_from is not None else settings.free_delivery_from
        ),
        "total": money(total),
        "items_count": len(public_items),
        "can_checkout": bool(public_items)
        and after_discounts >= min_order
        and not any(item["status"] in {"unavailable", "out_of_stock"} for item in items_payload)
        and not delivery_error,
        "_raw_items": items_payload,
        "_zone": zone,
    }
