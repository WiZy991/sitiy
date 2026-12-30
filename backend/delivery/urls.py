from django.urls import path

from .views import DeliveryOptionsView

urlpatterns = [
    path("options/", DeliveryOptionsView.as_view()),
]
