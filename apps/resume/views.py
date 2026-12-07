"""Resume download endpoint with analytics tracking."""

from django.http import FileResponse, Http404
from django.shortcuts import redirect

from apps.analytics.models import AnalyticsEvent
from apps.analytics.services import record_event

from .models import Resume


def download_resume(request):
    resume = Resume.objects.filter(is_active=True).first()
    if not resume or not resume.pdf_file:
        raise Http404("No active resume is currently available.")

    record_event(
        request,
        event_type=AnalyticsEvent.EventType.RESUME_DOWNLOAD,
        page_path="/resume/download/",
        metadata={"resume_id": resume.pk, "title": resume.title},
    )

    file_url = resume.pdf_file.url
    if file_url.startswith("http"):
        return redirect(file_url)
    return FileResponse(resume.pdf_file.open("rb"), as_attachment=True, filename="resume.pdf")
