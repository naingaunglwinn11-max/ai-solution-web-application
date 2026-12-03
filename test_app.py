"""Regression and workflow tests for the professional edition."""
import os
from pathlib import Path
import re
import secrets
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from html import unescape
from unittest.mock import patch

from sqlalchemy.engine import make_url
from sqlalchemy.exc import DBAPIError

test_database_url = os.getenv("AI_TEST_DATABASE_URL", "sqlite:///:memory:")
database = make_url(test_database_url)
if database.get_backend_name() == "mysql":
    if database.host != "127.0.0.1" or not (database.database or "").startswith("ai_solution_test"):
        raise RuntimeError("MySQL tests require a disposable local database named ai_solution_test*.")
elif test_database_url != "sqlite:///:memory:":
    raise RuntimeError("SQLite tests require an in-memory database.")

with patch.dict(os.environ, {"DATABASE_URL": test_database_url}):
    from app import Admin, Inquiry, Review, app, db
    from content import CATALOG
    from photography import ATRIUM_COMPACT, ATRIUM_WIDE, OFFICE, SERVICE_PHOTOS, WORKPLACE


class ApplicationTests(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True, PROPAGATE_EXCEPTIONS=False)
        self.client = app.test_client()
        with app.app_context():
            db.create_all()

    def tearDown(self):
        with app.app_context():
            db.session.remove()
            db.drop_all()

    def token(self, target):
        response = self.client.get(target)
        match = re.search(rb'name="csrf_token"[^>]*value="([^"]+)"', response.data)
        self.assertIsNotNone(match, target)
        return match[1].decode()

    def post(self, target, data=None, form=None):
        payload = {**(data or {}), "csrf_token": self.token(form or target)}
        return self.client.post(target, data=payload)

    def login(self):
        password = secrets.token_urlsafe(24)
        result = app.test_cli_runner().invoke(args=["create-admin", "demo-admin"],
                                              input=f"{password}\n{password}\n")
        self.assertEqual(result.exit_code, 0, result.output)
        response = self.post("/admin/login", {"username": "demo-admin", "password": password})
        self.assertEqual(response.status_code, 303)

    def enquiry(self, **kwargs):
        fields = {"name": "Fictional Enquirer", "email": "demo@example.com", "phone_code": "+44",
                  "phone": "07700 900123", "country": "United Kingdom", "company": "Demo Company",
                  "message": "Synthetic request about the workflow."}
        return self.post("/contact", {**fields, **kwargs})

    def review(self, **kwargs):
        fields = {"name": "Fictional Reviewer", "email": "private@example.com", "rating": "5",
                  "content": "Synthetic review for moderation."}
        return self.post("/reviews", {**fields, **kwargs})

    def test_all_public_pages_render(self):
        for url in ("/", "/about", "/services", "/portfolio", "/reviews", "/blog", "/gallery",
                    "/contact", "/admin/login", "/search", "/privacy"):
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_every_content_route_is_distinct(self):
        for group, entries in CATALOG.items():
            for entry in entries:
                with self.subTest(slug=entry.slug):
                    response = self.client.get(f"/{group}/{entry.slug}")
                    self.assertEqual(response.status_code, 200)
                    self.assertIn(entry.title, unescape(response.get_data(as_text=True)))
                    self.assertIn(entry.sections[0][1], unescape(response.get_data(as_text=True)))
            self.assertEqual(self.client.get(f"/{group}/not-listed").status_code, 404)

    def test_gallery_points_to_real_projects_and_events(self):
        gallery = self.client.get("/gallery")
        for group in ("events", "portfolio"):
            for entry in CATALOG[group]:
                self.assertIn(f'href="/{group}/{entry.slug}"'.encode(), gallery.data)

    def test_legacy_routes_redirect_to_canonical_pages(self):
        for group in ("services", "portfolio", "blog"):
            response = self.client.get(f"/{group}/details")
            self.assertEqual(response.status_code, 301)
            self.assertEqual(response.location, f"/{group}/{CATALOG[group][0].slug}")
        self.assertEqual(self.client.get("/projects/ai-workflow-automation").status_code, 301)

    def test_search_and_empty_results(self):
        response = self.client.get("/search?q=automation")
        self.assertIn(b"AI Workflow Automation", response.data)
        self.assertIn(b"/portfolio/approval-workspace", response.data)
        self.assertIn(b"Try", self.client.get("/search").data)
        self.assertIn(b"No published results", self.client.get("/search?q=unmatchedterm").data)
        response = self.client.get("/search?q=%3Cpersonal%3E")
        self.assertNotIn(b"<personal>", response.data)

    def test_filters_pagination_and_related_content(self):
        filtered = self.client.get("/portfolio?category=Analytics").data.split(b'<main', 1)[1].split(b'</main>', 1)[0]
        self.assertIn(b'href="/portfolio/operations-pulse"', filtered)
        self.assertNotIn(b'href="/portfolio/approval-workspace"', filtered)
        self.assertIn(b"No matching results", self.client.get("/portfolio?category=missing").data)
        first = self.client.get("/blog")
        second = self.client.get("/blog?page=2")
        self.assertIn(b"Page 1 of 3", first.data)
        self.assertIn(b"Page 2 of 3", second.data)
        self.assertIn(b"/services/analytics-insights", self.client.get("/portfolio/operations-pulse").data)
        related = self.client.get("/blog/design-a-trustworthy-assistant")
        self.assertIn(b"Related articles", related.data)

    def test_images_are_available_and_unique_across_content(self):
        images = [item.asset for entries in CATALOG.values() for item in entries]
        self.assertEqual(len(images), len(set(images)))
        for image in images:
            with self.subTest(image=image):
                self.assertTrue((Path(app.static_folder) / image).is_file())
                self.assertNotIn("placeholder", image)

    def test_approved_photo_derivatives_and_service_fallback_links(self):
        photos = (ATRIUM_WIDE, ATRIUM_COMPACT, OFFICE, WORKPLACE, *SERVICE_PHOTOS.values())
        for photo in photos:
            self.assertTrue(photo.alt)
            for width in photo.widths:
                response = self.client.get(f"/static/images/editorial/{photo.name}-{width}.webp")
                with response:
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.mimetype, "image/webp")
        for route in ("/", "/services"):
            page = self.client.get(route).data.split(b'<main', 1)[1].split(b'</main>', 1)[0]
            for entry in CATALOG["services"]:
                self.assertIn(f'href="/services/{entry.slug}"'.encode(), page)
            self.assertIn(b'class="service-option"', page)
            self.assertNotIn(b'images/workflow-sculpture.webp', page)

    def test_search_overlay_fragment_groups_public_results_only(self):
        result = self.client.get("/search?q=automation&view=overlay").data
        self.assertIn(b"<h3>Solutions</h3>", result)
        self.assertIn(b"Open full results", result)
        self.assertNotIn(b"<html", result)
        self.assertNotIn(b"/admin/", result)
        self.assertNotIn(b"<private>", self.client.get("/search?q=%3Cprivate%3E&view=overlay").data)

    def test_review_summary_counts_only_approved_records(self):
        with app.app_context():
            db.session.add_all([
                Review(name="Approved fixture", rating=3, content="Published", approved=True),
                Review(name="Pending fixture", rating=5, content="Private"),
            ])
            db.session.commit()
        page = self.client.get("/reviews").data
        self.assertIn(b"3.0 <span>out of 5", page)
        self.assertIn(b"1 approved review", page)
        self.assertNotIn(b"Pending fixture", page)

    def test_contact_persists_synthetic_inquiry(self):
        response = self.enquiry()
        self.assertEqual(response.status_code, 303)
        self.assertEqual(response.location, "/contact")
        self.assertIn(b"enquiry was saved", self.client.get(response.location).data)
        with app.app_context():
            item = Inquiry.query.one()
            self.assertEqual(item.phone, "+447700900123")
            self.assertEqual(item.country, "United Kingdom")
            self.assertEqual(item.status, "new")

    def test_invalid_contact_data_is_rejected(self):
        self.assertEqual(self.enquiry(email="wrong").status_code, 422)
        self.assertEqual(self.enquiry(phone_code="+95").status_code, 422)
        self.assertEqual(self.enquiry(phone="123").status_code, 422)
        with app.app_context():
            self.assertEqual(Inquiry.query.count(), 0)

    def test_review_stays_private_until_moderated(self):
        response = self.review()
        self.assertEqual(response.status_code, 303)
        page = self.client.get("/reviews")
        self.assertIn(b"pending moderation", page.data)
        self.assertNotIn(b"Synthetic review for moderation", page.data)
        with app.app_context():
            self.assertFalse(Review.query.one().approved)

    def test_review_rating_and_email_are_required(self):
        for fields in ({"rating": "0"}, {"rating": ""}, {"email": ""}):
            self.assertEqual(self.review(**fields).status_code, 422)
        with app.app_context():
            self.assertEqual(Review.query.count(), 0)

    def test_admin_login_moderation_and_logout(self):
        self.review()
        with app.app_context():
            review_id = Review.query.one().id
        self.assertEqual(self.client.get("/admin/dashboard").status_code, 302)
        self.login()
        form = f"/admin/reviews/{review_id}"
        for action, expected in ((f"/admin/approve_review/{review_id}", True),
                                 (form + "/unpublish", False),
                                 (f"/admin/approve_review/{review_id}", True),
                                 (form + "/reject", False)):
            self.assertEqual(self.post(action, form=form).status_code, 303)
            public = self.client.get("/reviews").data
            self.assertEqual(b"Synthetic review for moderation" in public, expected)
            self.assertNotIn(b"private@example.com", public)
        self.assertIn(b"Fictional Reviewer", self.client.get("/admin/reviews?status=rejected").data)
        self.assertEqual(self.post("/admin/logout", form="/admin/dashboard").status_code, 303)
        self.assertEqual(self.client.get("/admin/dashboard").status_code, 302)

    def test_admin_can_search_and_delete_inquiries(self):
        self.enquiry(name="Searchable example")
        self.enquiry(name="Irrelevant example")
        self.login()
        with app.app_context():
            item_id = Inquiry.query.filter_by(name="Searchable example").one().id
        page = self.client.get("/admin/dashboard?search=Searchable").data
        self.assertIn(b"Searchable example", page)
        self.assertNotIn(b"Irrelevant example", page)
        self.assertEqual(self.client.get(f"/admin/delete_inquiry/{item_id}").status_code, 405)
        self.assertEqual(self.post(f"/admin/delete_inquiry/{item_id}", form="/admin/dashboard").status_code, 400)
        self.assertEqual(self.post(f"/admin/delete_inquiry/{item_id}", {"confirm": "yes"}, form="/admin/dashboard").status_code, 303)
        with app.app_context():
            self.assertIsNone(db.session.get(Inquiry, item_id))

    def test_enquiry_date_pagination_and_status(self):
        with app.app_context():
            from datetime import datetime
            db.session.add_all([Inquiry(name=f"Example {i}", email="example@example.com", message="Synthetic request",
                                        created_at=datetime(2025, 3, 2)) for i in range(1, 7)])
            db.session.commit()
        self.login()
        page = self.client.get("/admin/dashboard?date=2025-03-02&page=2").data
        self.assertIn(b"Page 2 of 2", page)
        self.assertIn(b"Example 1", page)
        self.assertIn(b"No enquiries matched", self.client.get("/admin/dashboard?date=2025-03-01").data)
        self.assertEqual(self.post("/admin/enquiries/1/status", {"status": "fake"}, form="/admin/enquiries/1").status_code, 400)
        self.assertEqual(self.post("/admin/enquiries/1/status", {"status": "resolved"}, form="/admin/enquiries/1").status_code, 303)
        with app.app_context():
            self.assertEqual(db.session.get(Inquiry, 1).status, "resolved")
        self.assertIn(b"Example 1", self.client.get("/admin/dashboard?status=resolved").data)

    def test_review_delete_requires_confirmation_and_csrf(self):
        self.review()
        self.login()
        self.assertEqual(self.client.post("/admin/delete_review/1", data={"confirm": "yes"}).status_code, 400)
        self.assertEqual(self.post("/admin/delete_review/1", form="/admin/reviews/1").status_code, 400)
        self.assertEqual(self.post("/admin/delete_review/1", {"confirm": "yes"}, form="/admin/reviews/1").status_code, 303)
        with app.app_context():
            self.assertEqual(Review.query.count(), 0)

    def test_form_without_csrf_token_is_rejected(self):
        self.assertEqual(self.client.post("/contact", data={"name": "Synthetic"}).status_code, 400)

    def test_private_routes_are_protected(self):
        for route in ("/admin/dashboard", "/admin/reviews", "/admin/enquiries/1", "/admin/reviews/1"):
            self.assertEqual(self.client.get(route).location, "/admin/login")
        self.assertEqual(self.post("/admin/delete_inquiry/1", {"confirm": "yes"}, form="/contact").location, "/admin/login")

    def test_throttling_and_generic_sign_in_errors(self):
        for attempt in range(8):
            response = self.post("/admin/login", {"username": "unknown", "password": "not-correct"})
            self.assertIn(b"Unable to sign in", response.data)
        self.assertEqual(self.post("/admin/login", {"username": "unknown", "password": "not-correct"}).status_code, 429)

    def test_headers_and_development_indexing(self):
        response = self.client.get("/admin/login")
        self.assertIn("no-store", response.headers["Cache-Control"])
        self.assertIn("frame-ancestors 'none'", response.headers["Content-Security-Policy"])
        self.assertIn("noindex", self.client.get("/").headers["X-Robots-Tag"])
        self.assertIn(b"Disallow: /", self.client.get("/robots.txt").data)
        self.assertEqual(self.client.get("/sitemap.xml").status_code, 404)

    def test_constraints_and_idempotent_fixtures(self):
        runner = app.test_cli_runner()
        for _ in range(2):
            result = runner.invoke(args=["seed-demo"])
            self.assertEqual(result.exit_code, 0, result.output)
        with app.app_context():
            self.assertEqual(Inquiry.query.count(), 1)
            self.assertEqual(Review.query.count(), 2)
            db.session.add(Review(name="Bad rating", rating=7, content="Bad rating"))
            with self.assertRaises(DBAPIError) as failure:
                db.session.commit()
            db.session.rollback()
            self.assertIn("ck_review_rating", str(failure.exception.orig))

    def test_error_pages(self):
        self.assertIn(b"find that page", self.client.get("/missing-test-page").data)
        with patch("app.render_template", side_effect=lambda template, **values:
                   "Something went wrong" if template == "error.html" else 1 / 0):
            with self.assertLogs(app.logger, level="ERROR"):
                failed = self.client.get("/about")
        self.assertEqual(failed.status_code, 500)

    def test_production_configuration_behind_trusted_https_proxy(self):
        env = {**os.environ, "APP_MODE": "production", "FLASK_SECRET_KEY": secrets.token_hex(32),
               "TRUST_PROXY": "1", "PUBLIC_BASE_URL": "https://example.test", "DATABASE_URL": "sqlite:///:memory:"}
        code = """
from app import app, db
with app.app_context():
    db.create_all()
client = app.test_client()
landing = client.get('/', headers={'X-Forwarded-Proto': 'https'})
assert landing.status_code == 200
assert 'Strict-Transport-Security' in landing.headers
assert 'X-Robots-Tag' not in landing.headers
assert b'https://example.test/static/images/editorial/p03-wide-1600.webp' in landing.data
assert b'https://example.test/services/virtual-assistants' in client.get('/sitemap.xml').data
assert b'/admin' not in client.get('/sitemap.xml').data
assert 'Secure' in client.get('/admin/login').headers['Set-Cookie']
"""
        subprocess.run([sys.executable, "-c", code], env=env, check=True, capture_output=True)


class MigrationTests(unittest.TestCase):
    def test_existing_sqlite_records_survive_repeated_upgrade(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "legacy.db"
            with sqlite3.connect(path) as db_old:
                db_old.executescript("""
                    CREATE TABLE inquiry (id INTEGER PRIMARY KEY, created_at DATETIME, message TEXT);
                    CREATE TABLE review (id INTEGER PRIMARY KEY, created_at DATETIME, approved BOOLEAN);
                    INSERT INTO inquiry (message) VALUES ('Original record');
                    INSERT INTO review (approved) VALUES (1);
                """)
            env = {**os.environ, "DATABASE_URL": "sqlite:///" + str(path)}
            for _ in range(2):
                subprocess.run([sys.executable, "-m", "flask", "--app", "app", "upgrade-db"],
                               env=env, check=True, capture_output=True)
            with sqlite3.connect(path) as db_new:
                self.assertEqual(db_new.execute("SELECT message,status FROM inquiry").fetchall(),
                                 [("Original record", "new")])
                self.assertEqual(db_new.execute("SELECT approved,rejected,email FROM review").fetchall(), [(1, 0, None)])
            self.assertEqual(len(list(path.parent.glob("*.bak"))), 1)


if __name__ == "__main__":
    unittest.main()
