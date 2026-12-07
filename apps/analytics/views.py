"""Analytics tracking endpoint for client-side interaction events."""

import json

from django.http import JsonResponse
from django.views.decorators.http import require_POST

from .models import AnalyticsEvent
from .services import record_event


@require_POST
def track_event(request):
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"ok": False, "error": "Invalid JSON."}, status=400)

    event_type = payload.get("event_type", "")
    if event_type != AnalyticsEvent.EventType.PROJECT_CLICK:
        return JsonResponse({"ok": False, "error": "Unsupported event type."}, status=400)

    slug = str(payload.get("project_slug", ""))[:120]
    record_event(
        request,
        event_type=AnalyticsEvent.EventType.PROJECT_CLICK,
        page_path="/",
        metadata={"project_slug": slug} if slug else {},
        dedupe_minutes=5,
    )
    return JsonResponse({"ok": True})
