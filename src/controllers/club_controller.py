
from flask import Blueprint, render_template, request, redirect, url_for, flash

from services.club_service import (
    get_clubs,
    get_club_details,
    create_club,
    edit_club,
    remove_club
)

club_bp = Blueprint("clubs", __name__)


@club_bp.route("/clubs")
def clubs():
    clubs_list = get_clubs()
    return render_template("clubs.html", clubs=clubs_list)


@club_bp.route("/clubs/add", methods=["GET", "POST"])
def add_club_page():
    if request.method == "POST":
        name = request.form.get("name")
        description = request.form.get("description")
        logo = request.form.get("logo")

        category = request.form.get("category", "General")
        success, message = create_club(name, description, logo, category)
        flash(message)

        if success:
            return redirect(url_for("clubs.clubs"))

    return render_template("add_club.html")


@club_bp.route("/clubs/edit/<int:club_id>", methods=["GET", "POST"])
def edit_club_page(club_id):
    if request.method == "POST":
        name = request.form.get("name")
        description = request.form.get("description")
        logo = request.form.get("logo")

        success, message = edit_club(
            club_id, name, description, logo
        )

        flash(message)
        return redirect(url_for("clubs.clubs"))

    club = get_club_details(club_id)

    if club is None:
        return "Club not found", 404

    return render_template("edit_club.html", club=club)


@club_bp.route("/clubs/delete/<int:club_id>", methods=["POST"])
def delete_club_page(club_id):
    if remove_club(club_id):
        flash("Club deleted successfully.")
    else:
        flash("Club not found or still linked to events, members or funds.")
    return redirect(url_for("clubs.clubs"))
