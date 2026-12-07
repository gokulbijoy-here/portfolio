"""Project model with unique slug generation and skill relationships."""

from django.db import models
from django.utils.text import slugify

from apps.core.validators import validate_image_file
from apps.skills.models import Skill


class Project(models.Model):
    """Portfolio project showcase item."""

    class Status(models.TextChoices):
        COMPLETED = "completed", "Completed"
        IN_PROGRESS = "in_progress", "In Progress"
        ARCHIVED = "archived", "Archived"

    title = models.CharField(max_length=150)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    short_description = models.CharField(max_length=280)
    description = models.TextField()
    thumbnail = models.ImageField(
        upload_to="projects/",
        validators=[validate_image_file],
        blank=True,
        null=True,
    )
    technologies = models.ManyToManyField(Skill, blank=True, related_name="projects")
    github_url = models.URLField(blank=True)
    live_url = models.URLField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.COMPLETED)
    is_featured = models.BooleanField(default=False, db_index=True)
    is_published = models.BooleanField(default=True, db_index=True)
    display_order = models.PositiveIntegerField(default=0, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-is_featured", "display_order", "-created_at"]
        indexes = [
            models.Index(fields=["is_published", "-is_featured", "display_order"]),
        ]

    def __str__(self) -> str:
        return self.title

    def _generate_unique_slug(self) -> str:
        base_slug = slugify(self.title) or "project"
        candidate = base_slug
        counter = 2
        while Project.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
            candidate = f"{base_slug}-{counter}"
            counter += 1
        return candidate

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self._generate_unique_slug()
        super().save(*args, **kwargs)
