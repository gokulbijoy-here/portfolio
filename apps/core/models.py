"""Core models: singleton SiteProfile and optional Experience."""

from django.core.exceptions import ValidationError
from django.db import models

from .validators import validate_image_file


class SiteProfile(models.Model):
    """Singleton profile record managed via Django Admin."""

    full_name = models.CharField(max_length=120)
    professional_title = models.CharField(max_length=160)
    profile_image = models.ImageField(
        upload_to="profile/",
        validators=[validate_image_file],
        blank=True,
        null=True,
    )
    short_bio = models.TextField(help_text="Short introduction displayed in the Hero section.")
    about = models.TextField(blank=True, help_text="Extended bio or about details.")
    location = models.CharField(max_length=120, blank=True)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)
    availability_status = models.CharField(
        max_length=120,
        blank=True,
        help_text="e.g. Open to SWE / Applied AI roles",
    )
    github_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    other_social_links = models.JSONField(
        default=list,
        blank=True,
        help_text='Optional list of {"label": "X", "url": "https://..."} objects.',
    )
    meta_description = models.CharField(
        max_length=160,
        blank=True,
        help_text="SEO meta description (max 160 characters).",
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Site Profile"
        verbose_name_plural = "Site Profile"

    def __str__(self) -> str:
        return self.full_name

    def clean(self) -> None:
        if not self.pk and SiteProfile.objects.exists():
            raise ValidationError("Only one SiteProfile record can exist. Edit the existing profile instead.")
        if self.other_social_links and not isinstance(self.other_social_links, list):
            raise ValidationError({"other_social_links": "Must be a JSON list of {label, url} objects."})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)


class Experience(models.Model):
    """Optional work/internship experience model (hidden if none published)."""

    company = models.CharField(max_length=140)
    role = models.CharField(max_length=140)
    employment_type = models.CharField(max_length=60, blank=True)
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    description = models.TextField(blank=True)
    is_current = models.BooleanField(default=False)
    is_published = models.BooleanField(default=True, db_index=True)
    display_order = models.PositiveIntegerField(default=0, db_index=True)

    class Meta:
        ordering = ["display_order", "-start_date"]
        verbose_name = "Experience"
        verbose_name_plural = "Experience"

    def __str__(self) -> str:
        return f"{self.role} at {self.company}"
