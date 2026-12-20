from services.money import money
from club_access import allowed_rows

from flask import Blueprint, render_template, request, redirect, url_for, flash

from services.budget_service import (
    get_budgets,
    assign_budget,
    get_budget_alerts
)

from services.club_service import get_clubs


budget_bp = Blueprint("budget", __name__)


@budget_bp.route("/budgets")
def budgets():
    from controllers.auth_controller import account
    budgets_list = allowed_rows(get_budgets())
    alerts = allowed_rows(get_budget_alerts())

    return render_template(
        "budgets.html",
        is_admin=account()["role"] == "admin",
        budgets=budgets_list,
        alerts=alerts
    )


@budget_bp.route("/budgets/allocate", methods=["GET", "POST"])
def allocate_budget_page():
    if request.method == "POST":
        club_id = request.form.get("club_id")
        amount = request.form.get("amount")

        try:
            amount = money(amount)
        except (ValueError, TypeError):
            flash("Please enter a valid budget amount.")
            return redirect(url_for("budget.allocate_budget_page"))

        success, message = assign_budget(club_id, amount)
        flash(message)

        return redirect(url_for("budget.budgets"))

    clubs = get_clubs()

    return render_template("allocate_budget.html", clubs=clubs)
