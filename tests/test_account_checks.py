from unittest import TestCase
from unittest.mock import patch
from mysql.connector import IntegrityError
from werkzeug.security import check_password_hash
from app import create_app
from repositories.account_repository import AccountRepository
from repositories.user_repository import UserRepository
from test_accounts import MemoryUsers


@patch("repositories.user_repository.get_connection")
class UserStorage(TestCase):
    def test_student_registration_hashes_password(self, connect):
        db = connect.return_value
        self.assertTrue(UserRepository().create_user("A", "a@zewailcity.edu.eg", "example"))
        params = db.cursor.return_value.execute.call_args.args[1]
        self.assertEqual(params[3], "student")
        self.assertTrue(check_password_hash(params[2], "example"))
        db.commit.assert_called_once()
        db.close.assert_called_once()

    def test_duplicate_rollback(self, connect):
        db = connect.return_value
        db.cursor.return_value.execute.side_effect = IntegrityError(errno=1062)
        self.assertFalse(UserRepository().create_user("A", "a@zewailcity.edu.eg", "example"))
        db.rollback.assert_called_once()
        db.commit.assert_not_called()
        db.close.assert_called_once()

    def test_lookup_and_rename(self, connect):
        cursor = connect.return_value.cursor.return_value
        row = {"id": 7, "email": "a@zewailcity.edu.eg"}
        cursor.fetchone.return_value = row
        repo = UserRepository()
        self.assertEqual(repo.get_user_by_email(row["email"]), row)
        self.assertEqual(repo.get_user_by_id(7), row)
        self.assertEqual(cursor.execute.call_args.args[1], (7,))
        repo.update_user_name(7, "Ali")
        self.assertEqual(cursor.execute.call_args.args[1], ("Ali", 7))
        connect.return_value.commit.assert_called_once()


@patch("repositories.account_repository.get_connection")
class AccountStorage(TestCase):
    def test_profile_and_photo(self, connect):
        cursor = connect.return_value.cursor.return_value.__enter__.return_value
        cursor.fetchall.side_effect = [[], [{"id": 1}], [{"photo": b"abc"}]]
        repo = AccountRepository()
        self.assertIsNone(repo.profile(33))
        self.assertEqual(repo.profile(1)["id"], 1)
        self.assertEqual(repo.photo(1)["photo"], b"abc")

    def test_subscription_and_feed_use_current_user(self, connect):
        cursor = connect.return_value.cursor.return_value.__enter__.return_value
        repo = AccountRepository()
        repo.clubs(3)
        repo.follow(3, 9, True)
        repo.updates(3)
        repo.follow(3, 9, False)
        self.assertEqual([c.args[1] for c in cursor.execute.call_args_list],
                         [(3,), (3, 9), (3, 3), (3, 9)])
        self.assertEqual(connect.return_value.commit.call_count, 2)

    def test_stale_password_cannot_overwrite_new_password(self, connect):
        cursor = connect.return_value.cursor.return_value.__enter__.return_value
        cursor.rowcount = 0
        self.assertFalse(AccountRepository().replace_password(1, "old", "new"))
        self.assertEqual(cursor.execute.call_args.args[1], ("new", 1, "old"))


class AccountRoutes(TestCase):
    def setUp(self):
        app = create_app("testing")
        self.repo = MemoryUsers()
        app.config["TEST_USERS"] = self.repo
        self.client = app.test_client()
        self.client.get("/login")

    def post(self, url, **fields):
        with self.client.session_transaction() as session:
            fields["form_token"] = session["form_token"]
        return self.client.post(url, data=fields)

    def test_registration_and_bad_login(self):
        self.assertEqual(self.post("/register").status_code, 400)
        email = self.repo.user["email"]
        self.assertEqual(self.post("/register", name="A", email=email, password="abc").status_code, 409)
        self.assertEqual(self.post("/login", email=email, password="wrong").status_code, 401)

    def test_photo_privacy(self):
        self.assertEqual(self.client.get("/profile/photo").status_code, 403)
        with self.client.session_transaction() as session:
            session["user_id"] = 1
        self.repo.photo = lambda uid: {"photo": None}
        self.assertEqual(self.client.get("/profile/photo").status_code, 404)
        self.repo.photo = lambda uid: {"photo": b"xyz", "photo_type": "image/png"}
        result = self.client.get("/profile/photo")
        self.assertEqual(result.data, b"xyz")
        self.assertIn("no-store", result.headers["Cache-Control"])

    @patch.dict("os.environ", CAMPUS_PUBLIC_URL="https://example.org", CAMPUS_MAIL_USER="test",
                CAMPUS_MAIL_HOST="example.org", CAMPUS_MAIL_PASSWORD="test")
    @patch("controllers.auth_controller.send_mail")
    def test_password_link_is_single_use(self, mail):
        self.assertEqual(self.post("/forgot", email=self.repo.user["email"]).status_code, 200)
        token = mail.call_args.args[2].split("/reset/")[1].strip()
        path = "/reset/" + token
        self.assertEqual(self.client.get(path).status_code, 200)
        self.assertEqual(self.post(path, password="changed").status_code, 302)
        self.client.get(path)
        self.assertEqual(self.post(path, password="again").status_code, 400)

