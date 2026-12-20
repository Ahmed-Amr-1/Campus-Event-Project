
from repositories.expense_repository import expense_repository


def get_expenses():
    return expense_repository.get_all()


def record_expense(club_id, amount, date, description):

    if not club_id:
        return False, "Please select a club."

    if amount is None or amount <= 0:
        return False, "Expense amount must be greater than zero."

    if not date:
        return False, "Expense date is required."

    if not description:
        return False, "Expense description is required."

    saved = expense_repository.add(
        club_id,
        amount,
        date,
        description
    )

    if saved is False:
        return False, "Missing or insufficient club budget."
    return True, "Expense recorded successfully."
