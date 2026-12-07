from django.urls import path

from .views import download_resume

app_name = "resume"

urlpatterns = [
    path("download/", download_resume, name="download"),
]
