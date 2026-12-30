from django.urls import include, path

urlpatterns = [
    path("auth/", include("accounts.urls")),
    path("catalog/", include("catalog.urls")),
    path("cart/", include("cart.urls")),
    path("orders/", include("orders.urls")),
    path("delivery/", include("delivery.urls")),
    path("payments/", include("payments.urls")),
    path("promotions/", include("promotions.urls")),
    path("loyalty/", include("loyalty.urls")),
    path("content/", include("content.urls")),
]
