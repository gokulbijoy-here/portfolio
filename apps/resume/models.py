"""Resume model enforcing a single active resume at a time."""

from django.db import models, transaction
from django.db.models import Q

from apps.core.validators import validate_pdf_file


class Resume(models.Model):
    """Uploaded resume PDF stored in Supabase Storage."""

    title = models.CharField(max_length=150, default="Curriculum Vitae")
    description = models.TextField(
        blank=True,
        help_text="Short description displayed in the Resume section.",
    )
    pdf_file = models.FileField(
        upload_to="resumes/",
        validators=[validate_pdf_file],
    )
    uploaded_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["-is_active", "-uploaded_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["is_active"],
                condition=Q(is_active=True),
                name="unique_active_resume",
            )
        ]

    def __str__(self) -> str:
        status = "Active" if self.is_active else "Archived"
        return f"{self.title} ({status})"

    def save(self, *args, **kwargs):
        with transaction.atomic():
            if self.is_active:
                Resume.objects.filter(is_active=True).exclude(pk=self.pk).update(is_active=False)
            super().save(*args, **kwargs)
