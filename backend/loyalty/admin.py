from django.contrib import admin

from config.admin_mixins import SingletonAdminMixin

from .models import BonusTransaction, LoyaltySettings


@admin.register(LoyaltySettings)
class LoyaltySettingsAdmin(SingletonAdminMixin, admin.ModelAdmin):
    fieldsets = (
        (
            "Правила",
            {"fields": ("is_enabled", "cashback_percent", "max_spend_percent", "bonus_ttl_days", "welcome_bonus")},
        ),
    )


@admin.register(BonusTransaction)
class BonusTransactionAdmin(admin.ModelAdmin):
    list_display = ("created_at", "user", "kind", "amount", "order", "comment")
    list_filter = ("kind",)
    search_fields = ("user__phone", "comment")
