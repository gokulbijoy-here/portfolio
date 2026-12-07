"""Django Admin configuration for Skills."""

from django.contrib import admin

from .models import Skill


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "proficiency", "display_order", "is_visible", "updated_at")
    list_editable = ("display_order", "is_visible")
    list_filter = ("category", "is_visible")
    search_fields = ("name", "proficiency")
    ordering = ("category", "display_order", "name")
    actions = ("make_visible", "make_hidden")

    @admin.action(description="Mark selected skills as visible")
    def make_visible(self, request, queryset):
        queryset.update(is_visible=True)

    @admin.action(description="Hide selected skills")
    def make_hidden(self, request, queryset):
        queryset.update(is_visible=False)
