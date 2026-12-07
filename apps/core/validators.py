"""Upload file type and file size validators."""

from pathlib import Path

from django.conf import settings
from django.core.exceptions import ValidationError

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
DOCUMENT_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png", ".webp"}
PDF_EXTENSIONS = {".pdf"}


def _validate_file(value, allowed_extensions: set[str], max_mb: int = 5) -> None:
    ext = Path(value.name).suffix.lower()
    if ext not in allowed_extensions:
        allowed = ", ".join(sorted(allowed_extensions))
        raise ValidationError(f"Unsupported file type '{ext}'. Allowed types: {allowed}.")
    max_bytes = getattr(settings, "MAX_UPLOAD_FILE_SIZE", max_mb * 1024 * 1024)
    if value.size > max_bytes:
        raise ValidationError(f"File size exceeds the {max_mb} MB limit.")


def validate_image_file(value) -> None:
    """Validate uploaded images (JPG, PNG, WEBP up to 5 MB)."""
    _validate_file(value, IMAGE_EXTENSIONS, max_mb=5)


def validate_certificate_file(value) -> None:
    """Validate uploaded certificate files (PDF or image up to 5 MB)."""
    _validate_file(value, DOCUMENT_EXTENSIONS, max_mb=5)


def validate_pdf_file(value) -> None:
    """Validate uploaded PDF files (PDF up to 5 MB)."""
    _validate_file(value, PDF_EXTENSIONS, max_mb=5)
