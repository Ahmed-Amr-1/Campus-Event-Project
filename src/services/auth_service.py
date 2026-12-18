class AuthService:
    def __init__(self, repository):
        self.repository = repository

    def register(self, name, email, password):
        name = name.strip()
        email = email.strip().lower()
        if not name or not email or not password.strip():
            return "Please fill all fields"
        if len(name) > 100 or len(email) > 255:
            return "Name or email too long"
        if not self.valid_email(email):
            return "Use your university email"
        if self.repository.get_user_by_email(email):
            return "Email already exists"
        # The unique constraint also handles simultaneous sign-ups.
        if not self.repository.create_user(name, email, password):
            return "Email already exists"
        return None


    def valid_email(self, email):
        parts = email.split("@")
        if len(parts) != 2:
            return False
        if not parts[0] or parts[1] != "zewailcity.edu.eg":
            return False
        for character in parts[0]:
            if character.isspace():
                return False
        return True
