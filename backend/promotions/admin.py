from django.contrib import admin
from django.utils.html import format_html

from .models import Banner, PromoCode


@admin.register(PromoCode)
class PromoCodeAdmin(admin.ModelAdmin):
    list_display = ("code", "discount_type", "discount_value", "min_order_amount", "used_count", "max_uses", "is_active")
    list_filter = ("is_active", "discount_type")
    search_fields = ("code",)
    filter_horizontal = ("categories", "products")


@admin.register(Banner)
class BannerAdmin(admin.ModelAdmin):
    list_display = ("preview", "title", "sort_order", "is_active", "starts_at", "ends_at")
    list_display_links = ("preview", "title")
    list_editable = ("sort_order", "is_active")
    list_filter = ("is_active", "theme")
    search_fields = ("title", "subtitle", "kicker")
    readonly_fields = ("preview_large",)
    fieldsets = (
        ("Слайд", {"fields": ("title", "kicker", "subtitle", "image", "preview_large")}),
        ("Кнопка и ссылка", {"fields": ("link", "button_text")}),
        ("Оформление", {"fields": ("theme", "bg_color")}),
        ("Показ", {"fields": ("is_active", "sort_order", "starts_at", "ends_at")}),
    )

    @admin.display(description="Превью")
    def preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height:42px;border-radius:8px;" />', obj.image.url)
        return "—"

    @admin.display(description="Текущее изображение")
    def preview_large(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="max-width:480px;border-radius:12px;" />', obj.image.url)
        return "Изображение ещё не загружено"
