import django_filters
from django.db.models import Q

from .models import Product


class ProductFilter(django_filters.FilterSet):
    category = django_filters.CharFilter(method="filter_category")
    min_price = django_filters.NumberFilter(field_name="price", lookup_expr="gte")
    max_price = django_filters.NumberFilter(field_name="price", lookup_expr="lte")
    manufacturer = django_filters.CharFilter(field_name="manufacturer__slug")
    in_stock = django_filters.BooleanFilter(method="filter_in_stock")
    is_new = django_filters.BooleanFilter()
    is_popular = django_filters.BooleanFilter()
    is_promo = django_filters.BooleanFilter()
    is_recommended = django_filters.BooleanFilter()

    class Meta:
        model = Product
        fields = ["category", "manufacturer", "is_new", "is_popular", "is_promo", "is_recommended"]

    def filter_category(self, queryset, name, value):
        return queryset.filter(Q(category__slug=value) | Q(category__parent__slug=value)).distinct()

    def filter_in_stock(self, queryset, name, value):
        if value:
            return queryset.filter(is_available=True, stock__gt=0)
        return queryset
