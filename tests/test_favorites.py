import unittest
from unittest.mock import patch
from flask import Flask
from controllers.event_controller import event_bp

class TestFavorites(unittest.TestCase):
    def test_add_favorite(self):
        app = Flask(__name__)
        app.secret_key = "testing-only"
        app.register_blueprint(event_bp)
        
        client = app.test_client()
        with client.session_transaction() as session:
            session["user_id"] = 1
            session["event_token"] = "test-token"

        with patch("controllers.event_controller.is_student",
                   return_value=True):
            with patch("controllers.event_controller.add_favorite") as add:
                response = client.post(
                    "/favorites/5/add",
                    data={"token": "test-token"}
                )

                self.assertEqual(response.status_code, 302)
                add.assert_called_once_with(1, 5)


if __name__ == "__main__":
    unittest.main()