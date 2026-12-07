"""Root URL configuration for the portfolio application."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("apps.core.urls")),
    path("resume/", include("apps.resume.urls")),
    path("contact/", include("apps.contact.urls")),
    path("analytics/", include("apps.analytics.urls")),
]

if settings.DEBUG and not (settings.SUPABASE_URL and settings.SUPABASE_SERVICE_ROLE_KEY):
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
