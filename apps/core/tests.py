"""Automated tests for models, views, forms, validators, and analytics."""

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from apps.analytics.models import AnalyticsEvent
from apps.certifications.models import Certification
from apps.contact.models import ContactMessage
from apps.core.models import SiteProfile
from apps.projects.models import Project
from apps.resume.models import Resume
from apps.skills.models import Skill


class PortfolioCoreTests(TestCase):
    def setUp(self):
        self.profile = SiteProfile.objects.create(
            full_name="Gokul Bijoy",
            professional_title="Software & Applied AI Engineer",
            short_bio="Building full-stack and applied AI systems.",
            email="gokulbijoy2@gmail.com",
            location="Kerala, India",
        )
        self.skill_py = Skill.objects.create(
            name="Python",
            category=Skill.Category.LANGUAGES,
            proficiency="Core",
            is_visible=True,
        )
        self.skill_hidden = Skill.objects.create(
            name="HiddenSkill",
            category=Skill.Category.TOOLS,
            is_visible=False,
        )

    def test_site_profile_singleton(self):
        second = SiteProfile(
            full_name="Another Person",
            professional_title="Dev",
            short_bio="Bio",
            email="other@example.com",
        )
        with self.assertRaises(ValidationError):
            second.save()

    def test_project_unique_slug_for_duplicate_titles(self):
        p1 = Project.objects.create(
            title="Recruiter Agent",
            short_description="First",
            description="Details 1",
            is_featured=True,
            is_published=True,
        )
        p2 = Project.objects.create(
            title="Recruiter Agent",
            short_description="Second",
            description="Details 2",
            is_published=True,
        )
        self.assertEqual(p1.slug, "recruiter-agent")
        self.assertEqual(p2.slug, "recruiter-agent-2")

    def test_single_active_resume_constraint(self):
        pdf1 = SimpleUploadedFile("r1.pdf", b"%PDF-1.4 test1", content_type="application/pdf")
        pdf2 = SimpleUploadedFile("r2.pdf", b"%PDF-1.4 test2", content_type="application/pdf")
        r1 = Resume.objects.create(title="Resume V1", pdf_file=pdf1, is_active=True)
        r2 = Resume.objects.create(title="Resume V2", pdf_file=pdf2, is_active=True)
        r1.refresh_from_db()
        self.assertFalse(r1.is_active)
        self.assertTrue(r2.is_active)

    def test_home_page_renders_dynamic_content_and_records_pageview(self):
        Project.objects.create(
            title="Published Project",
            short_description="Visible",
            description="Full description",
            is_published=True,
        )
        Project.objects.create(
            title="Draft Project",
            short_description="Hidden",
            description="Hidden description",
            is_published=False,
        )
        Certification.objects.create(
            name="Published Cert",
            issuer="Oracle",
            is_published=True,
        )

        resp = self.client.get(reverse("core:home"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Gokul Bijoy")
        self.assertContains(resp, "Python")
        self.assertNotContains(resp, "HiddenSkill")
        self.assertContains(resp, "Published Project")
        self.assertNotContains(resp, "Draft Project")
        self.assertContains(resp, "Published Cert")
        self.assertEqual(
            AnalyticsEvent.objects.filter(event_type=AnalyticsEvent.EventType.PAGE_VIEW).count(),
            1,
        )

    def test_contact_submission_and_honeypot(self):
        resp = self.client.post(
            reverse("contact:submit"),
            {
                "name": "Recruiter",
                "email": "recruiter@example.com",
                "subject": "Interview",
                "message": "We would like to schedule an interview with you.",
                "website": "",
            },
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 1)
        self.assertEqual(
            AnalyticsEvent.objects.filter(event_type=AnalyticsEvent.EventType.CONTACT_SUBMIT).count(),
            1,
        )

        # Honeypot filled should be rejected
        spam_resp = self.client.post(
            reverse("contact:submit"),
            {
                "name": "Bot",
                "email": "bot@example.com",
                "subject": "Spam",
                "message": "Buy cheap things now!",
                "website": "https://spam.example.com",
            },
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(spam_resp.status_code, 400)
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_seo_endpoints(self):
        robots = self.client.get(reverse("core:robots_txt"))
        self.assertEqual(robots.status_code, 200)
        self.assertContains(robots, "Sitemap:")

        sitemap = self.client.get("/sitemap.xml")
        self.assertEqual(sitemap.status_code, 200)
        self.assertContains(sitemap, "<urlset")
