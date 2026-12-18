from datetime import datetime, timedelta
from unittest import TestCase
from unittest.mock import Mock, patch

from app import create_app
from repositories.account_repository import AccountRepository
from services.account_service import AccountService
from test_accounts import MemoryUsers


class NotificationRules(TestCase):
    def setUp(self):
        self.repo = Mock()
        self.service = AccountService(self.repo)
        self.event = dict(title="Robotics", registered=True, following=False,
                          status="Approved", start_date=datetime.now() + timedelta(days=1))

    def test_unknown_mode_does_not_write(self):
        self.assertFalse(self.service.preferences(7, "unknown"))
        self.repo.set_mode.assert_not_called()

    def test_valid_setting_targets_current_user(self):
        self.assertTrue(self.service.preferences(7, "registered"))
        self.repo.set_mode.assert_called_once_with(7, "registered")

    def test_registration_without_club_membership(self):
        self.repo.updates.return_value = [self.event]
        self.assertEqual(self.service.notifications(7, "clubs"), [])
        self.assertIn("Robotics", self.service.notifications(7, "registered")[0])

    def test_registered_cancellation_overrides_club_filter(self):
        self.repo.updates.return_value = [dict(self.event, status="Cancelled")]
        self.assertEqual(self.service.notifications(7, "clubs"), ["Cancelled: Robotics"])

    def test_cancelled_club_event_without_registration_is_hidden(self):
        self.repo.updates.return_value = [
            dict(self.event, status="Canceled", registered=False, following=True)]
        self.assertEqual(self.service.notifications(7, "all"), [])

    def test_only_approved_upcoming_events_are_shown(self):
        self.repo.updates.return_value = [
            dict(self.event, status="Pending"), dict(self.event, start_date=None),
            dict(self.event, start_date=datetime.now() - timedelta(days=1))]
        self.assertEqual(self.service.notifications(7, "all"), [])


class PreferenceRoutes(TestCase):
    def setUp(self):
        self.repo = MemoryUsers()
        self.repo.user["notice_mode"] = "clubs"
        app = create_app("testing")
        app.config["TEST_USERS"] = self.repo
        self.client = app.test_client()
        self.client.get("/login")
        with self.client.session_transaction() as session:
            self.token = session["form_token"]

    def sign_in(self):
        with self.client.session_transaction() as session:
            session["user_id"] = self.repo.user["id"]

    def test_guest_cannot_save(self):
        response = self.client.post("/preferences", data=dict(form_token=self.token, mode="all"))
        self.assertEqual(response.status_code, 403)
        self.assertEqual(self.repo.user["notice_mode"], "clubs")

    def test_form_token_required(self):
        self.sign_in()
        response = self.client.post("/preferences", data=dict(mode="all"))
        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.repo.user["notice_mode"], "clubs")

    def test_invalid_preference_keeps_old_value(self):
        self.sign_in()
        response = self.client.post("/preferences", data=dict(form_token=self.token, mode="bad"))
        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.repo.user["notice_mode"], "clubs")

    def test_saved_mode_survives_refresh(self):
        self.sign_in()
        self.repo.following = True
        self.assertIn(b"AI workshop", self.client.get("/profile").data)
        response = self.client.post("/preferences", data=dict(form_token=self.token, mode="registered"))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.location, "/profile")
        self.assertEqual(self.repo.user["notice_mode"], "registered")
        self.assertNotIn(b"AI workshop", self.client.get("/profile").data)


class PreferenceStorage(TestCase):
    @patch("repositories.account_repository.get_connection")
    def test_save_commits_and_closes(self, connect):
        db = connect.return_value
        cursor = db.cursor.return_value.__enter__.return_value
        AccountRepository().set_mode(7, "clubs")
        sql, params = cursor.execute.call_args.args
        self.assertIn("WHERE id=%s", sql)
        self.assertEqual(params, ("clubs", 7))
        db.commit.assert_called_once()
        db.close.assert_called_once()

    @patch("repositories.account_repository.get_connection")
    def test_failed_save_closes_without_commit(self, connect):
        db = connect.return_value
        db.cursor.return_value.__enter__.return_value.execute.side_effect = RuntimeError
        with self.assertRaises(RuntimeError):
            AccountRepository().set_mode(7, "all")
        db.commit.assert_not_called()
        db.close.assert_called_once()
