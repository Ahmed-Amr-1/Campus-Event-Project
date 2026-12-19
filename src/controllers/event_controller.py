import secrets
from flask import Blueprint, render_template, request
from flask import session, redirect, url_for, abort
from datetime import datetime
from models.event import get_events, get_owned_event
from models.event import update_owned_event, cancel_owned_event
from models.event import is_club_manager, get_manager_events
from models.feedback import get_feedback_events, add_feedback
from models.calendar_view import get_calendar_events, build_calendar
from models.favorites import (
    get_favorite_events,
    add_favorite,
    remove_favorite,
    is_student
)

event_bp = Blueprint("events", __name__)


def manager_id():
    user_id = session.get("user_id")

    if user_id is None or not is_club_manager(user_id):
        abort(403)

    return user_id


def form_token():
    if "event_token" not in session:
        session["event_token"] = secrets.token_hex(16)

    return session["event_token"]


def check_token():
    token = session.get("event_token")

    if not token or request.form.get("token") != token:
        abort(400)


@event_bp.route("/events")
def show_events():
    keyword = request.args.get("keyword", "")
    date_from = request.args.get("date_from", "")
    date_to = request.args.get("date_to", "")
    club_category = request.args.get("club_category", "")

    events = get_events(keyword, date_from, date_to, club_category)
    can_favorite = is_student(session.get("user_id"))

    return render_template(
        "events.html",
        events=events,
        keyword=keyword,
        date_from=date_from,
        date_to=date_to,
        club_category=club_category,
        can_favorite=can_favorite,
        token=form_token() if can_favorite else None
    )


@event_bp.route("/manage-events")
def manage_events():
    user_id = manager_id()
    events = get_manager_events(user_id)

    return render_template(
        "manage_events.html",
        events=events,
        token=form_token()
    )


@event_bp.route("/manage-events")
def manage_events():
    user_id = manager_id()
    events = get_manager_events(user_id)

    return render_template(
        "manage_events.html",
        events=events,
        token=form_token()
    )


@event_bp.route("/events/<int:event_id>/edit", methods=["GET", "POST"])
def edit_event(event_id):
    user_id = manager_id()
    event = get_owned_event(event_id, user_id)

    if event is None:
        abort(404)

    if request.method == "POST":
        check_token()

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        location = request.form.get("location", "").strip()

        try:
            start_date = datetime.fromisoformat(request.form["start_date"])
            capacity = int(request.form["capacity"])
        except (ValueError, KeyError):
            abort(400)

        if not title or not location or capacity < 1:
            abort(400)

        if start_date <= datetime.now():
            abort(400)

        if not update_owned_event(
            event_id, user_id, title, description,
            start_date, location, capacity
        ):
            abort(400)

        return redirect(url_for("events.manage_events"))

    return render_template(
        "edit_event.html",
        event=event,
        token=form_token()
    )


@event_bp.route("/events/<int:event_id>/cancel", methods=["POST"])
def cancel_event(event_id):
    user_id = manager_id()
    check_token()

    if not cancel_owned_event(event_id, user_id):
        abort(400)

    return redirect(url_for("events.manage_events"))

@event_bp.route("/feedback", methods=["GET", "POST"])
def feedback():
    user_id = session.get("user_id")

    if user_id is None:
        abort(403)

    if request.method == "POST":
        check_token()

        try:
            event_id = int(request.form["event_id"])
            rating = int(request.form["rating"])
        except (ValueError, KeyError):
            abort(400)

        review = request.form.get("review", "").strip()

        if not add_feedback(user_id, event_id, rating, review):
            abort(400)

        return redirect(url_for("events.feedback"))

    return render_template(
        "feedback.html",
        events=get_feedback_events(user_id),
        token=form_token()
    )

@event_bp.route("/calendar")
def calendar_view():
    today = datetime.now()

    year = request.args.get("year", today.year, type=int)
    month = request.args.get("month", today.month, type=int)

    if month < 1 or month > 12 or year < 1900 or year > 2100:
        abort(400)

    events = get_calendar_events(year, month)
    weeks = build_calendar(year, month, events)

    return render_template(
        "calendar.html",
        weeks=weeks,
        year=year,
        month=month
    )


def favorite_student_id():
    user_id = session.get("user_id")

    if not is_student(user_id):
        abort(403)

    return user_id

@event_bp.route("/favorites")
def favorites():
    user_id = favorite_student_id()

    return render_template(
        "favorites.html",
        events=get_favorite_events(user_id),
        token=form_token()
    )


@event_bp.route("/favorites/<int:event_id>/add", methods=["POST"])
def save_favorite(event_id):
    user_id = favorite_student_id()
    check_token()
    add_favorite(user_id, event_id)

    return redirect(url_for("events.show_events"))


@event_bp.route("/favorites/<int:event_id>/remove", methods=["POST"])
def delete_favorite(event_id):
    user_id = favorite_student_id()
    check_token()
    remove_favorite(user_id, event_id)

    return redirect(url_for("events.favorites"))
