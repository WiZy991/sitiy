from django.contrib import admin

from .models import Category, Manufacturer, Product, ProductAttribute, ProductImage


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


class ProductAttributeInline(admin.TabularInline):
    model = ProductAttribute
    extra = 1


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "parent", "slug", "is_active", "show_in_header", "sort_order")
    list_filter = ("is_active", "show_in_header", "parent")
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    list_editable = ("is_active", "show_in_header", "sort_order")
    fieldsets = (
        ("Раздел", {"fields": ("name", "slug", "parent", "description", "image")}),
        ("Показ", {"fields": ("is_active", "show_in_header", "sort_order")}),
        ("SEO", {"fields": ("seo_title", "seo_description", "seo_h1")}),
    )


@admin.register(Manufacturer)
class ManufacturerAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "show_on_home", "sort_order")
    list_editable = ("show_on_home", "sort_order")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)
    fieldsets = (("Производитель", {"fields": ("name", "slug", "logo", "show_on_home", "sort_order")}),)


@admin.action(description="Сделать доступными")
def make_available(modeladmin, request, queryset):
    queryset.update(is_available=True)


@admin.action(description="Снять с продажи")
def make_unavailable(modeladmin, request, queryset):
    queryset.update(is_available=False)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "sku",
        "category",
        "price",
        "old_price",
        "stock",
        "is_available",
        "is_active",
        "is_popular",
        "is_new",
    )
    list_filter = ("category", "is_available", "is_active", "is_popular", "is_new", "is_promo", "manufacturer")
    search_fields = ("name", "sku", "slug")
    prepopulated_fields = {"slug": ("name",)}
    list_editable = ("price", "stock", "is_available", "is_active")
    inlines = [ProductImageInline, ProductAttributeInline]
    actions = [make_available, make_unavailable]
    autocomplete_fields = ("category", "manufacturer")
    filter_horizontal = ("related_products",)
    fieldsets = (
        ("Товар", {"fields": ("name", "slug", "sku", "category", "manufacturer")}),
        ("Описание", {"fields": ("short_description", "description", "composition", "storage_conditions", "shelf_life")}),
        ("Цена и остаток", {"fields": ("price", "old_price", "stock", "unit", "unit_label", "weight_grams", "min_quantity", "quantity_step")}),
        ("Показ", {"fields": ("is_available", "is_active", "is_new", "is_popular", "is_recommended", "is_promo", "bonus_excluded", "popularity", "related_products")}),
        ("SEO", {"fields": ("seo_title", "seo_description", "seo_h1")}),
    )
