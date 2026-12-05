"""Tests for the admin-managed content, inquiries, blog search and events."""

import json
import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from analytics.models import Event

from .models import (
    ContactMessage, Post, Project, Service, SiteSettings, Skill, Testimonial, TimelineEntry,
)

CHROME = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"


class ProjectPublishingTests(TestCase):

    def setUp(self):
        self.hidden = Project.objects.create(
            title="Secret Shop", description="d", image="projects/x.jpg", category="django",
            technologies="Django", is_published=False, featured=True,
        )

    def test_unpublished_project_is_hidden_everywhere(self):
        for name in ["home", "projects"]:
            self.assertNotContains(self.client.get(reverse(name)), "Secret Shop")
        self.assertEqual(self.client.get(self.hidden.get_absolute_url()).status_code, 404)
        titles = [p["title"] for p in self.client.get(reverse("terminal_data")).json()["projects"]]
        self.assertNotIn("Secret Shop", titles)
        self.assertNotContains(self.client.get(reverse("sitemap")), "/project/secret-shop/")

    def test_staff_can_preview_an_unpublished_project(self):
        admin = get_user_model().objects.create_superuser("boss", "boss@example.com", "pass12345")
        self.client.force_login(admin)
        self.assertEqual(self.client.get(self.hidden.get_absolute_url()).status_code, 200)

    def test_case_study_shows_contribution_related_and_reviews(self):
        a = Project.objects.create(title="Alpha", description="d", image="projects/a.jpg", category="frontend",
                                   technologies="HTML", kind="business", contribution="Design and build")
        Project.objects.create(title="Beta", description="d", image="projects/b.jpg", category="frontend",
                               technologies="HTML", kind="business")
        Testimonial.objects.create(name="Client A", message="Great work", project=a, company="Alpha Co")
        html = self.client.get(a.get_absolute_url()).content.decode()
        self.assertIn("My contribution", html)
        self.assertIn("Related <span>projects</span>", html)
        self.assertIn("Beta", html)
        self.assertIn("Great work", html)
        self.assertIn("Alpha Co", html)


class SiteSettingsTests(TestCase):

    def setUp(self):
        self.media = tempfile.mkdtemp()
        self.override = override_settings(MEDIA_ROOT=self.media)
        self.override.enable()

    def tearDown(self):
        self.override.disable()
        shutil.rmtree(self.media, ignore_errors=True)

    def test_availability_and_headline_come_from_settings(self):
        SiteSettings.objects.filter(pk=1).update(hero_headline="Hello from the admin", available_for_work=True)
        html = self.client.get(reverse("home")).content.decode()
        self.assertIn("Hello from the admin", html)
        self.assertIn("AVAILABLE FOR FREELANCE WORK", html)
        SiteSettings.objects.filter(pk=1).update(available_for_work=False)
        self.assertNotContains(self.client.get(reverse("home")), "AVAILABLE FOR FREELANCE WORK")

    def test_uploaded_cv_replaces_the_built_in_one(self):
        self.assertContains(self.client.get(reverse("about")), "/static/cv/Rana_Umar_CV.pdf")
        s = SiteSettings.load()
        s.cv_file = SimpleUploadedFile("new-cv.pdf", b"%PDF-1.4 test", content_type="application/pdf")
        s.save()
        html = self.client.get(reverse("about")).content.decode()
        self.assertIn("/media/cv/new-cv", html)
        self.assertNotIn("/static/cv/Rana_Umar_CV.pdf", html)

    def test_settings_validation(self):
        from django.core.exceptions import ValidationError
        s = SiteSettings.load()
        s.whatsapp_number = "123"
        with self.assertRaises(ValidationError):
            s.full_clean()
        s.whatsapp_number = "+92 323 8144826"
        s.cv_file = SimpleUploadedFile("cv.exe", b"MZ", content_type="application/octet-stream")
        with self.assertRaises(ValidationError):
            s.full_clean()

    def test_settings_admin_opens_the_single_form(self):
        admin = get_user_model().objects.create_superuser("boss", "boss@example.com", "pass12345")
        self.client.force_login(admin)
        response = self.client.get(reverse("admin:base_sitesettings_changelist"))
        self.assertRedirects(response, reverse("admin:base_sitesettings_change", args=[1]))


