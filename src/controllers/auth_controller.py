import os
import secrets
from flask import (Blueprint, abort, current_app, redirect, render_template, request,
                   session, url_for, Response)
from repositories.account_repository import AccountRepository
from services.account_service import AccountService
from services.recovery import Recovery, send_mail

auth_bp = Blueprint("auth", __name__)


@auth_bp.before_request
def check_form():
    if "form_token" not in session:
        session["form_token"] = secrets.token_hex(24)
    if request.method == "POST" and request.form.get("form_token") != session["form_token"]:
        abort(400)


def get_repository():
    if current_app.testing and "TEST_USERS" in current_app.config:
        return current_app.config["TEST_USERS"]
    return AccountRepository()


def account():
    uid = session.get("user_id")
    if not uid:
        return None
    return get_repository().profile(uid)


@auth_bp.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        form = request.form
        service = AccountService(get_repository())
        error = service.register(
            form.get("name",""), form.get("email",""), form.get("password",""))
        if error == "Email already exists":
            return error, 409
        if error:
            return error, 400
        return redirect(url_for("auth.login"))
    return render_template("register.html")


@auth_bp.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        service = AccountService(get_repository())
        uid = service.login(request.form.get("email",""),
                                                        request.form.get("password",""))
        if not uid:
            return "Invalid email or password", 401
        session.clear()
        session["user_id"] = uid
        return redirect(url_for("auth.profile"))
    return render_template("login.html")


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("auth.login"))


@auth_bp.route("/profile", methods=["GET"])
def profile():
    user = account()
    if not user:
        return redirect(url_for("auth.login"))
    repo = get_repository()
    return render_template("profile.html", user=user, clubs=repo.clubs(user["id"]),
                           notices=AccountService(repo).notifications(user["id"],user.get("notice_mode","all")))


@auth_bp.route("/preferences", methods=["POST"])
def preferences():
    user = account()
    if not user:
        abort(403)
    service = AccountService(get_repository())
    if not service.preferences(user["id"],request.form.get("mode")):
        abort(400)
    return redirect(url_for("auth.profile"))


@auth_bp.route("/profile/photo", methods=["GET"])
def photo():
    user = account()
    if not user:
        abort(403)
    data = get_repository().photo(user["id"])
    if not data["photo"]:
        abort(404)
    return Response(data["photo"], mimetype=data["photo_type"],
                    headers={"X-Content-Type-Options":"nosniff","Cache-Control":"private, no-store"})


@auth_bp.route("/profile/edit", methods=["GET","POST"])
def edit_profile():
    user = account()
    if not user:
        return redirect(url_for("auth.login"))
    if request.method == "POST":
        upload = request.files.get("photo")
        service = AccountService(get_repository())
        error = service.edit(
            user["id"], request.form.get("name",""), request.form.get("major",""),
            upload.read(1048577) if upload else None)
        if error:
            return error, 400
        return redirect(url_for("auth.profile"))
    return render_template("edit_profile.html", user=user)


@auth_bp.route("/clubs/<int:cid>/subscription", methods=["POST"])
def subscription(cid):
    user = account()
    service = AccountService(get_repository())
    if not user or not service.subscribe(user,cid,request.form.get("action")):
        abort(403)
    return redirect(url_for("auth.profile"))


@auth_bp.route("/forgot", methods=["GET","POST"])
def forgot():
    if request.method == "POST":
        base = os.getenv("CAMPUS_PUBLIC_URL")
        if not base or not all(os.getenv("CAMPUS_MAIL_"+k) for k in ("USER","HOST","PASSWORD")):
            return "Email recovery is not configured.", 503
        try:
            Recovery(get_repository(), current_app.secret_key).request_link(
                request.form.get("email",""), base, send_mail)
        except OSError:
            current_app.logger.warning("Recovery email delivery failed")
        return "If registered, check your inbox for a reset link."
    return render_template("recovery.html", reset=False)


@auth_bp.route("/reset/<token>", methods=["GET","POST"])
def reset(token):
    if request.method == "POST":
        if not Recovery(get_repository(), current_app.secret_key).reset(token,request.form.get("password","")):
            return "Invalid or expired link, or missing password.", 400
        session.clear()
        return redirect(url_for("auth.login"))
    return render_template("recovery.html", reset=True)
