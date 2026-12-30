from django.urls import path

from .views import MockPayView, PaymentWebhookView

urlpatterns = [
    path("webhook/", PaymentWebhookView.as_view()),
    path("mock/confirm/", MockPayView.as_view()),
]
