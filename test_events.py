import unittest
from datetime import datetime
from flask import Flask
from werkzeug.exceptions import Forbidden
from models.calendar_view import build_calendar
from models.feedback import add_feedback
from controllers.event_controller import manager_id

class TestEvents(unittest.TestCase):
    def test_calendar(self):
        events = [
            {
                "title": "Python Workshop",
                "start_date": datetime(2026, 12, 20)
            }
        ]

        weeks = build_calendar(2026, 12, events)

        for week in weeks:
            for day in week:
                if day["day"] == 20:
                    self.assertEqual(len(day["events"]), 1)

    def test_invalid_rating(self):
        result = add_feedback(1, 1, 6, "Good event")
        self.assertFalse(result)

    def test_manager_permission(self):
        app = Flask(__name__)
        app.secret_key = "testing-only"

        with app.test_request_context():
            with self.assertRaises(Forbidden):
                manager_id()
if __name__ == "__main__":
    unittest.main()