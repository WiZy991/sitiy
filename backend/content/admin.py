from django.contrib import admin

from config.admin_mixins import SingletonAdminMixin

from .models import FaqItem, HomeAdvantage, MenuItem, Page, SiteSettings


@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = ("title", "slug", "is_published", "show_in_footer", "sort_order")
    list_editable = ("is_published", "show_in_footer", "sort_order")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "slug", "body")
    fieldsets = (
        ("Страница", {"fields": ("title", "slug", "body")}),
        ("Публикация", {"fields": ("is_published", "show_in_footer", "sort_order")}),
        ("SEO", {"fields": ("seo_title", "seo_description")}),
    )


@admin.register(SiteSettings)
class SiteSettingsAdmin(SingletonAdminMixin, admin.ModelAdmin):
    fieldsets = (
        ("Бренд", {"fields": ("site_name", "brand_subtitle", "tagline", "about_short", "footer_text")}),
        (
            "Главная",
            {
                "fields": (
                    "catalog_title",
                    "hits_title",
                    "new_title",
                    "promo_title",
                    "faq_title",
                    "manufacturers_title",
                    "carousel_autoplay",
                    "carousel_interval",
                )
            },
        ),
        ("Интерфейс", {"fields": ("search_placeholder", "cookie_text")}),
        ("SEO", {"fields": ("default_seo_title", "default_seo_description")}),
    )


@admin.register(FaqItem)
class FaqItemAdmin(admin.ModelAdmin):
    list_display = ("question", "group", "sort_order", "is_published")
    list_editable = ("sort_order", "is_published")
    list_filter = ("group", "is_published")
    search_fields = ("question", "answer")


@admin.register(HomeAdvantage)
class HomeAdvantageAdmin(admin.ModelAdmin):
    list_display = ("title", "sort_order", "is_published")
    list_editable = ("sort_order", "is_published")
    search_fields = ("title", "text")


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ("label", "url", "location", "sort_order", "is_published")
    list_editable = ("sort_order", "is_published")
    list_filter = ("location", "is_published")
    search_fields = ("label", "url")
