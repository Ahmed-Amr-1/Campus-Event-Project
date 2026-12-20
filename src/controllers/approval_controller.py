
from flask import Blueprint, render_template, redirect, url_for, flash

from services.event_service import (
    get_events_waiting_for_approval,
    approve_event,
    reject_event
)


event_bp = Blueprint("approvals", __name__)


@event_bp.route("/events/pending")
def pending_events():
    events = get_events_waiting_for_approval()

    return render_template(
        "pending_events.html",
        events=events
    )


@event_bp.route("/events/approve/<int:event_id>", methods=["POST"])
def approve_event_page(event_id):
    success, message = approve_event(event_id)

    flash(message)

    return redirect(url_for("approvals.pending_events"))


@event_bp.route("/events/reject/<int:event_id>", methods=["POST"])
def reject_event_page(event_id):
    success, message = reject_event(event_id)

    flash(message)

    return redirect(url_for("approvals.pending_events"))
