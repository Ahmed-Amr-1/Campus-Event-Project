
from repositories.report_repository import report_repository


def get_reports():
    return {
        "budgets": report_repository.get_budget_report(),
        "expenses": report_repository.get_expense_report(),
        "events": report_repository.get_event_report()
    }
