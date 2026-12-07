from django.contrib.sitemaps.views import sitemap
from django.urls import path

from .sitemaps import StaticPortfolioSitemap
from .views import home, robots_txt

app_name = "core"

sitemaps = {
    "portfolio": StaticPortfolioSitemap,
}

urlpatterns = [
    path("", home, name="home"),
    path("robots.txt", robots_txt, name="robots_txt"),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="django.contrib.sitemaps.views.sitemap"),
]
