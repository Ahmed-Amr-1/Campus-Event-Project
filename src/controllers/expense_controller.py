from services.money import money
from club_access import allowed_rows
from flask import Blueprint, render_template, request, redirect, url_for, flash

from services.expense_service import get_expenses, record_expense
from services.club_service import get_clubs


expense_bp = Blueprint("expense", __name__)


@expense_bp.route("/expenses")
def expenses():
    expenses_list = allowed_rows(get_expenses())

    return render_template(
        "expenses.html",
        expenses=expenses_list
    )


@expense_bp.route("/expenses/add", methods=["GET", "POST"])
def add_expense_page():

    if request.method == "POST":

        club_id = request.form.get("club_id")
        amount = request.form.get("amount")
        date = request.form.get("date")
        description = request.form.get("description")

        try:
            amount = money(amount)
        except (ValueError, TypeError):
            flash("Please enter a valid expense amount.")
            return redirect(url_for("expense.add_expense_page"))

        success, message = record_expense(
            club_id,
            amount,
            date,
            description
        )

        flash(message)

        if success:
            return redirect(url_for("expense.expenses"))

    clubs = allowed_rows(get_clubs())

    return render_template(
        "add_expense.html",
        clubs=clubs
    )