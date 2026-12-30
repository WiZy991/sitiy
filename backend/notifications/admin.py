from django.contrib import admin

from .models import NotificationLog, NotificationTemplate


@admin.register(NotificationTemplate)
class NotificationTemplateAdmin(admin.ModelAdmin):
    list_display = ("event", "channel", "subject", "is_active")
    list_editable = ("is_active",)


@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "event", "recipient", "success")
    list_filter = ("success", "event")
    search_fields = ("recipient", "subject")
    readonly_fields = ("event", "recipient", "subject", "body", "success", "error", "created_at")
