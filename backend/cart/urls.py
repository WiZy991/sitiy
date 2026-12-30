from django.urls import path

from .views import CartBonusView, CartItemView, CartPromoView, CartView

urlpatterns = [
    path("", CartView.as_view()),
    path("items/", CartItemView.as_view()),
    path("promo/", CartPromoView.as_view()),
    path("bonuses/", CartBonusView.as_view()),
]
