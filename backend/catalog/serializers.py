from rest_framework import serializers

from .models import Category, Manufacturer, Product, ProductAttribute, ProductImage


class CategorySerializer(serializers.ModelSerializer):
    children = serializers.SerializerMethodField()
    image = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = [
            "id",
            "name",
            "slug",
            "description",
            "image",
            "seo_title",
            "seo_description",
            "seo_h1",
            "show_in_header",
            "children",
        ]

    def get_children(self, obj):
        qs = obj.children.filter(is_active=True)
        return CategorySerializer(qs, many=True, context=self.context).data

    def get_image(self, obj):
        return obj.image.url if obj.image else ""


class ManufacturerSerializer(serializers.ModelSerializer):
    logo = serializers.SerializerMethodField()

    class Meta:
        model = Manufacturer
        fields = ["id", "name", "slug", "logo"]

    def get_logo(self, obj):
        return obj.logo.url if obj.logo else ""


class ProductImageSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField()

    class Meta:
        model = ProductImage
        fields = ["id", "url", "alt", "is_main"]

    def get_url(self, obj):
        return obj.image.url if obj.image else ""


class ProductAttributeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductAttribute
        fields = ["name", "value"]


class ProductListSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()
    category_slug = serializers.CharField(source="category.slug")
    category_name = serializers.CharField(source="category.name")
    unit_label = serializers.CharField(source="display_unit")
    in_stock = serializers.BooleanField()
    manufacturer = ManufacturerSerializer()

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "slug",
            "sku",
            "short_description",
            "price",
            "old_price",
            "unit_label",
            "weight_grams",
            "stock",
            "min_quantity",
            "quantity_step",
            "in_stock",
            "is_new",
            "is_popular",
            "is_promo",
            "is_recommended",
            "image",
            "category_slug",
            "category_name",
            "manufacturer",
        ]

    def get_image(self, obj):
        image = next((img for img in obj.images.all() if img.is_main), None) or obj.images.first()
        return image.image.url if image else ""


class ProductDetailSerializer(ProductListSerializer):
    images = ProductImageSerializer(many=True)
    attributes = ProductAttributeSerializer(many=True)
    related = serializers.SerializerMethodField()
    category = CategorySerializer()

    class Meta(ProductListSerializer.Meta):
        fields = ProductListSerializer.Meta.fields + [
            "description",
            "composition",
            "storage_conditions",
            "shelf_life",
            "seo_title",
            "seo_description",
            "seo_h1",
            "images",
            "attributes",
            "related",
            "category",
        ]

    def get_related(self, obj):
        related = obj.related_products.filter(is_active=True)[:8]
        if not related:
            related = Product.objects.filter(category=obj.category, is_active=True).exclude(pk=obj.pk)[:8]
        return ProductListSerializer(related, many=True, context=self.context).data
