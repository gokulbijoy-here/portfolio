"""Certification model with file upload validation."""

from django.db import models

from apps.core.validators import validate_certificate_file


class Certification(models.Model):
    """Professional certification or credential."""

    name = models.CharField(max_length=180)
    issuer = models.CharField(max_length=150)
    issue_date = models.DateField(blank=True, null=True)
    expiry_date = models.DateField(blank=True, null=True)
    credential_id = models.CharField(max_length=120, blank=True)
    credential_url = models.URLField(blank=True)
    certificate_file = models.FileField(
        upload_to="certifications/",
        validators=[validate_certificate_file],
        blank=True,
        null=True,
    )
    description = models.TextField(blank=True)
    is_published = models.BooleanField(default=True, db_index=True)
    display_order = models.PositiveIntegerField(default=0, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["display_order", "-issue_date", "-created_at"]
        indexes = [
            models.Index(fields=["is_published", "display_order"]),
        ]

    def __str__(self) -> str:
        return f"{self.name} — {self.issuer}"
