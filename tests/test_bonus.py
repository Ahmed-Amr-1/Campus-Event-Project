from unittest import TestCase
from app import create_app
from services.notification_strategy import select_strategy


class Bonus(TestCase):
    def test_preferences(self):
        event = dict(registered=False,following=True)
        self.assertTrue(select_strategy("all").include(event))
        self.assertFalse(select_strategy("registered").include(event))
        self.assertTrue(select_strategy("clubs").include(event))

    def test_factory(self):
        app = create_app("testing")
        self.assertEqual(app.config["DB_NAME"],"campus_hub_test")
        self.assertIsNot(app,create_app("testing"))
        self.assertEqual(app.test_client().get("/login").status_code,200)
