"""Privacy-first analytics helpers (no raw IP storage)."""

import hashlib
from datetime import timedelta

from django.conf import settings
from django.utils import timezone

from .models import AnalyticsEvent


def get_client_ip(request) -> str:
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "unknown")


def build_visitor_hash(request) -> str:
    """Create a daily rotating anonymous visitor hash without storing raw IPs."""
    ip = get_client_ip(request)
    ua = request.META.get("HTTP_USER_AGENT", "")[:200]
    day = timezone.now().strftime("%Y-%m-%d")
    raw = f"{settings.SECRET_KEY}:{ip}:{ua}:{day}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def record_event(
    request,
    event_type: str,
    page_path: str = "/",
    metadata: dict | None = None,
    dedupe_minutes: int = 0,
) -> AnalyticsEvent | None:
    """Persist an AnalyticsEvent with optional deduplication window."""
    visitor_hash = build_visitor_hash(request)
    referrer = (request.META.get("HTTP_REFERER") or "")[:255]

    if dedupe_minutes > 0:
        cutoff = timezone.now() - timedelta(minutes=dedupe_minutes)
        recent_qs = AnalyticsEvent.objects.filter(
            event_type=event_type,
            visitor_hash=visitor_hash,
            page_path=page_path[:255],
            created_at__gte=cutoff,
        )
        if metadata and "project_slug" in metadata:
            recent_qs = recent_qs.filter(metadata__project_slug=metadata["project_slug"])
        if recent_qs.exists():
            return None

    return AnalyticsEvent.objects.create(
        event_type=event_type,
        page_path=page_path[:255],
        visitor_hash=visitor_hash,
        referrer=referrer,
        metadata=metadata or {},
    )
