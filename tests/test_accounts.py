from datetime import datetime, timedelta
from unittest import TestCase
from flask import Flask
from werkzeug.security import generate_password_hash
from services.account_service import AccountService
from services.recovery import Recovery
from controllers import auth_controller as auth


class MemoryUsers:
    def __init__(self):
        self.user = dict(id=1, name="Ahmed", major="", email="a@zewailcity.edu.eg",
                         role="student", password_hash=generate_password_hash("sample"))
        self.following = False

    def get_user_by_email(self, email):
        if email == self.user["email"]:
            return self.user

    def profile(self, uid):
        return self.user

    def clubs(self, uid):
        return [dict(id=2, name="AI", following=self.following)]

    def follow(self, uid, cid, enabled):
        self.following = enabled

    def edit(self, uid, name, major, photo, mime):
        self.user.update(name=name, major=major)

    def set_mode(self, uid, mode):
        self.user["notice_mode"] = mode

    def updates(self, uid):
        return [dict(registered=False, following=True, status="Approved", title="AI workshop",
                     start_date=datetime.now()+timedelta(days=1))] if self.following else []

    def replace_password(self, uid, old, new):
        self.user["password_hash"] = new
        return True


class Accounts(TestCase):
    def setUp(self):
        self.repo = MemoryUsers()
        self.service = AccountService(self.repo)

    def test_password(self):
        self.assertIsNone(self.service.login(self.repo.user["email"], "wrong"))
        self.assertEqual(self.service.login(self.repo.user["email"], "sample"), 1)

    def test_reset_once(self):
        outbox = []
        service = Recovery(self.repo, "test-only")
        def collect_email(address, subject, body):
            outbox.append(body)

        service.request_link(self.repo.user["email"], "https://example.org", collect_email)
        token = outbox[0].split("/reset/")[1]
        self.assertFalse(service.reset(token+"bad", "new"))
        self.assertTrue(service.reset(token, "new"))
        self.assertFalse(service.reset(token, "again"))
        self.assertEqual(self.service.login(self.repo.user["email"], "new"), 1)

    def test_edit_validation(self):
        self.assertTrue(self.service.edit(1, "", "CS", None))
        self.assertTrue(self.service.edit(1, "Ahmed", "CS", b"bad"))
        self.assertIsNone(self.service.edit(1, "Ahmed", "CS", None))
        self.assertEqual(self.repo.user["major"], "CS")

    def test_subscription(self):
        self.assertFalse(self.service.subscribe(self.repo.user, 99, "follow"))
        self.assertTrue(self.service.subscribe(self.repo.user, 2, "follow"))
        self.assertIn("AI workshop", self.service.notifications(1)[0])
        self.service.subscribe(self.repo.user, 2, "unfollow")
        self.assertEqual(self.service.notifications(1), [])

    def test_http(self):
        from app import create_app
        app = create_app("testing")
        app.config["TEST_USERS"] = self.repo
        client = app.test_client()
        for path in ("/login","/register","/forgot"):
            self.assertEqual(client.get(path).status_code,200)
        self.assertEqual(client.post("/login").status_code,400)
        def post(path, **fields):
            with client.session_transaction() as session:
                fields["form_token"] = session["form_token"]
            return client.post(path,data=fields,follow_redirects=True)
        self.assertIn(b"Edit profile",post("/login",email=self.repo.user["email"],password="sample").data)
        self.assertEqual(client.get("/profile/edit").status_code,200)
        self.assertIn(b"CSAI",post("/profile/edit",name="Ahmed",major="CSAI").data)
        self.assertIn(b"AI workshop",post("/clubs/2/subscription",action="follow").data)
        self.assertNotIn(b"AI workshop",post("/preferences",mode="registered").data)
        self.assertIn(b"AI workshop",post("/preferences",mode="clubs").data)
        self.assertNotIn(b"AI workshop",post("/clubs/2/subscription",action="unfollow").data)
        self.assertIn(b"Log in",post("/logout").data)
