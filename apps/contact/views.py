"""Contact form submission view with rate limiting and analytics."""

from django.contrib import messages
from django.core.cache import cache
from django.http import JsonResponse
from django.shortcuts import redirect
from django.views.decorators.http import require_POST

from apps.analytics.models import AnalyticsEvent
from apps.analytics.services import build_visitor_hash, record_event

from .forms import ContactForm

RATE_LIMIT_MAX = 5
RATE_LIMIT_WINDOW_SECONDS = 15 * 60


@require_POST
def submit_contact(request):
    is_ajax = request.headers.get("X-Requested-With") == "XMLHttpRequest" or "application/json" in request.headers.get(
        "Accept", ""
    )

    visitor_hash = build_visitor_hash(request)
    rate_key = f"contact_rate:{visitor_hash}"
    attempts = cache.get(rate_key, 0)
    if attempts >= RATE_LIMIT_MAX:
        error_msg = "Too many messages sent recently. Please wait a few minutes before trying again."
        if is_ajax:
            return JsonResponse({"ok": False, "error": error_msg}, status=429)
        messages.error(request, error_msg)
        return redirect("/#contact")

    form = ContactForm(request.POST)
    if not form.is_valid():
        if is_ajax:
            return JsonResponse({"ok": False, "errors": form.errors}, status=400)
        for field_errors in form.errors.values():
            for err in field_errors:
                messages.error(request, err)
        return redirect("/#contact")

    form.save()
    cache.set(rate_key, attempts + 1, RATE_LIMIT_WINDOW_SECONDS)
    record_event(request, event_type=AnalyticsEvent.EventType.CONTACT_SUBMIT, page_path="/#contact")

    success_msg = "Thanks for reaching out! Your message has been received."
    if is_ajax:
        return JsonResponse({"ok": True, "message": success_msg})
    messages.success(request, success_msg)
    return redirect("/#contact")
