"""Skill model for categorized technical skills."""

from django.db import models


class Skill(models.Model):
    """Technical skill displayed in grouped categories and linked to projects."""

    class Category(models.TextChoices):
        LANGUAGES = "languages", "Programming Languages"
        BACKEND = "backend", "Backend Development"
        FRONTEND = "frontend", "Frontend Development"
        AI_ML = "ai_ml", "AI / Machine Learning"
        DATABASES = "databases", "Databases"
        TOOLS = "tools", "Tools and Platforms"

    name = models.CharField(max_length=80, unique=True)
    category = models.CharField(max_length=32, choices=Category.choices, db_index=True)
    proficiency = models.CharField(
        max_length=40,
        blank=True,
        help_text="Optional label such as Core, Proficient, or Exploring.",
    )
    icon = models.CharField(
        max_length=60,
        blank=True,
        help_text="Optional short icon key or badge text.",
    )
    display_order = models.PositiveIntegerField(default=0, db_index=True)
    is_visible = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["category", "display_order", "name"]
        indexes = [
            models.Index(fields=["is_visible", "category", "display_order"]),
        ]

    def __str__(self) -> str:
        return f"{self.name} ({self.get_category_display()})"
