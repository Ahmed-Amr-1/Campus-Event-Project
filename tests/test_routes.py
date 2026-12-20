
from app import create_app
app = create_app("testing")

from controllers import (
    club_controller,
    budget_controller,
    expense_controller,
    approval_controller,
    report_controller
)


def test_home_page():
    app.config["TESTING"] = True

    client = admin_client()
    response = client.get("/")

    assert response.status_code == 200


def test_clubs_page(monkeypatch):
    monkeypatch.setattr(
        club_controller,
        "get_clubs",
        lambda: []
    )

    client = admin_client()
    response = client.get("/clubs")

    assert response.status_code == 200


def test_budgets_page(monkeypatch):
    monkeypatch.setattr(
        budget_controller,
        "get_budgets",
        lambda: []
    )

    monkeypatch.setattr(
        budget_controller,
        "get_budget_alerts",
        lambda: []
    )

    client = admin_client()
    response = client.get("/budgets")

    assert response.status_code == 200


def test_expenses_page(monkeypatch):
    monkeypatch.setattr(
        expense_controller,
        "get_expenses",
        lambda: []
    )

    client = admin_client()
    response = client.get("/expenses")

    assert response.status_code == 200


def test_pending_events_page(monkeypatch):
    monkeypatch.setattr(
        approval_controller,
        "get_events_waiting_for_approval",
        lambda: []
    )

    client = admin_client()
    response = client.get("/events/pending")

    assert response.status_code == 200


def test_reports_page(monkeypatch):
    monkeypatch.setattr(
        report_controller,
        "get_reports",
        lambda: {
            "budgets": [],
            "expenses": [],
            "events": []
        }
    )

    client = admin_client()
    response = client.get("/reports")

    assert response.status_code == 200


def test_approve_event_route(monkeypatch):
    monkeypatch.setattr(
        approval_controller,
        "approve_event",
        lambda event_id: (
            True,
            "Event approved successfully."
        )
    )

    client = admin_client()
    response = client.post("/events/approve/1",data={"page_key":"testing"})

    assert response.status_code == 302

def admin_client():
    from unittest.mock import Mock
    app.config["TESTING"] = True
    users = Mock()
    users.profile.return_value = {"id": 7, "role": "admin"}
    app.config["TEST_USERS"] = users
    client = app.test_client()
    with client.session_transaction() as state:
        state["user_id"] = 7
        state["page_key"] = "testing"
    return client
