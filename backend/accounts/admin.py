from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Address, Favorite, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("username", "phone", "email", "first_name", "last_name", "role", "bonus_balance", "is_staff")
    list_filter = ("role", "is_staff", "is_active")
    search_fields = ("username", "phone", "email", "first_name", "last_name")
    fieldsets = BaseUserAdmin.fieldsets + (
        ("Магазин", {"fields": ("phone", "role", "bonus_balance", "marketing_consent")}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ("Магазин", {"fields": ("phone", "role", "email", "first_name", "last_name")}),
    )


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ("user", "title", "city", "street", "house", "is_default")
    search_fields = ("user__phone", "street", "house")


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ("user", "product", "created_at")
    search_fields = ("user__phone", "product__name")
