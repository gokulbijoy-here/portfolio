"""Privacy-first first-party analytics event model."""

from django.db import models


class AnalyticsEvent(models.Model):
    """Lightweight event tracking without raw IP storage."""

    class EventType(models.TextChoices):
        PAGE_VIEW = "page_view", "Page View"
        PROJECT_CLICK = "project_click", "Project Click"
        RESUME_DOWNLOAD = "resume_download", "Resume Download"
        CONTACT_SUBMIT = "contact_submit", "Contact Submission"

    event_type = models.CharField(max_length=32, choices=EventType.choices, db_index=True)
    page_path = models.CharField(max_length=255, default="/", db_index=True)
    visitor_hash = models.CharField(max_length=64, db_index=True)
    referrer = models.CharField(max_length=255, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["event_type", "-created_at"]),
            models.Index(fields=["event_type", "visitor_hash", "-created_at"]),
        ]

    def __str__(self) -> str:
        return f"{self.get_event_type_display()} @ {self.created_at:%Y-%m-%d %H:%M}"
