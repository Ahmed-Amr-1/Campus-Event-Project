from services.auth_service import AuthService

class FakeUsers:
    def __init__(self):
        self.users = {}

    def get_user_by_email(self, email):
        return self.users.get(email)

    def create_user(self, name, email, password):
        assert email not in self.users
        self.users[email] = name
        return True

def test_registration():
    users = FakeUsers()
    service = AuthService(users)
    assert service.register(" Ahmed ", " A@ZEWAILCITY.EDU.EG ", "demo") is None
    assert users.users == {"a@zewailcity.edu.eg": "Ahmed"}

def test_invalid_email():
    service = AuthService(None)
    for email in ["a@gmail.com", "@zewailcity.edu.eg", "a@b@zewailcity.edu.eg", "a@zewailcity.edu.eg.example"]:
        assert service.register("Ahmed", email, "demo") == "Use your university email"

def test_duplicate():
    users = FakeUsers()
    users.users["a@zewailcity.edu.eg"] = "Ahmed"
    assert AuthService(users).register("Ali", "a@zewailcity.edu.eg", "demo") == "Email already exists"
