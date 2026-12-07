"""Django Admin configuration for First-Party Analytics."""

from django.contrib import admin
from django.db.models import Count
from django.db.models.functions import TruncDate

from .models import AnalyticsEvent


@admin.register(AnalyticsEvent)
class AnalyticsEventAdmin(admin.ModelAdmin):
    list_display = ("event_type", "page_path", "referrer", "created_at")
    list_filter = ("event_type", "created_at")
    search_fields = ("page_path", "referrer")
    readonly_fields = ("event_type", "page_path", "visitor_hash", "referrer", "metadata", "created_at")
    ordering = ("-created_at",)

    def has_add_permission(self, request):
        return False

    def changelist_view(self, request, extra_context=None):
        counts = dict(
            AnalyticsEvent.objects.values_list("event_type").annotate(total=Count("id"))
        )
        daily = (
            AnalyticsEvent.objects.annotate(day=TruncDate("created_at"))
            .values("day", "event_type")
            .annotate(total=Count("id"))
            .order_by("-day")[:20]
        )
        summary = {
            "page_views": counts.get(AnalyticsEvent.EventType.PAGE_VIEW, 0),
            "project_clicks": counts.get(AnalyticsEvent.EventType.PROJECT_CLICK, 0),
            "resume_downloads": counts.get(AnalyticsEvent.EventType.RESUME_DOWNLOAD, 0),
            "contact_submissions": counts.get(AnalyticsEvent.EventType.CONTACT_SUBMIT, 0),
            "daily_breakdown": list(daily),
        }
        context = {"analytics_summary": summary}
        if extra_context:
            context.update(extra_context)
        return super().changelist_view(request, extra_context=context)
