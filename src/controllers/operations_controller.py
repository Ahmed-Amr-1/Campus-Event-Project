import csv
from io import StringIO
import secrets
from flask import Blueprint, abort, session, request, render_template, Response, redirect
from controllers.auth_controller import account
from repositories import operations_repository as repo
from repositories.club_event_repository import ClubEventRepository
from services.ticket_adapter import TicketAdapter, club_logo

ops = Blueprint("operations", __name__)


@ops.before_request
def require_token():
    if "ops_token" not in session:
        session["ops_token"] = secrets.token_hex(24)
    if request.method == "POST" and request.form.get("ops_token") != session["ops_token"]:
        abort(400)


def staff():
    user = account()
    if not user or user["role"] not in ("admin","manager","club_manager"):
        abort(403)
    if user["role"] != "admin":
        return user["id"]
    return None


@ops.route("/clubs/<int:club>/setup", methods=["GET","POST"])
def setup(club):
    if staff() is not None:
        abort(403)
    if request.method == "POST":
        image = request.files.get("logo")
        try:
            data = club_logo(image) if image else None
        except ValueError:
            return "Please use a valid PNG or JPEG.",400
        email = request.form.get("email","").strip().lower()
        if not repo.assign_manager(club,email,data):
            return "Check the club and the registered university email.",400
        return redirect("/clubs")
    return render_template("club_setup.html",club=club)


@ops.get("/clubs/<int:club>/logo")
def logo(club):
    image = repo.logo(club)
    if not image:
        abort(404)
    return Response(image,mimetype="image/png",headers={"X-Content-Type-Options":"nosniff"})


@ops.get("/events/<int:event>/ticket.png")
def ticket(event):
    uid = session.get("user_id")
    code = repo.ticket(uid,event) if uid else None
    if not code:
        abort(404)
    return Response(TicketAdapter().make(code),mimetype="image/png",
                    headers={"Cache-Control":"private, no-store"})


@ops.route("/events/<int:event>/check-in", methods=["GET","POST"])
def check_in(event):
    manager = staff()
    club = repo.event_club(event)
    if not club:
        abort(404)
    if manager and club not in ClubEventRepository.manager_clubs(manager):
        abort(403)
    message = ""
    status = 200
    if request.method == "POST":
        if request.form.get("finish"):
            if repo.complete(event):
                return redirect("/manage-events")
            message,status = "Only a started, approved event can be completed.",409
        else:
            try:
                code = TicketAdapter().scan(request.files.get("ticket"))
                if repo.check_in(event,code):
                    message = "Attendance recorded."
                else:
                    message,status = "Ticket invalid, cancelled or already used.",409
            except ValueError:
                message,status = "Choose a clear photo of a ticket.",400
    return render_template("check_in.html",event=event,message=message),status


@ops.get("/reports/download")
def downloads():
    staff()
    return render_template("downloads.html")


def safe_cell(value):
    if isinstance(value,str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


@ops.get("/reports/<kind>.csv")
def export(kind):
    manager = staff()
    if kind not in ("expenses","attendance"):
        abort(404)
    stream = StringIO()
    writer = csv.writer(stream)
    fields = (["club","event","student","email","status","checked_in"] if kind=="attendance"
              else ["club","expense_date","description","amount","category"])
    writer.writerow(fields)
    for row in repo.report(kind,manager):
        writer.writerow([safe_cell(row[key]) for key in fields])
    return Response(stream.getvalue().encode("utf-8-sig"),mimetype="text/csv",
                    headers={"Content-Disposition":"attachment; filename="+kind+".csv","Cache-Control":"no-store"})


@ops.get("/my-tickets")
def my_tickets():
    if not session.get("user_id"):
        return redirect("/login")
    return render_template("tickets.html",events=repo.tickets(session["user_id"]))
