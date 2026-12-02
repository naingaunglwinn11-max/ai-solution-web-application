"""Smoke tests for recovered Flask routes using in-memory SQLite."""
import os
import re
import unittest
from unittest.mock import patch

with patch.dict(os.environ, {"DATABASE_URL": "sqlite:///:memory:"}):
    from app import Admin, Inquiry, Review, app, db


class RecoveredAppTests(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()
        with app.app_context():
            db.create_all()

    def tearDown(self):
        with app.app_context():
            db.session.remove()
            db.drop_all()

    def form_token(self, page):
        response = self.client.get(page)
        self.assertEqual(response.status_code, 200)
        match = re.search(rb'name="csrf_token"[^>]*value="([^"]+)"', response.data)
        self.assertIsNotNone(match)
        return match[1].decode()

    def test_all_public_pages_render(self):
        for page in ("/", "/about", "/services", "/services/details", "/portfolio",
                     "/portfolio/details", "/reviews", "/blog", "/blog/details",
                     "/gallery", "/contact", "/admin/login"):
            with self.subTest(page=page):
                self.assertEqual(self.client.get(page).status_code, 200)

    def test_contact_persists_synthetic_inquiry(self):
        response = self.client.post("/contact", data={
            "csrf_token": self.form_token("/contact"), "name": "Training Example",
            "email": "training-user@example.com", "phone_code": "+44",
            "phone": "7700900123", "country": "United Kingdom",
            "company": "Fictional Company", "message": "Synthetic contact test",
        })
        self.assertEqual(response.status_code, 302)
        with app.app_context():
            self.assertEqual(Inquiry.query.one().message, "Synthetic contact test")

    def test_review_stays_private_until_moderated(self):
        response = self.client.post("/reviews", data={
            "csrf_token": self.form_token("/reviews"), "name": "Demo reviewer",
            "rating": "5", "content": "Synthetic pending review",
        })
        self.assertEqual(response.status_code, 302)
        self.assertNotIn(b"Synthetic pending review", self.client.get("/reviews").data)
        with app.app_context():
            self.assertFalse(Review.query.one().approved)

    def test_admin_login_moderation_and_logout(self):
        runner = app.test_cli_runner()
        result = runner.invoke(args=["create-admin", "demo-admin"],
                               input="A-long-test-password\nA-long-test-password\n")
        self.assertEqual(result.exit_code, 0, result.output)
        with app.app_context():
            db.session.add(Review(name="Demo reviewer", rating=5, content="Demo approval"))
            db.session.commit()
            review_id = Review.query.one().id
            self.assertTrue(Admin.query.one().check_password("A-long-test-password"))
        self.assertEqual(self.client.get("/admin/dashboard").status_code, 302)
        response = self.client.post("/admin/login", data={
            "csrf_token": self.form_token("/admin/login"), "username": "demo-admin",
            "password": "A-long-test-password",
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.post(
            f"/admin/approve_review/{review_id}",
            data={"csrf_token": self.form_token("/admin/dashboard")},
        ).status_code, 302)
        self.assertIn(b"Demo approval", self.client.get("/reviews").data)
        self.assertEqual(self.client.post(
            f"/admin/delete_review/{review_id}",
            data={"csrf_token": self.form_token("/admin/dashboard")},
        ).status_code, 302)
        self.assertNotIn(b"Demo approval", self.client.get("/reviews").data)
        self.assertEqual(self.client.post("/admin/logout", data={
            "csrf_token": self.form_token("/admin/dashboard"),
        }).status_code, 302)
        self.assertEqual(self.client.get("/admin/dashboard").status_code, 302)

    def test_admin_can_search_and_delete_inquiries(self):
        with app.app_context():
            admin = Admin(username="demo-admin")
            admin.set_password("A-long-test-password")
            db.session.add_all([
                admin,
                Inquiry(name="Filter Example", email="filter@example.com", message="One"),
                Inquiry(name="Other Example", email="other@example.com", message="Two"),
            ])
            db.session.commit()
            inquiry_id = Inquiry.query.filter_by(name="Filter Example").one().id

        response = self.client.post("/admin/login", data={
            "csrf_token": self.form_token("/admin/login"), "username": "demo-admin",
            "password": "A-long-test-password",
        })
        self.assertEqual(response.status_code, 302)
        page = self.client.get("/admin/dashboard?search=Filter")
        self.assertEqual(page.status_code, 200)
        self.assertIn(b"Filter Example", page.data)
        self.assertNotIn(b"Other Example", page.data)
        self.assertEqual(self.client.post(
            f"/admin/delete_inquiry/{inquiry_id}",
            data={"csrf_token": self.form_token("/admin/dashboard")},
        ).status_code, 302)
        with app.app_context():
            self.assertEqual(Inquiry.query.one().name, "Other Example")

    def test_form_without_csrf_token_is_rejected(self):
        self.assertEqual(self.client.post("/contact", data={"name": "Demo"}).status_code, 400)


if __name__ == "__main__":
    unittest.main()
