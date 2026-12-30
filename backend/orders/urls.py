from django.urls import path

from .views import AccountOrderListView, CheckoutPreviewView, CheckoutView, OrderDetailView, RepeatOrderView

urlpatterns = [
    path("preview/", CheckoutPreviewView.as_view()),
    path("checkout/", CheckoutView.as_view()),
    path("my/", AccountOrderListView.as_view()),
    path("<str:number>/", OrderDetailView.as_view()),
    path("<str:number>/repeat/", RepeatOrderView.as_view()),
]
