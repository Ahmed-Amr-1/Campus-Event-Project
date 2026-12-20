# saif
from flask import Blueprint, session, redirect, render_template, flash, url_for

from repositories.registration_repository import (
    register_student,
    cancel_registration,
    get_event_by_id,
    has_active_registration
)

registration_bp = Blueprint("registration", __name__)


@registration_bp.route("/events/<int:event_id>")
def event_details(event_id):
    event = get_event_by_id(event_id)

    if event is None:
        return "Event not found", 404

    user_id = session.get("user_id")
    from controllers.auth_controller import account
    user = account() if user_id else None
    student = user is not None and user["role"] == "student"
    is_registered = False
    if student and event["status"] == "Approved":
        is_registered = has_active_registration(user_id, event_id)

    return render_template(
        "event_details.html",
        event=event,
        student=student,
        is_registered=is_registered
    )


@registration_bp.route("/register/<int:event_id>", methods=["POST"])
def register_event(event_id):
    user_id = session.get("user_id")

    if user_id is None:
        flash("Please login first.")
        return redirect(url_for("auth.login"))

    message = register_student(user_id, event_id)
    flash(message)

    return redirect(url_for("registration.event_details", event_id=event_id))


@registration_bp.route("/cancel/<int:event_id>", methods=["POST"])
def cancel_event(event_id):
    user_id = session.get("user_id")

    if user_id is None:
        flash("Please login first.")
        return redirect(url_for("auth.login"))

    message = cancel_registration(user_id, event_id)
    flash(message)

    return redirect(url_for("registration.event_details", event_id=event_id))
