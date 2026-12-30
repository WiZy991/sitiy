from django.urls import path

from .views import (
    AddressDetailView,
    AddressListCreateView,
    FavoriteListView,
    LoginView,
    LogoutView,
    MeView,
    RegisterView,
    csrf_view,
)

urlpatterns = [
    path("csrf/", csrf_view),
    path("register/", RegisterView.as_view()),
    path("login/", LoginView.as_view()),
    path("logout/", LogoutView.as_view()),
    path("me/", MeView.as_view()),
    path("addresses/", AddressListCreateView.as_view()),
    path("addresses/<int:pk>/", AddressDetailView.as_view()),
    path("favorites/", FavoriteListView.as_view()),
]
