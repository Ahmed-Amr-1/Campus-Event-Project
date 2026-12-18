from datetime import datetime
from werkzeug.security import check_password_hash
from services.auth_service import AuthService


class AccountService(AuthService):
    def login(self, email, password):
        user = self.repository.get_user_by_email(email.strip().lower())
        if user and check_password_hash(user["password_hash"], password):
            return user["id"]

    def edit(self, uid, name, major, photo):
        name, major = name.strip(), major.strip()
        if not 1 <= len(name) <= 100 or len(major) > 100:
            return "Check name and major (100 characters maximum)."
        mime = None
        if photo:
            if len(photo) > 1048576:
                return "Photo exceeds 1 MB."
            if photo.startswith(b"\x89PNG\r\n\x1a\n"):
                mime = "image/png"
            elif photo.startswith(b"\xff\xd8\xff"):
                mime = "image/jpeg"
            else:
                return "Choose a PNG or JPEG photo."
        self.repository.edit(uid, name, major, photo or None, mime)

    def subscribe(self, user, cid, action):
        if user["role"] != "student" or action not in ("follow","unfollow"):
            return False
        for club in self.repository.clubs(user["id"]):
            if club["id"] == cid:
                enabled = action == "follow"
                if bool(club["following"]) != enabled:
                    self.repository.follow(user["id"], cid, enabled)
                return True
        return False

    def preferences(self, uid, mode):
        if mode not in ("all", "registered", "clubs"):
            return False
        self.repository.set_mode(uid, mode)
        return True

    def notifications(self, uid, mode="all"):
        from services.notification_strategy import select_strategy
        strategy = select_strategy(mode)
        messages = []
        now = datetime.now()
        for event in self.repository.updates(uid):
            status = event["status"].lower()
            start = event["start_date"]
            if event["registered"] and status in ("cancelled","canceled"):
                messages.append("Cancelled: " + event["title"])
            elif strategy.include(event) and status == "approved" and start and start > now:
                label = "Your upcoming event" if event["registered"] else "Club update"
                messages.append(f"{label}: {event['title']} — {start:%d %b %H:%M}")
        return messages
