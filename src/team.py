from flask import abort, request, session, g
from controllers.auth_controller import get_repository
from controllers.club_controller import club_bp
from controllers.budget_controller import budget_bp
from controllers.expense_controller import expense_bp
from controllers.report_controller import report_bp
from controllers.approval_controller import event_bp as approval_bp


def register_team(app):
    from controllers.operations_controller import ops
    app.register_blueprint(ops)
    app.config["SESSION_COOKIE_SAMESITE"]="Lax"
    app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

    for bp in (club_bp, budget_bp, expense_bp, report_bp, approval_bp):
        app.register_blueprint(bp)

    @app.before_request
    def permissions():
        from secrets import token_hex
        if "page_key" not in session:
            session["page_key"] = token_hex(24)
        admin = request.blueprint in ("clubs","budget","expense","reports","approvals")
        manager = request.endpoint in ("aya.create_event","aya.event_budget_page")
        if request.endpoint in ("registration.register_event","registration.cancel_event") and session.get("user_id"):
            student = get_repository().profile(session["user_id"])
            if not student or student["role"] != "student":
                abort(403)
        if not (admin or manager):
            return
        uid = session.get("user_id")
        user = get_repository().profile(uid) if uid else None
        if not user:
            abort(403)
        if user["role"] == "admin":
            return
        if user["role"] not in ("manager","club_manager"):
            abort(403)
        from repositories.club_event_repository import ClubEventRepository
        g.club_ids = ClubEventRepository.manager_clubs(uid)
        if request.endpoint in ("expense.add_expense_page","expense.expenses","budget.budgets","aya.create_event"):
            if request.method == "POST" and request.form.get("club_id",type=int) not in g.club_ids:
                abort(403)
            return
        if admin:
            abort(403)
        if request.endpoint == "aya.event_budget_page":
            from models.event import get_owned_event
            if not get_owned_event(request.view_args["event_id"],uid):
                abort(403)


    @app.before_request
    def protect_changes():
        if request.method=="POST" and request.blueprint in ("registration","aya","budget","expense","clubs","approvals"):
            if request.form.get("page_key") != session.get("page_key"):
                abort(400)
