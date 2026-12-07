"""Idempotent management command to seed initial portfolio records."""

from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand

from apps.certifications.models import Certification
from apps.core.models import SiteProfile
from apps.projects.models import Project


class Command(BaseCommand):
    help = "Seed initial SiteProfile, known Projects, and draft Certifications (idempotent)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--profile-image",
            type=str,
            default="",
            help="Optional path to a profile image to upload for SiteProfile.",
        )

    def handle(self, *args, **options):
        if not SiteProfile.objects.exists():
            profile = SiteProfile(
                full_name="Gokul Bijoy",
                professional_title="Computer Science Engineering Student · Software & Applied AI Engineer",
                short_bio=(
                    "Building full-stack web systems and applied AI tools with Python, Django, "
                    "modern web architectures, and practical machine learning workflows."
                ),
                about=(
                    "Computer Science Engineering student focused on backend engineering, "
                    "agentic AI workflows, and shipping reliable software products."
                ),
                location="Kerala, India",
                email="gokulbijoy2@gmail.com",
                availability_status="Open to SWE & Applied AI Internships / Roles",
                github_url="https://github.com/gokulbijoy-here",
                meta_description=(
                    "Gokul Bijoy — Computer Science Engineering student and aspiring Software & "
                    "Applied AI Engineer. Projects, certifications, resume, and contact."
                ),
            )
            image_path = options.get("profile_image", "").strip()
            if image_path and Path(image_path).is_file():
                with open(image_path, "rb") as f:
                    profile.profile_image.save(Path(image_path).name, File(f), save=False)
            profile.save()
            self.stdout.write(self.style.SUCCESS("Created SiteProfile for Gokul Bijoy."))
        else:
            self.stdout.write("SiteProfile already exists; skipping.")

        known_projects = [
            {
                "title": "Kandetham AI",
                "short_description": (
                    "AI-powered localized lost-and-found platform helping people report and discover "
                    "lost items with a bilingual Malayalam/English direction."
                ),
                "description": (
                    "An AI-powered localized lost-and-found platform focused on helping people report "
                    "and discover lost items, designed with a bilingual Malayalam and English direction."
                ),
                "github_url": "",
                "live_url": "",
                "is_featured": True,
                "is_published": True,
                "display_order": 1,
            },
            {
                "title": "Recruiter Agent",
                "short_description": (
                    "AI recruitment and candidate-matching platform using tools to search profiles, "
                    "rank candidates, and explain shortlist decisions."
                ),
                "description": (
                    "An AI recruitment and candidate-matching platform that uses tools to search "
                    "candidate profiles, rank candidates, and explain shortlist decisions."
                ),
                "github_url": "https://github.com/gokulbijoy-here/recruiter-agent",
                "live_url": "https://recruiter-agent-new.vercel.app/agent",
                "is_featured": True,
                "is_published": True,
                "display_order": 2,
            },
            {
                "title": "Woods Events",
                "short_description": (
                    "Event services website covering event arrangements including sound, lighting, "
                    "stage, setting, and catering."
                ),
                "description": (
                    "An event services website covering event arrangements such as sound, lighting, "
                    "stage, setting, and catering."
                ),
                "github_url": "",
                "live_url": "https://woods-events.vercel.app/",
                "is_featured": False,
                "is_published": True,
                "display_order": 3,
            },
            {
                "title": "Food Delivery Time Predictor",
                "short_description": (
                    "Machine learning project using Random Forest to predict food delivery time "
                    "(MAE: 4.64, RMSE: 5.73, R²: 0.861)."
                ),
                "description": (
                    "A machine learning project using Random Forest to predict food delivery time.\n\n"
                    "Evaluation Metrics:\n"
                    "- MAE: 4.64\n"
                    "- RMSE: 5.73\n"
                    "- R²: 0.861"
                ),
                "github_url": "",
                "live_url": "",
                "is_featured": False,
                "is_published": True,
                "display_order": 4,
            },
        ]

        for proj_data in known_projects:
            _, created = Project.objects.get_or_create(
                title=proj_data["title"],
                defaults=proj_data,
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Seeded project: {proj_data['title']}"))

        # Seed Oracle certifications as unpublished drafts so user can verify/add credential details in Admin
        draft_certs = [
            {
                "name": "Oracle Cloud Infrastructure Foundations Associate — 1Z0-1085-26",
                "issuer": "Oracle",
                "description": "Draft record — verify credential ID, issue date, and verification URL in Django Admin before publishing.",
                "is_published": False,
                "display_order": 1,
            },
            {
                "name": "Oracle Agentic AI Foundations Associate — 1Z0-1157-26",
                "issuer": "Oracle",
                "description": "Draft record — verify credential ID, issue date, and verification URL in Django Admin before publishing.",
                "is_published": False,
                "display_order": 2,
            },
        ]

        for cert_data in draft_certs:
            _, created = Certification.objects.get_or_create(
                name=cert_data["name"],
                defaults=cert_data,
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Seeded draft certification: {cert_data['name']}"))
