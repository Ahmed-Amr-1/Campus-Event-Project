
from repositories import budget_repository


def get_budgets():
    return budget_repository.get_all()


def assign_budget(club_id, amount):

    if not club_id:
        return False, "Please select a club."

    if amount is None or amount <= 0:
        return False, "Budget amount must be greater than zero."

    budget_repository.allocate(club_id, amount)

    return True, "Budget allocated successfully."


def get_budget_alerts():
    return budget_repository.get_budget_alerts()
