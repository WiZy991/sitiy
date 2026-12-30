from django.contrib.auth import authenticate
from rest_framework import serializers

from catalog.serializers import ProductListSerializer

from .models import Address, Favorite, User
from .utils import normalize_phone


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "first_name", "last_name", "email", "phone", "bonus_balance", "role"]


class RegisterSerializer(serializers.Serializer):
    first_name = serializers.CharField(max_length=80)
    last_name = serializers.CharField(max_length=80, required=False, allow_blank=True)
    phone = serializers.CharField(max_length=20)
    email = serializers.EmailField(required=False, allow_blank=True)
    password = serializers.CharField(min_length=8, write_only=True)

    def validate_phone(self, value):
        phone = normalize_phone(value)
        if User.objects.filter(phone=phone).exists():
            raise serializers.ValidationError("Пользователь с таким телефоном уже зарегистрирован")
        return phone

    def create(self, validated_data):
        phone = validated_data["phone"]
        user = User.objects.create_user(
            username=phone,
            phone=phone,
            email=validated_data.get("email", ""),
            first_name=validated_data["first_name"],
            last_name=validated_data.get("last_name", ""),
            password=validated_data["password"],
        )
        return user


class LoginSerializer(serializers.Serializer):
    login = serializers.CharField()
    password = serializers.CharField()

    def validate(self, attrs):
        login = attrs["login"].strip()
        password = attrs["password"]
        user = None
        if "@" in login:
            candidate = User.objects.filter(email__iexact=login).first()
            if candidate:
                user = authenticate(username=candidate.username, password=password)
        else:
            try:
                phone = normalize_phone(login)
            except ValueError:
                phone = login
            candidate = User.objects.filter(phone=phone).first() or User.objects.filter(username=login).first()
            if candidate:
                user = authenticate(username=candidate.username, password=password)
        if not user:
            raise serializers.ValidationError("Неверный логин или пароль")
        attrs["user"] = user
        return attrs


class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = [
            "id",
            "title",
            "city",
            "street",
            "house",
            "building",
            "apartment",
            "entrance",
            "floor",
            "intercom",
            "comment",
            "is_default",
        ]


class FavoriteSerializer(serializers.ModelSerializer):
    product = ProductListSerializer()

    class Meta:
        model = Favorite
        fields = ["id", "product", "created_at"]
