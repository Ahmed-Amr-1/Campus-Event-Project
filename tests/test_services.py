
from services import club_service
from services import budget_service
from services import expense_service
from services import event_service
from services import report_service


def test_create_club_success(monkeypatch):
    called = []

    monkeypatch.setattr(
        club_service.club_repository,
        "add",
        lambda *args: called.append(args)
    )

    success, message = club_service.create_club(
        "Football Club",
        "Sports club",
        "logo.png"
    )

    assert success is True
    assert message == "Club created successfully."
    assert len(called) == 1


def test_create_club_without_name():
    success, message = club_service.create_club(
        "",
        "Sports club",
        "logo.png"
    )

    assert success is False
    assert message == "Club name is required."


def test_assign_budget_success(monkeypatch):
    monkeypatch.setattr(
        budget_service.budget_repository,
        "allocate",
        lambda *args: None
    )

    success, message = budget_service.assign_budget(1, 5000)

    assert success is True
    assert message == "Budget allocated successfully."


def test_assign_budget_invalid_amount():
    success, message = budget_service.assign_budget(1, 0)

    assert success is False
    assert message == "Budget amount must be greater than zero."


def test_record_expense_success(monkeypatch):
    monkeypatch.setattr(
        expense_service.expense_repository,
        "add",
        lambda *args: None
    )

    success, message = expense_service.record_expense(
        1,
        500,
        "2026-12-19",
        "Event supplies"
    )

    assert success is True
    assert message == "Expense recorded successfully."


def test_record_expense_invalid_amount():
    success, message = expense_service.record_expense(
        1,
        -100,
        "2026-12-19",
        "Event supplies"
    )

    assert success is False
    assert message == "Expense amount must be greater than zero."


def test_approve_event_success(monkeypatch):
    monkeypatch.setattr(
        event_service.event_repository,
        "update_status",
        lambda *args: None
    )

    success, message = event_service.approve_event(1)

    assert success is True
    assert message == "Event approved successfully."


def test_reject_event_invalid_id():
    success, message = event_service.reject_event(None)

    assert success is False
    assert message == "Invalid event ID."


def test_get_reports(monkeypatch):
    monkeypatch.setattr(
        report_service.report_repository,
        "get_budget_report",
        lambda: []
    )

    monkeypatch.setattr(
        report_service.report_repository,
        "get_expense_report",
        lambda: []
    )

    monkeypatch.setattr(
        report_service.report_repository,
        "get_event_report",
        lambda: []
    )

    result = report_service.get_reports()

    assert "budgets" in result
    assert "expenses" in result
    assert "events" in result
