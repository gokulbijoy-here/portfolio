"""Core views: portfolio landing page, robots.txt, and SEO structured data."""

import json
from collections import OrderedDict

from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import render

from apps.analytics.models import AnalyticsEvent
from apps.analytics.services import record_event
from apps.certifications.models import Certification
from apps.projects.models import Project
from apps.resume.models import Resume
from apps.skills.models import Skill

from .models import Experience, SiteProfile


def home(request):
    """Render the single-page bento portfolio from database records."""
    profile = SiteProfile.objects.first()

    if profile and not profile.linkedin_url:
        profile.linkedin_url = "https://www.linkedin.com/in/gokul-v-b-84b2b5286/"

    # Group visible skills by category in declared choice order, omitting empty categories
    visible_skills = Skill.objects.filter(is_visible=True).order_by("category", "display_order", "name")
    category_labels = dict(Skill.Category.choices)
    skills_by_category = OrderedDict()
    for skill in visible_skills:
        label = category_labels.get(skill.category, skill.category)
        skills_by_category.setdefault(label, []).append(skill)

    projects = (
        Project.objects.filter(is_published=True)
        .prefetch_related("technologies")
        .order_by("-is_featured", "display_order", "-created_at")
    )

    # Retire the legacy card without deleting the original admin record.
    projects = list(projects)
    has_applypilot = any(p.title.casefold() == "applypilot" or p.slug == "applypilot" for p in projects)
    for index, project in enumerate(projects):
        if project.slug == "recruiter-agent":
            if has_applypilot:
                projects.pop(index)
            else:
                projects[index] = {
                    "title": "ApplyPilot",
                    "slug": "applypilot",
                    "short_description": "Track job applications and interview progress in one place.",
                    "description": "ApplyPilot is an AI job application agent that helps you keep track of applications and interviews.",
                    "live_url": "https://applypilot.d2m66dnnqrws1c.amplifyapp.com/",
                    "get_status_display": "Live",
                }
            break

    certifications = Certification.objects.filter(is_published=True).order_by(
        "display_order", "-issue_date", "-created_at"
    )

    experiences = Experience.objects.filter(is_published=True).order_by("display_order", "-start_date")
    active_resume = Resume.objects.filter(is_active=True).first()

    # Record page view with 30-minute deduplication per daily anonymous visitor hash
    record_event(request, event_type=AnalyticsEvent.EventType.PAGE_VIEW, page_path="/", dedupe_minutes=30)

    # Build Schema.org Person JSON-LD safely
    schema_data = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": profile.full_name if profile else "Developer Portfolio",
        "jobTitle": profile.professional_title if profile else "",
        "description": (profile.meta_description or profile.short_bio) if profile else "",
        "url": settings.SITE_URL,
    }
    if profile:
        same_as = [u for u in [profile.github_url, profile.linkedin_url] if u]
        if profile.other_social_links:
            same_as.extend(item.get("url") for item in profile.other_social_links if isinstance(item, dict) and item.get("url"))
        if same_as:
            schema_data["sameAs"] = same_as
        if profile.profile_image:
            schema_data["image"] = request.build_absolute_uri(profile.profile_image.url)

    context = {
        "profile": profile,
        "skills_by_category": skills_by_category,
        "projects": projects,
        "certifications": certifications,
        "experiences": experiences,
        "active_resume": active_resume,
        "schema_json": json.dumps(schema_data),
    }
    return render(request, "index.html", context)


def robots_txt(request):
    """Serve robots.txt pointing crawlers to the XML sitemap."""
    lines = [
        "User-agent: *",
        "Allow: /",
        "Disallow: /admin/",
        f"Sitemap: {settings.SITE_URL}/sitemap.xml",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain")
