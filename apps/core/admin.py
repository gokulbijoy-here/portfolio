"""Django Admin configuration for SiteProfile, Experience, and Admin Dashboard."""

from django.contrib import admin
from django.db.models import Count
from django.utils.html import format_html

from .models import Experience, SiteProfile


@admin.register(SiteProfile)
class SiteProfileAdmin(admin.ModelAdmin):
    list_display = ("full_name", "professional_title", "location", "availability_status", "updated_at")
    readonly_fields = ("updated_at", "profile_image_preview")
    fieldsets = (
        (
            "Identity",
            {
                "fields": (
                    "full_name",
                    "professional_title",
                    "profile_image",
                    "profile_image_preview",
                )
            },
        ),
        (
            "Bio & Availability",
            {
                "fields": (
                    "short_bio",
                    "about",
                    "location",
                    "availability_status",
                )
            },
        ),
        (
            "Contact & Social Links",
            {
                "fields": (
                    "email",
                    "phone",
                    "github_url",
                    "linkedin_url",
                    "other_social_links",
                )
            },
        ),
        (
            "SEO & Metadata",
            {
                "fields": ("meta_description", "updated_at"),
            },
        ),
    )

    def has_add_permission(self, request):
        return not SiteProfile.objects.exists()

    @admin.display(description="Current Profile Image")
    def profile_image_preview(self, obj):
        if obj and obj.profile_image:
            return format_html(
                '<img src="{}" style="max-height:120px;border:2px solid #111;" alt="Profile preview" />',
                obj.profile_image.url,
            )
        return "No image uploaded"


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ("role", "company", "start_date", "end_date", "is_current", "is_published", "display_order")
    list_editable = ("is_published", "display_order")
    list_filter = ("is_published", "is_current")
    search_fields = ("role", "company", "description")


# Customize Admin branding and inject portfolio dashboard metrics
admin.site.site_header = "Portfolio CMS Admin"
admin.site.site_title = "Portfolio CMS"
admin.site.index_title = "Content & Analytics Dashboard"

_original_index = admin.site.index


def _portfolio_admin_index(request, extra_context=None):
    from apps.analytics.models import AnalyticsEvent
    from apps.certifications.models import Certification
    from apps.contact.models import ContactMessage
    from apps.projects.models import Project
    from apps.resume.models import Resume
    from apps.skills.models import Skill

    event_counts = dict(
        AnalyticsEvent.objects.values_list("event_type").annotate(total=Count("id"))
    )
    active_resume = Resume.objects.filter(is_active=True).first()
    recent_messages = ContactMessage.objects.order_by("-created_at")[:5]

    dashboard_stats = {
        "total_projects": Project.objects.count(),
        "published_projects": Project.objects.filter(is_published=True).count(),
        "total_skills": Skill.objects.count(),
        "visible_skills": Skill.objects.filter(is_visible=True).count(),
        "total_certifications": Certification.objects.count(),
        "published_certifications": Certification.objects.filter(is_published=True).count(),
        "total_messages": ContactMessage.objects.count(),
        "unread_messages": ContactMessage.objects.filter(is_read=False).count(),
        "active_resume": active_resume,
        "recent_messages": recent_messages,
        "page_views": event_counts.get(AnalyticsEvent.EventType.PAGE_VIEW, 0),
        "project_clicks": event_counts.get(AnalyticsEvent.EventType.PROJECT_CLICK, 0),
        "resume_downloads": event_counts.get(AnalyticsEvent.EventType.RESUME_DOWNLOAD, 0),
        "contact_submissions": event_counts.get(AnalyticsEvent.EventType.CONTACT_SUBMIT, 0),
    }
    merged_context = {"dashboard_stats": dashboard_stats}
    if extra_context:
        merged_context.update(extra_context)
    return _original_index(request, extra_context=merged_context)


admin.site.index = _portfolio_admin_index
