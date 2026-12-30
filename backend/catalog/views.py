from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from .filters import ProductFilter
from .models import Category, Manufacturer, Product
from .serializers import CategorySerializer, ManufacturerSerializer, ProductDetailSerializer, ProductListSerializer


class CategoryListView(generics.ListAPIView):
    serializer_class = CategorySerializer
    pagination_class = None

    def get_queryset(self):
        return Category.objects.filter(is_active=True, parent__isnull=True).prefetch_related("children")


class CategoryDetailView(generics.RetrieveAPIView):
    serializer_class = CategorySerializer
    lookup_field = "slug"
    queryset = Category.objects.filter(is_active=True)


class ProductListView(generics.ListAPIView):
    serializer_class = ProductListSerializer
    filterset_class = ProductFilter
    search_fields = ["name", "sku", "short_description"]
    ordering_fields = ["price", "created_at", "name", "popularity"]
    ordering = ["-popularity", "name"]

    def get_queryset(self):
        return (
            Product.objects.filter(is_active=True)
            .select_related("category", "manufacturer")
            .prefetch_related("images")
        )


class ProductDetailView(generics.RetrieveAPIView):
    serializer_class = ProductDetailSerializer
    lookup_field = "slug"

    def get_queryset(self):
        return (
            Product.objects.filter(is_active=True)
            .select_related("category", "manufacturer")
            .prefetch_related("images", "attributes", "related_products__images")
        )


class ManufacturerListView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        manufacturers = Manufacturer.objects.filter(show_on_home=True).exclude(logo="")
        return Response(ManufacturerSerializer(manufacturers, many=True).data)


class SearchSuggestView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        query = (request.query_params.get("q") or "").strip()
        popular = ["пельмени", "пирог", "суп", "сырники", "обед", "вареники"]
        if len(query) < 2:
            return Response({"products": [], "categories": [], "queries": popular})
        needle = query.casefold()
        products = [
            product
            for product in Product.objects.filter(is_active=True).prefetch_related("images")
            if needle in product.name.casefold()
            or needle in product.sku.casefold()
            or needle in (product.short_description or "").casefold()
        ][:8]
        categories = [item for item in Category.objects.filter(is_active=True) if needle in item.name.casefold()][:5]
        return Response(
            {
                "products": ProductListSerializer(products, many=True, context={"request": request}).data,
                "categories": [{"name": item.name, "slug": item.slug} for item in categories],
                "queries": [item for item in popular if query.lower() in item],
            }
        )
