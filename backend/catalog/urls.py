from django.urls import path

from .views import (
    CategoryDetailView,
    CategoryListView,
    ManufacturerListView,
    ProductDetailView,
    ProductListView,
    SearchSuggestView,
)

urlpatterns = [
    path("categories/", CategoryListView.as_view()),
    path("categories/<slug:slug>/", CategoryDetailView.as_view()),
    path("manufacturers/", ManufacturerListView.as_view()),
    path("products/", ProductListView.as_view()),
    path("products/<slug:slug>/", ProductDetailView.as_view()),
    path("search/suggest/", SearchSuggestView.as_view()),
]
