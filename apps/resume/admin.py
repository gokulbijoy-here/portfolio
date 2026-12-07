"""Django Admin configuration for Resume management."""

from django.contrib import admin

from .models import Resume


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ("title", "is_active", "uploaded_at")
    list_filter = ("is_active",)
    search_fields = ("title", "description")
    readonly_fields = ("uploaded_at",)
    actions = ("set_active_resume",)

    @admin.action(description="Set selected resume as the single active resume")
    def set_active_resume(self, request, queryset):
        selected = queryset.first()
        if selected:
            selected.is_active = True
            selected.save()
