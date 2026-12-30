from rest_framework import serializers

from .models import Order, OrderItem, OrderStatusHistory


class CheckoutSerializer(serializers.Serializer):
    customer_name = serializers.CharField(max_length=120)
    customer_phone = serializers.CharField(max_length=20)
    customer_email = serializers.EmailField(required=False, allow_blank=True)
    fulfillment = serializers.ChoiceField(choices=Order.Fulfillment.choices)
    payment_method = serializers.ChoiceField(
        choices=[
            (Order.PaymentMethod.CASH, Order.PaymentMethod.CASH.label),
            (Order.PaymentMethod.CARD, Order.PaymentMethod.CARD.label),
            (Order.PaymentMethod.QR, Order.PaymentMethod.QR.label),
        ]
    )
    city = serializers.CharField(required=False, allow_blank=True, default="Владивосток")
    street = serializers.CharField(required=False, allow_blank=True)
    house = serializers.CharField(required=False, allow_blank=True)
    building = serializers.CharField(required=False, allow_blank=True)
    apartment = serializers.CharField(required=False, allow_blank=True)
    entrance = serializers.CharField(required=False, allow_blank=True)
    floor = serializers.CharField(required=False, allow_blank=True)
    intercom = serializers.CharField(required=False, allow_blank=True)
    pickup_point_id = serializers.IntegerField(required=False)
    delivery_date = serializers.DateField(required=False)
    delivery_slot_id = serializers.IntegerField(required=False)
    comment = serializers.CharField(required=False, allow_blank=True)
    courier_comment = serializers.CharField(required=False, allow_blank=True)
    leave_at_door = serializers.BooleanField(required=False, default=False)
    replacement_policy = serializers.ChoiceField(choices=["call", "skip"], required=False, default="call")
    change_from = serializers.CharField(required=False, allow_blank=True)
    contact_channel = serializers.CharField(required=False, allow_blank=True, default="phone")
    privacy_accepted = serializers.BooleanField()
    offer_accepted = serializers.BooleanField()

    def validate(self, attrs):
        if not attrs.get("privacy_accepted") or not attrs.get("offer_accepted"):
            raise serializers.ValidationError("Нужно принять политику конфиденциальности и условия заказа")
        if attrs["fulfillment"] == Order.Fulfillment.DELIVERY:
            if not attrs.get("street") or not attrs.get("house"):
                raise serializers.ValidationError("Укажите улицу и дом для доставки")
        return attrs


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ["product_name", "sku", "unit_label", "price", "quantity", "line_total"]


class OrderStatusHistorySerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source="get_status_display")

    class Meta:
        model = OrderStatusHistory
        fields = ["status", "status_display", "comment", "created_at"]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)
    status_display = serializers.CharField(source="get_status_display")
    fulfillment_display = serializers.CharField(source="get_fulfillment_display")
    payment_method_display = serializers.CharField(source="get_payment_method_display")
    payment_status_display = serializers.CharField(source="get_payment_status_display")
    history = OrderStatusHistorySerializer(source="status_history", many=True)
    pickup_point_name = serializers.CharField(source="pickup_point.name", default="")
    slot_label = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            "number",
            "status",
            "status_display",
            "fulfillment",
            "fulfillment_display",
            "payment_method",
            "payment_method_display",
            "payment_status",
            "payment_status_display",
            "customer_name",
            "customer_phone",
            "customer_email",
            "address_text",
            "pickup_point_name",
            "delivery_date",
            "slot_label",
            "comment",
            "courier_comment",
            "leave_at_door",
            "replacement_policy",
            "promo_code",
            "subtotal",
            "discount_amount",
            "bonus_spent",
            "bonus_accrued",
            "delivery_price",
            "total",
            "created_at",
            "items",
            "history",
        ]

    def get_slot_label(self, obj):
        return str(obj.delivery_slot) if obj.delivery_slot else ""
