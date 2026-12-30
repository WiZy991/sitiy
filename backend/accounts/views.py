from django.contrib.auth import login, logout
from django.middleware.csrf import get_token
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from rest_framework.views import APIView

from cart.services import get_or_create_cart
from catalog.models import Product

from .models import Address, Favorite
from .serializers import AddressSerializer, FavoriteSerializer, LoginSerializer, RegisterSerializer, UserSerializer


class AuthThrottle(AnonRateThrottle):
    scope = "auth"


@api_view(["GET"])
@permission_classes([permissions.AllowAny])
@ensure_csrf_cookie
def csrf_view(request):
    return Response({"csrfToken": get_token(request)})


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [AuthThrottle]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        login(request, user)
        get_or_create_cart(request)
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [AuthThrottle]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        login(request, serializer.validated_data["user"])
        get_or_create_cart(request)
        guest_favorites = request.data.get("favorites") or []
        for product_id in guest_favorites:
            product = Product.objects.filter(pk=product_id, is_active=True).first()
            if product:
                Favorite.objects.get_or_create(user=request.user, product=product)
        return Response(UserSerializer(request.user).data)


class LogoutView(APIView):
    def post(self, request):
        logout(request)
        return Response({"detail": "Вы вышли из аккаунта"})


class MeView(APIView):
    def get(self, request):
        if not request.user.is_authenticated:
            return Response({"authenticated": False})
        return Response({"authenticated": True, "user": UserSerializer(request.user).data})

    def patch(self, request):
        if not request.user.is_authenticated:
            return Response({"detail": "Требуется вход"}, status=401)
        user = request.user
        for field in ["first_name", "last_name", "email"]:
            if field in request.data:
                setattr(user, field, request.data[field])
        user.save()
        return Response(UserSerializer(user).data)


class AddressListCreateView(generics.ListCreateAPIView):
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = None

    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class AddressDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)


class FavoriteListView(APIView):
    def get(self, request):
        if not request.user.is_authenticated:
            return Response([])
        qs = Favorite.objects.filter(user=request.user).select_related("product").prefetch_related("product__images")
        return Response(FavoriteSerializer(qs, many=True, context={"request": request}).data)

    def post(self, request):
        if not request.user.is_authenticated:
            return Response({"detail": "Требуется вход"}, status=401)
        product = Product.objects.filter(pk=request.data.get("product_id"), is_active=True).first()
        if not product:
            return Response({"detail": "Товар не найден"}, status=404)
        Favorite.objects.get_or_create(user=request.user, product=product)
        return Response({"detail": "Добавлено в избранное"})

    def delete(self, request):
        if not request.user.is_authenticated:
            return Response({"detail": "Требуется вход"}, status=401)
        Favorite.objects.filter(user=request.user, product_id=request.data.get("product_id")).delete()
        return Response({"detail": "Удалено из избранного"})