@override_settings(NOTIFY_EMAILS=["owner@example.com"])
class InquiryTests(TestCase):

    def test_contact_page_has_three_steps(self):
        html = self.client.get(reverse("contact")).content.decode()
        self.assertEqual(html.count('class="ct-stage"'), 3)
        for field in ["company", "timeline", "feature_choices", "reference_url"]:
            self.assertIn(f'name="{field}"', html)

    def test_inquiry_saves_new_fields_and_counts_an_event(self):
        response = self.client.post(reverse("contact"), {
            "name": "Ali", "email": "ali@example.com", "company": "Ali Traders",
            "project_type": "ecommerce", "budget": "50k_100k", "timeline": "1_month",
            "feature_choices": ["payments", "admin"], "reference_url": "https://example.com",
            "subject": "Online store", "message": "I need an online store for my shop.", "website": "",
        }, HTTP_USER_AGENT=CHROME)
        self.assertEqual(response.status_code, 302)
        lead = ContactMessage.objects.get()
        self.assertEqual(lead.company, "Ali Traders")
        self.assertEqual(lead.timeline, "1_month")
        self.assertEqual(sorted(lead.feature_list), ["Admin panel", "Online payments"])
        self.assertEqual(lead.reference_url, "https://example.com")
        self.assertIn("Ali Traders", mail.outbox[0].body)
        self.assertIn("Online payments", mail.outbox[0].body)
        self.assertEqual(Event.objects.filter(name="inquiry_sent").count(), 1)

    def test_new_statuses_show_on_the_dashboard(self):
        ContactMessage.objects.create(name="A", email="a@example.com", subject="s", message="m", status="discussion")
        ContactMessage.objects.create(name="B", email="b@example.com", subject="s", message="m", status="proposal")
        admin = get_user_model().objects.create_superuser("boss", "boss@example.com", "pass12345")
        self.client.force_login(admin)
        html = self.client.get(reverse("admin:index")).content.decode()
        self.assertIn("In discussion", html)
        self.assertIn("Proposal sent", html)


class ContentTests(TestCase):

    def test_featured_testimonial_comes_first_and_shows_company(self):
        Testimonial.objects.create(name="Older Featured", message="m1", company="Gold Co", is_featured=True)
        Testimonial.objects.create(name="Newer Normal", message="m2")
        self.assertEqual(Testimonial.objects.first().name, "Older Featured")
        self.assertContains(self.client.get(reverse("home")), "Gold Co")

    def test_review_form_has_company_and_waits_for_approval(self):
        self.client.post(reverse("leave_review"), {"name": "Sara", "role": "Owner", "company": "Sara Boutique",
                                                   "rating": 5, "message": "Lovely website and quick work.", "website": ""})
        review = Testimonial.objects.get(name="Sara")
        self.assertEqual(review.company, "Sara Boutique")
        self.assertFalse(review.is_published)

    def test_skills_and_timeline_are_managed_in_the_admin(self):
        Skill.objects.filter(key="photoshop").update(is_published=False)
        TimelineEntry.objects.create(kind="certification", title="Advanced Django Course", order=99)
        response = self.client.get(reverse("about"))
        names = [s["name"] for s in response.context["universe"]]
        self.assertNotIn("Adobe Photoshop", names)
        self.assertIn("Authentication", names)
        self.assertContains(response, "Advanced Django Course")
        education = json.dumps(self.client.get(reverse("terminal_data")).json())
        self.assertIn("Authentication", education)

    def test_blog_search_and_featured(self):
        Post.objects.create(title="Django tips", excerpt="e", body="Use the ORM well", is_published=True, tags="Django")
        Post.objects.create(title="Pricing guide", excerpt="e", body="How much a site costs", is_published=True,
                            is_featured=True, tags="Business")
        response = self.client.get(reverse("blog"))
        self.assertEqual(response.context["featured"].title, "Pricing guide")
        response = self.client.get(reverse("blog"), {"q": "ORM"})
        self.assertContains(response, "Django tips")
        self.assertNotContains(response, "Pricing guide")
        self.assertIsNone(response.context["featured"])


class EventTests(TestCase):

    def post(self, data, origin="http://testserver", ua=CHROME):
        headers = {"HTTP_USER_AGENT": ua}
        if origin:
            headers["HTTP_ORIGIN"] = origin
        return self.client.post(reverse("analytics_event"), json.dumps(data), content_type="application/json", **headers)

    def test_allowed_event_from_this_site_is_saved(self):
        self.assertEqual(self.post({"name": "cv_download", "path": "/about/"}).status_code, 204)
        event = Event.objects.get()
        self.assertEqual((event.name, event.path), ("cv_download", "/about/"))

    def test_bad_requests_are_rejected(self):
        self.assertEqual(self.post({"name": "cv_download"}, origin="https://evil.example.com").status_code, 403)
        self.assertEqual(self.post({"name": "hack"}).status_code, 400)
        self.assertEqual(self.post({"name": "inquiry_sent"}).status_code, 400)  # only the server counts inquiries
        self.post({"name": "cv_download"}, ua="Googlebot/2.1")
        self.assertEqual(Event.objects.count(), 0)

    def test_staff_clicks_are_not_counted(self):
        admin = get_user_model().objects.create_superuser("boss", "boss@example.com", "pass12345")
        self.client.force_login(admin)
        self.post({"name": "whatsapp_click"})
        self.assertEqual(Event.objects.count(), 0)

    def test_dashboard_shows_actions_and_conversion(self):
        self.post({"name": "cv_download"})
        admin = get_user_model().objects.create_superuser("boss", "boss@example.com", "pass12345")
        self.client.force_login(admin)
        html = self.client.get(reverse("admin:index")).content.decode()
        self.assertIn("Actions &amp; conversion", html)
        self.assertIn("CV downloads", html)
