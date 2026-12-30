from django.urls import path

from .views import LoyaltyInfoView

urlpatterns = [
    path("", LoyaltyInfoView.as_view()),
]
