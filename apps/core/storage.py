"""Reusable Django Storage backend for Supabase Storage."""

import mimetypes
import posixpath
import uuid
from urllib.parse import quote

import httpx
from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import Storage
from django.utils.deconstruct import deconstructible


@deconstructible
class SupabaseStorage(Storage):
    """Server-side Django Storage backend backed by Supabase Storage REST API."""

    def __init__(
        self,
        supabase_url: str | None = None,
        service_role_key: str | None = None,
        bucket_name: str | None = None,
    ):
        self.supabase_url = (supabase_url or settings.SUPABASE_URL).rstrip("/")
        self.service_role_key = service_role_key or settings.SUPABASE_SERVICE_ROLE_KEY
        self.bucket_name = bucket_name or settings.SUPABASE_STORAGE_BUCKET

    def _headers(self, content_type: str | None = None) -> dict[str, str]:
        headers = {
            "Authorization": f"Bearer {self.service_role_key}",
            "apikey": self.service_role_key,
        }
        if content_type:
            headers["Content-Type"] = content_type
        return headers

    def _normalize_name(self, name: str) -> str:
        cleaned = name.replace("\\", "/").lstrip("/")
        return posixpath.normpath(cleaned)

    def _object_url(self, name: str) -> str:
        encoded = quote(self._normalize_name(name), safe="/")
        return f"{self.supabase_url}/storage/v1/object/{self.bucket_name}/{encoded}"

    def _open(self, name: str, mode: str = "rb") -> ContentFile:
        with httpx.Client(timeout=30.0) as client:
            resp = client.get(self._object_url(name), headers=self._headers())
            resp.raise_for_status()
            return ContentFile(resp.content, name=name)

    def _save(self, name: str, content) -> str:
        normalized = self._normalize_name(name)
        content.seek(0)
        data = content.read()
        content_type, _ = mimetypes.guess_type(normalized)
        content_type = content_type or "application/octet-stream"

        headers = self._headers(content_type=content_type)
        headers["x-upsert"] = "true"

        with httpx.Client(timeout=60.0) as client:
            resp = client.post(self._object_url(normalized), headers=headers, content=data)
            resp.raise_for_status()
        return normalized

    def get_available_name(self, name: str, max_length: int | None = None) -> str:
        normalized = self._normalize_name(name)
        directory, filename = posixpath.split(normalized)
        stem, ext = posixpath.splitext(filename)
        unique_name = f"{stem}-{uuid.uuid4().hex[:8]}{ext}"
        candidate = posixpath.join(directory, unique_name) if directory else unique_name
        if max_length and len(candidate) > max_length:
            excess = len(candidate) - max_length
            trimmed_stem = stem[: max(1, len(stem) - excess)]
            unique_name = f"{trimmed_stem}-{uuid.uuid4().hex[:8]}{ext}"
            candidate = posixpath.join(directory, unique_name) if directory else unique_name
        return candidate

    def delete(self, name: str) -> None:
        if not name:
            return
        with httpx.Client(timeout=30.0) as client:
            resp = client.delete(self._object_url(name), headers=self._headers())
            if resp.status_code not in (200, 204, 404):
                resp.raise_for_status()

    def exists(self, name: str) -> bool:
        if not name:
            return False
        with httpx.Client(timeout=15.0) as client:
            resp = client.head(self._object_url(name), headers=self._headers())
            return resp.status_code == 200

    def size(self, name: str) -> int:
        if not name:
            return 0
        with httpx.Client(timeout=15.0) as client:
            resp = client.head(self._object_url(name), headers=self._headers())
            resp.raise_for_status()
            return int(resp.headers.get("content-length", 0))

    def url(self, name: str) -> str:
        if not name:
            return ""
        encoded = quote(self._normalize_name(name), safe="/")
        return f"{self.supabase_url}/storage/v1/object/public/{self.bucket_name}/{encoded}"

    def create_signed_url(self, name: str, expires_in: int = 300) -> str:
        """Generate a short-lived signed URL for private/controlled downloads."""
        normalized = self._normalize_name(name)
        encoded = quote(normalized, safe="/")
        sign_endpoint = f"{self.supabase_url}/storage/v1/object/sign/{self.bucket_name}/{encoded}"
        with httpx.Client(timeout=15.0) as client:
            resp = client.post(
                sign_endpoint,
                headers=self._headers(content_type="application/json"),
                json={"expiresIn": expires_in},
            )
            resp.raise_for_status()
            signed_path = resp.json().get("signedURL", "")
        if signed_path.startswith("http"):
            return signed_path
        return f"{self.supabase_url}/storage/v1{signed_path}"
