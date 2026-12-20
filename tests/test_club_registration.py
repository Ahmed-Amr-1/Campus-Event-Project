
from unittest import TestCase
from unittest.mock import patch
from app import create_app


class TestRegistration(TestCase):
    def setUp(self):
        self.client = create_app("testing").test_client()
        db = patch("repositories.registration_repository.get_connection")
        self.connection = db.start().return_value
        self.addCleanup(db.stop)
        self.cursor = self.connection.cursor.return_value

    def login(self):
        with self.client.session_transaction() as session:
            session["user_id"] = 7

    def test_guest_cannot_register_or_cancel(self):
        for path in ("/register/4", "/cancel/4"):
            response = self.client.post(path)
            self.assertEqual(response.status_code, 302)
            self.assertIn("login", response.location)
        self.connection.cursor.assert_not_called()

    def test_missing_event(self):
        self.cursor.fetchone.return_value = None
        self.assertEqual(self.client.get("/events/4").status_code, 404)

    def test_last_seat(self):
        self.login()

        self.cursor.fetchone.side_effect = [(10,), None, (9,)]
        response = self.client.post("/register/4")
        self.assertEqual(response.location, "/events/4")
        self.assertIn("INSERT INTO registrations", self.cursor.execute.call_args.args[0])
        self.connection.commit.assert_called_once()

    def test_full_event(self):
        self.login()
        self.cursor.fetchone.side_effect = [(10,), None, (10,)]
        self.client.post("/register/4")
        self.connection.commit.assert_not_called()
        self.connection.rollback.assert_called_once()

    def test_duplicate_registration(self):
        self.login()
        self.cursor.fetchone.side_effect = [(10,), ("Active",)]
        self.client.post("/register/4")
        self.connection.commit.assert_not_called()
        with self.client.session_transaction() as session:
            self.assertIn("already registered", session["_flashes"][-1][1])

    def test_cancel_registration(self):
        self.login()
        self.cursor.rowcount = 1
        response = self.client.post("/cancel/4")
        self.assertEqual(response.location, "/events/4")
        self.assertIn("Cancelled", self.cursor.execute.call_args.args[0])
        self.connection.commit.assert_called_once()

    def test_cancel_without_registration(self):
        self.login()
        self.cursor.rowcount = 0
        self.client.post("/cancel/4")
        self.connection.rollback.assert_called_once()
        self.connection.commit.assert_not_called()


class TestClubEvents(TestCase):
    def setUp(self):
        self.client = create_app("testing").test_client()
        with self.client.session_transaction() as session:
            session["user_id"] = 7
        db = patch("repositories.club_event_repository.get_connection")
        self.connection = db.start().return_value
        self.addCleanup(db.stop)
        self.cursor = self.connection.cursor.return_value
        self.event = dict(club_id="2", title="Chess match", description="Round one",
                          event_date="2030-04-10", event_time="12:00",
                          location="Room 5", capacity="20")

    def test_new_club_needs_approval(self):
        self.client.post("/clubs/create", data=dict(name=" Chess ", description="Play chess"))
        values = self.cursor.execute.call_args.args[1]
        self.assertEqual(values, ("Chess", "Play chess", "", 7, "pending"))
        self.connection.commit.assert_called_once()

    def test_short_club_name(self):
        self.client.post("/clubs/create", data=dict(name="A", description="Chess"))
        self.connection.cursor.assert_not_called()

    def test_event_for_approved_club(self):
        self.cursor.fetchone.return_value = {"id": 2, "category": "Sports"}
        self.client.post("/events/create", data=self.event)
        self.assertIn("INSERT INTO events", self.cursor.execute.call_args.args[0])
        self.connection.commit.assert_called_once()

    def test_unapproved_club(self):
        self.cursor.fetchone.return_value = None
        self.client.post("/events/create", data=self.event)
        self.connection.commit.assert_not_called()
        with self.client.session_transaction() as session:
            self.assertIn("approved club", session["_flashes"][-1][1])

    def test_zero_capacity(self):
        self.event["capacity"] = "0"
        self.client.post("/events/create", data=self.event)
        self.connection.commit.assert_not_called()
        self.cursor.fetchone.assert_not_called()

    @patch("controllers.club_event_controller.UserRepository.get_user_by_id")
    def test_student_cannot_approve(self, find_user):
        find_user.return_value = {"role": "student"}
        for path in ("/admin/approvals", "/admin/club/2/approved", "/admin/event/4/approved"):
            response = self.client.get(path) 
            if path == "/admin/approvals" 
            else self.client.post(path)
            
            self.assertEqual(response.status_code, 403)
        self.connection.cursor.assert_not_called()

    @patch("controllers.club_event_controller.UserRepository.get_user_by_id")
    def test_admin_approves_club(self, find_user):
        find_user.return_value = {"role": "admin"}
        response = self.client.post("/admin/club/2/approved")
        self.assertEqual(response.location, "/admin/approvals")
        self.assertEqual(self.cursor.execute.call_args.args[1], ("approved", 2))
        self.connection.commit.assert_called_once()

    @patch("controllers.club_event_controller.UserRepository.get_user_by_id")
    def test_admin_rejects_event(self, find_user):
        find_user.return_value = {"role": "admin"}
        response = self.client.post("/admin/event/4/rejected")
        self.assertEqual(response.location, "/admin/approvals")
        self.assertEqual(self.cursor.execute.call_args.args[1], ("Rejected", 4))
        self.connection.commit.assert_called_once()

