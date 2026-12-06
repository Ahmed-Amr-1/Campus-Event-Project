from flask import Blueprint, session, redirect, request, flash
from models.registration import register_student, cancel_registration

registration_bp = Blueprint("registration", __name__)


@registration_bp.route("/register/<int:event_id>", methods=["POST"])
def register_event(event_id):

    student_id = session.get("student_id")

    if student_id is None:
        flash("Please login first.")
        return redirect("/")

    message = register_student(student_id, event_id)

    flash(message)

    return redirect(request.referrer or "/")


@registration_bp.route("/cancel/<int:event_id>", methods=["POST"])
def cancel_event(event_id):

    student_id = session.get("student_id")

    if student_id is None:
        flash("Please login first.")
        return redirect("/")

    message = cancel_registration(student_id, event_id)

    flash(message)

    return redirect(request.referrer or "/")