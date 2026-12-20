import getpass
import app
from repositories.user_repository import UserRepository
from repositories.operations_repository import query


def setup():
    email = input("New administrator university email: ").strip().lower()
    if not email.endswith("@zewailcity.edu.eg") or email.count("@")!=1 or not email.split("@")[0]:
        raise SystemExit("Enter a university email.")
    password = getpass.getpass("New password (12+ characters): ")
    if len(password)<12 or password != getpass.getpass("Confirm: "):
        raise SystemExit("Password length or confirmation failed.")
    site = app.create_app() if hasattr(app,"create_app") else app.app
    with site.app_context():
        if not UserRepository().create_user("Admin",email,password):
            raise SystemExit("Address already registered. No role changes made.")
        query("UPDATE users SET role='admin' WHERE email=%s",(email,), True)
        print("Admin created.")


if __name__=="__main__":
    setup()
