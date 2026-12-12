# Ahmed

from flask import Blueprint, render_template, request, redirect, url_for, session
from repositories.user_repository import UserRepository
from werkzeug.security import check_password_hash


auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        repository = UserRepository()
        user = repository.get_user_by_email(email)

        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            return redirect(url_for("auth.profile"))

        return "Invalid email or password", 401

    return render_template("login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            return "Please fill all fields", 400

        repository = UserRepository()
        success = repository.create_user(name, email, password)

        if success:
            return redirect(url_for("auth.login"))

        return "Email already exists", 409

    return render_template("register.html")

@auth_bp.route("/profile")
def profile():
    user_id = session.get("user_id")

    if user_id is None:
        return redirect(url_for("auth.login"))

    repository = UserRepository()
    user = repository.get_user_by_id(user_id)

    if user is None:
        session.clear()
        return redirect(url_for("auth.login"))

    return render_template("profile.html", user=user)


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("auth.login"))


@auth_bp.route("/profile/edit", methods=["GET", "POST"])
def edit_profile():
    user_id = session.get("user_id")

    if user_id is None:
        return redirect(url_for("auth.login"))

    repository = UserRepository()
    user = repository.get_user_by_id(user_id)

    if user is None:
        session.clear()
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        new_name = request.form.get("name", "").strip()

        if not new_name or len(new_name) > 100:
            return "Name must be between 1 and 100 characters", 400

        repository.update_user_name(user_id, new_name)

        return redirect(url_for("auth.profile"))

    return render_template("edit_profile.html", user=user)
