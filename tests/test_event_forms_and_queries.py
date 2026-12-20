from datetime import datetime, timedelta
from unittest import TestCase
from unittest.mock import patch

from app import create_app
from repositories import event_repository as events


class EventQueries(TestCase):
    def setUp(self):
        db = patch("repositories.event_repository.get_connection")
        self.connection = db.start().return_value
        self.addCleanup(db.stop)
        self.cursor = self.connection.cursor.return_value

    def test_search_filters_in_order(self):
        self.cursor.fetchall.return_value = [{"event_id": 4}]
        rows = events.get_events("Chess", "2030-01-01", "2030-02-01", "Sports")
        self.assertEqual(rows, [{"event_id": 4}])
        query, params = self.cursor.execute.call_args.args
        self.assertEqual(params, ("%Chess%", "2030-01-01", "2030-02-01", "Sports"))
        self.assertIn("ORDER BY start_date", query)
        self.connection.close.assert_called_once()

    def test_lists_use_current_user(self):
        for query in (events.get_manager_events, events.get_feedback_events,
                      events.get_favorite_events):
            with self.subTest(query=query.__name__):
                self.cursor.fetchall.return_value = []
                self.assertEqual(query(7), [])
                self.assertEqual(self.cursor.execute.call_args.args[1], (7,))

    def test_calendar_month(self):
        self.cursor.fetchall.return_value = [{"title": "Chess"}]
        self.assertEqual(events.get_calendar_events(2030, 2), [{"title": "Chess"}])
        self.assertEqual(self.cursor.execute.call_args.args[1], (2030, 2))

    def test_manager_access(self):
        self.cursor.fetchone.side_effect = [("student",), ("club_manager",), None]
        self.assertFalse(events.is_club_manager(7))
        self.assertTrue(events.is_club_manager(8))
        self.assertIsNone(events.get_user_role(99))

    def test_event_outside_manager_account(self):
        self.cursor.fetchone.return_value = None
        self.assertIsNone(events.get_owned_event(4, 7))
        self.assertEqual(self.cursor.execute.call_args.args[1], (4, 7))
        self.cursor.rowcount = 0
        self.assertFalse(events.cancel_owned_event(4, 7))
        self.assertEqual(self.cursor.execute.call_args.args[1], (4, 7))

    def test_update_checks_capacity_for_same_event(self):
        start = datetime(2030, 3, 2, 12)
        self.cursor.rowcount = 1
        self.assertTrue(events.update_owned_event(4, 7, "Chess", "Final", start, "Hall", 20))
        self.assertEqual(self.cursor.execute.call_args.args[1],
                         ("Chess", "Final", start, "Hall", 20, 4, 7, 20, 4))
        self.connection.commit.assert_called_once()

    def test_feedback_not_inserted(self):
        self.cursor.rowcount = 0
        self.assertFalse(events.insert_feedback(7, 4, 5, "Good"))
        self.assertEqual(self.cursor.execute.call_args.args[1], (5, "Good", 7, 4))

    def test_save_and_remove_favorite(self):
        events.add_favorite(7, 4)
        self.assertEqual(self.cursor.execute.call_args.args[1], (7, 4))
        events.remove_favorite(7, 4)
        query, params = self.cursor.execute.call_args.args
        self.assertIn("DELETE", query.upper())
        self.assertEqual(params, (7, 4))
        self.assertEqual(self.connection.commit.call_count, 2)


class EventForms(TestCase):
    def setUp(self):
        self.client = create_app("testing").test_client()
        with self.client.session_transaction() as session:
            session["user_id"] = 7
            session["event_token"] = "sample"

    def test_calendar_rejects_bad_month(self):
        self.assertEqual(self.client.get("/calendar?month=13").status_code, 400)

    @patch("controllers.event_controller.add_feedback")
    def test_feedback(self, save):
        data = dict(token="sample", event_id="4", rating="5", review=" Good ")
        response = self.client.post("/feedback", data=data)
        self.assertEqual(response.location, "/feedback")
        save.assert_called_once_with(7, 4, 5, "Good")

    @patch("controllers.event_controller.is_club_manager", return_value=False)
    def test_student_cannot_manage_events(self, manager):
        self.assertEqual(self.client.get("/manage-events").status_code, 403)

    @patch("controllers.event_controller.is_club_manager", return_value=True)
    @patch("controllers.event_controller.cancel_owned_event")
    def test_cancel_requires_token(self, cancel, manager):
        path = "/events/4/cancel"
        self.assertEqual(self.client.post(path).status_code, 400)
        cancel.assert_not_called()
        response = self.client.post(path, data={"token": "sample"})
        self.assertEqual(response.location, "/manage-events")
        cancel.assert_called_once_with(4, 7)

    @patch("controllers.event_controller.is_club_manager", return_value=True)
    @patch("controllers.event_controller.get_owned_event", return_value={"event_id": 4})
    @patch("controllers.event_controller.update_owned_event")
    def test_edit_capacity(self, update, find, manager):
        start = datetime.now() + timedelta(days=1)
        data = dict(token="sample", title="Chess", description="Final",
                    location="Hall", capacity="0", start_date=start.isoformat())
        path = "/events/4/edit"
        self.assertEqual(self.client.post(path, data=data).status_code, 400)
        update.assert_not_called()
        data["capacity"] = "20"
        self.assertEqual(self.client.post(path, data=data).location, "/manage-events")
        update.assert_called_once_with(4, 7, "Chess", "Final", start, "Hall", 20)
