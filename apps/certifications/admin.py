"""Django Admin configuration for Certifications."""

from django.contrib import admin

from .models import Certification


@admin.register(Certification)
class CertificationAdmin(admin.ModelAdmin):
    list_display = ("name", "issuer", "issue_date", "credential_id", "is_published", "display_order")
    list_editable = ("is_published", "display_order")
    list_filter = ("is_published", "issuer")
    search_fields = ("name", "issuer", "credential_id", "description")
    ordering = ("display_order", "-issue_date", "-created_at")
    actions = ("publish_certifications", "unpublish_certifications")

    @admin.action(description="Publish selected certifications")
    def publish_certifications(self, request, queryset):
        queryset.update(is_published=True)

    @admin.action(description="Unpublish selected certifications")
    def unpublish_certifications(self, request, queryset):
        queryset.update(is_published=False)
