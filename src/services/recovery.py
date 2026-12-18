import hashlib
import os
import smtplib
import ssl
from email.message import EmailMessage
from itsdangerous import URLSafeTimedSerializer, BadSignature
from werkzeug.security import generate_password_hash


def send_mail(address, subject, body):
    message = EmailMessage()
    message["From"] = os.environ["CAMPUS_MAIL_USER"]
    message["To"] = address
    message["Subject"] = subject
    message.set_content(body)
    with smtplib.SMTP_SSL(os.environ["CAMPUS_MAIL_HOST"], int(os.getenv("CAMPUS_MAIL_PORT","465")),
                          context=ssl.create_default_context(), timeout=10) as smtp:
        smtp.login(message["From"], os.environ["CAMPUS_MAIL_PASSWORD"])
        smtp.send_message(message)


def fingerprint(user):
    return hashlib.sha256(user["password_hash"].encode()).hexdigest()


class Recovery:
    def __init__(self, repository, secret):
        self.repository = repository
        self.signer = URLSafeTimedSerializer(secret, salt="account-recovery")

    def request_link(self, email, base, deliver):
        user = self.repository.get_user_by_email(email.strip().lower())
        if user:
            token = self.signer.dumps([user["email"], fingerprint(user)])
            deliver(user["email"], "Campus Hub password reset",
                    "Reset your password within 15 minutes: " + base.rstrip("/") + "/reset/" + token)

    def reset(self, token, password):
        try:
            email, previous = self.signer.loads(token, max_age=900)
        except BadSignature:
            return False
        user = self.repository.get_user_by_email(email)
        if not user or previous != fingerprint(user) or not password.strip():
            return False
        return self.repository.replace_password(user["id"], user["password_hash"],
                                                generate_password_hash(password))
