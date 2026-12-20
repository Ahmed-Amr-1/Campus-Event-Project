from services.money import money
from club_access import allowed_rows
# aya

from flask import Blueprint, render_template, request, redirect, url_for, flash, session, abort
from datetime import datetime
from models.club_event_model import Club, Event
from repositories.club_event_repository import ClubEventRepository
from repositories.user_repository import UserRepository

aya_bp = Blueprint('aya', __name__)

VALID_EXPENSE_CATEGORIES = ('Venue', 'Catering', 'Marketing', 'Equipment', 'Other')


def check_budget_alert(budget, total_spent, threshold=0.8):
    budget = float(budget or 0)
    total_spent = float(total_spent or 0)
    remaining = budget - total_spent
    usage_percent = round((total_spent / budget) * 100, 2) if budget > 0 else 0

    alert = None
    if budget > 0 and total_spent >= budget:
        alert = 'CRITICAL: Budget exceeded!'
    elif budget > 0 and (total_spent / budget) >= threshold:
        alert = f'WARNING: Budget is {int(usage_percent)}% used!'

    return {
        'budget': budget,
        'total_spent': total_spent,
        'remaining': remaining,
        'usage_percent': usage_percent,
        'alert': alert
    }


def current_user_id():
    return session.get('user_id')


def is_admin():
    user_id = current_user_id()
    if user_id is None:
        return False
    user = UserRepository().get_user_by_id(user_id)
    return user is not None and user['role'] == 'admin'


@aya_bp.route('/clubs/create', methods=['GET', 'POST'])
def create_club():
    if current_user_id() is None:
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        category = request.form.get('category', '').strip()
        if len(name) < 3 or not description:
            flash('Club name must have at least 3 characters and description is required.', 'danger')
            return redirect(url_for('aya.create_club'))
        club = Club(name=name, description=description, category=category, created_by=current_user_id())
        try:
            ClubEventRepository.create_club(club)
        except Exception:
            flash('Could not create club. Please check whether its name already exists.', 'danger')
        else:
            flash('Club submitted! Waiting for admin approval.', 'success')
        return redirect(url_for('aya.create_club'))
    return render_template('create_club.html')


@aya_bp.route('/events/create', methods=['GET', 'POST'])
def create_event():
    if current_user_id() is None:
        return redirect(url_for('auth.login'))

    approved_clubs = allowed_rows(ClubEventRepository.get_approved_clubs(), "id")
    if request.method == 'POST':
        club_id = request.form.get('club_id', '')
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        event_date = request.form.get('event_date', '')
        event_time = request.form.get('event_time', '')
        location = request.form.get('location', '').strip()
        capacity = request.form.get('capacity', '50')
        if not all((club_id, title, description, event_date, event_time, location)):
            flash('Please fill in all required fields.', 'danger')
            return redirect(url_for('aya.create_event'))
        try:
            club_id = int(club_id)
            capacity = int(capacity)
            if capacity < 1:
                raise ValueError('capacity')
            if datetime.fromisoformat(event_date + 'T' + event_time) <= datetime.now():
                raise ValueError("Choose a future event")
        except ValueError:
            flash('Please enter a valid club, date, time, and positive capacity.', 'danger')
            return redirect(url_for('aya.create_event'))
        event = Event(club_id=club_id, title=title, description=description,
                      event_date=event_date, event_time=event_time,
                      location=location, capacity=capacity,
                      created_by=current_user_id())
        try:
            saved = ClubEventRepository.create_event(event)
        except Exception:
            flash('Unable to submit this event.', 'danger')
        else:
            if saved:
                flash('Event submitted! Waiting for admin approval.', 'success')
            else:
                flash('Please select an approved club.', 'danger')
        return redirect(url_for('aya.create_event'))
    return render_template('create_event.html', clubs=approved_clubs)


@aya_bp.route('/admin/approvals')
def admin_approvals():
    if not is_admin():
        abort(403)
    pending_clubs = ClubEventRepository.get_pending_clubs()
    pending_events = ClubEventRepository.get_pending_events()
    return render_template('admin_approval.html', clubs=pending_clubs, events=pending_events)


@aya_bp.route('/admin/club/<int:club_id>/<action>', methods=['POST'])
def handle_club_approval(club_id, action):
    if not is_admin():
        abort(403)
    if action not in ('approved', 'rejected'):
        abort(400)
    ClubEventRepository.update_club_status(club_id, action)
    flash('Club ' + action + '.', 'info')
    return redirect(url_for('aya.admin_approvals'))


@aya_bp.route('/admin/event/<int:event_id>/<action>', methods=['POST'])
def handle_event_approval(event_id, action):
    if not is_admin():
        abort(403)
    if action not in ('approved', 'rejected'):
        abort(400)
    ClubEventRepository.update_event_status(event_id, action)
    flash('Event ' + action + '.', 'info')
    return redirect(url_for('aya.admin_approvals'))


@aya_bp.route('/admin/event/<int:event_id>/budget', methods=['POST'])
def allocate_event_budget(event_id):
    if not is_admin():
        abort(403)
    try:
        budget = money(request.form.get('budget', 0))
        if budget < 0:
            raise ValueError('negative')
    except ValueError:
        flash('Please enter a valid non-negative budget amount.', 'danger')
        return redirect(url_for('aya.event_budget_page', event_id=event_id))

    ClubEventRepository.allocate_budget(event_id, budget)
    flash('Budget allocated successfully.', 'success')
    return redirect(url_for('aya.event_budget_page', event_id=event_id))


@aya_bp.route('/events/<int:event_id>/budget', methods=['GET', 'POST'])
def event_budget_page(event_id):
    if current_user_id() is None:
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        description = request.form.get('description', '').strip()
        category = request.form.get('category', 'Other').strip()
        try:
            amount = money(request.form.get('amount', 0))
            if amount <= 0:
                raise ValueError('amount')
        except ValueError:
            flash('Expense amount must be greater than zero.', 'danger')
            return redirect(url_for('aya.event_budget_page', event_id=event_id))

        if category not in VALID_EXPENSE_CATEGORIES:
            flash('Invalid expense category.', 'danger')
            return redirect(url_for('aya.event_budget_page', event_id=event_id))

        if not ClubEventRepository.add_expense(event_id, amount, category, description, current_user_id()):
            flash('Missing or insufficient club budget.', 'danger')
            return redirect(url_for('aya.event_budget_page', event_id=event_id))
        flash('Expense recorded successfully.', 'success')

        return redirect(url_for('aya.event_budget_page', event_id=event_id))

    summary_data = ClubEventRepository.get_budget_summary(event_id)
    if not summary_data:
        abort(404)

    status = check_budget_alert(summary_data['budget'], summary_data['total_spent'])
    expenses = ClubEventRepository.get_expenses_by_event(event_id)
    return render_template(
        'event_budget.html',
        event=summary_data,
        budget_status=status,
        expenses=expenses,
        categories=VALID_EXPENSE_CATEGORIES,
        is_admin=is_admin()
    )
