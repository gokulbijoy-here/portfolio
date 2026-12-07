from django.conf import settings


def site_context(request):
    """Provide global site metadata to all templates."""
    return {
        "SITE_URL": settings.SITE_URL,
    }
