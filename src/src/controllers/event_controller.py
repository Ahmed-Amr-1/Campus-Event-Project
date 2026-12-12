# hamza 

from flask import Blueprint, render_template, request
from models.event import get_events

event_bp = Blueprint("events", __name__)


@event_bp.route("/events")
def show_events():
    keyword = request.args.get("keyword", "")
    date_from = request.args.get("date_from", "")
    date_to = request.args.get("date_to", "")
    club_category = request.args.get("club_category", "")

    events = get_events(keyword, date_from, date_to, club_category)

    return render_template(
        "events.html",
        events=events,
        keyword=keyword,
        date_from=date_from,
        date_to=date_to,
        club_category=club_category
    )
