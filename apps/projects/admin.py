"""Django Admin configuration for Projects."""

from django.contrib import admin
from django.utils.html import format_html

from .models import Project


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "status",
        "is_featured",
        "is_published",
        "display_order",
        "updated_at",
    )
    list_editable = ("is_featured", "is_published", "display_order")
    list_filter = ("is_published", "is_featured", "status", "technologies")
    search_fields = ("title", "short_description", "description")
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ("technologies",)
    readonly_fields = ("created_at", "updated_at", "thumbnail_preview")
    ordering = ("-is_featured", "display_order", "-created_at")
    actions = ("publish_projects", "unpublish_projects", "feature_projects", "unfeature_projects")

    fieldsets = (
        (
            "Project Details",
            {
                "fields": (
                    "title",
                    "slug",
                    "short_description",
                    "description",
                    "status",
                )
            },
        ),
        (
            "Media & Stack",
            {
                "fields": (
                    "thumbnail",
                    "thumbnail_preview",
                    "technologies",
                )
            },
        ),
        (
            "Links",
            {
                "fields": ("github_url", "live_url"),
            },
        ),
        (
            "Visibility & Ordering",
            {
                "fields": (
                    "is_featured",
                    "is_published",
                    "display_order",
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )

    @admin.display(description="Thumbnail Preview")
    def thumbnail_preview(self, obj):
        if obj and obj.thumbnail:
            return format_html(
                '<img src="{}" style="max-height:120px;border:2px solid #111;" alt="Thumbnail" />',
                obj.thumbnail.url,
            )
        return "No thumbnail uploaded"

    @admin.action(description="Publish selected projects")
    def publish_projects(self, request, queryset):
        queryset.update(is_published=True)

    @admin.action(description="Unpublish selected projects")
    def unpublish_projects(self, request, queryset):
        queryset.update(is_published=False)

    @admin.action(description="Mark selected projects as featured")
    def feature_projects(self, request, queryset):
        queryset.update(is_featured=True)

    @admin.action(description="Remove featured status from selected projects")
    def unfeature_projects(self, request, queryset):
        queryset.update(is_featured=False)
