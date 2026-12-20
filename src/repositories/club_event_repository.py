# aya

from datetime import datetime
from models.modelsuser import get_connection


class ClubEventRepository:
    @staticmethod
    def manager_clubs(uid):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT id FROM clubs WHERE COALESCE(manager_id,created_by)=%s AND status='approved'", (uid,))
                return [row[0] for row in cur.fetchall()]
        finally:
            conn.close()

    @staticmethod
    def create_club(club):
        conn = get_connection()
        try:
            cur = conn.cursor()
            try:
                cur.execute("SELECT id FROM clubs WHERE name=%s LIMIT 1", (club.name,))
                if cur.fetchone():
                    raise ValueError("Club name already in use")
                cur.execute(
                    'INSERT INTO clubs (name, description, category, created_by, status) '
                    'VALUES (%s, %s, %s, %s, %s)',
                    (club.name, club.description, club.category, club.created_by, 'pending')
                )
                conn.commit()
            finally:
                cur.close()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def get_approved_clubs():
        conn = get_connection()
        try:
            cur = conn.cursor(dictionary=True)
            try:
                cur.execute("SELECT id, name FROM clubs WHERE status = 'approved' ORDER BY name")
                return cur.fetchall()
            finally:
                cur.close()
        finally:
            conn.close()

    @staticmethod
    def create_event(event):
        conn = get_connection()
        try:
            cur = conn.cursor(dictionary=True)
            try:
                cur.execute("SELECT id, category FROM clubs WHERE id = %s AND status = 'approved'", (event.club_id,))
                club = cur.fetchone()
                if not club:
                    return False
                start_date = datetime.fromisoformat(event.event_date + 'T' + event.event_time)
                cur.execute("""
                    INSERT INTO events
                    (title, description, capacity, status, start_date, location,
                     club_category, club_id, created_by)
                    VALUES (%s, %s, %s, 'Pending', %s, %s, %s, %s, %s)
                """,
                    (event.title, event.description, event.capacity, start_date,
                     event.location, club['category'] or 'General', event.club_id, event.created_by)
                )
                conn.commit()
                return True
            finally:
                cur.close()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def get_pending_clubs():
        conn = get_connection()
        try:
            cur = conn.cursor(dictionary=True)
            try:
                cur.execute("""
                    SELECT c.*, u.name AS creator_name
                    FROM clubs c JOIN users u ON c.created_by = u.id
                    WHERE c.status = 'pending' ORDER BY c.created_at DESC
                """)
                return cur.fetchall()
            finally:
                cur.close()
        finally:
            conn.close()

    @staticmethod
    def get_pending_events():
        conn = get_connection()
        try:
            cur = conn.cursor(dictionary=True)
            try:
                cur.execute("""
                    SELECT e.event_id AS id, e.title,
                           DATE_FORMAT(e.start_date, '%Y-%m-%d') AS event_date,
                           TIME_FORMAT(e.start_date, '%H:%i') AS event_time,
                           e.location, c.name AS club_name,
                           u.name AS creator_name
                    FROM events e
                    JOIN clubs c ON e.club_id = c.id
                    JOIN users u ON e.created_by = u.id
                    WHERE e.status = 'Pending'
                    ORDER BY e.start_date ASC
                """)
                return cur.fetchall()
            finally:
                cur.close()
        finally:
            conn.close()

    @staticmethod
    def update_club_status(club_id, new_status):
        conn = get_connection()
        try:
            cur = conn.cursor()
            try:
                cur.execute(
                    "UPDATE clubs SET status = %s WHERE id = %s AND status = 'pending'",
                    (new_status, club_id))
                conn.commit()
            finally:
                cur.close()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def update_event_status(event_id, new_status):
        conn = get_connection()
        try:
            cur = conn.cursor()
            try:
                cur.execute(
                    "UPDATE events SET status = %s WHERE event_id = %s AND status = 'Pending'",
                    (new_status.title(), event_id))
                conn.commit()
            finally:
                cur.close()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def allocate_budget(event_id, budget):
        conn = get_connection()
        try:
            cur = conn.cursor()
            try:
                cur.execute(
                    "UPDATE events SET budget = %s WHERE event_id = %s",
                    (budget, event_id)
                )
                conn.commit()
                return cur.rowcount > 0
            finally:
                cur.close()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def add_expense(event_id, amount, category='Other', description='', created_by=None):
        conn = get_connection()
        try:
            cur = conn.cursor()
            try:
                cur.execute(
                    """
                    INSERT INTO expenses (event_id, amount, category, description, created_by, club_id, expense_date)
                    SELECT event_id,%s,%s,%s,%s,club_id,CURDATE() FROM events WHERE event_id=%s
                    """,
                    (amount, category, description, created_by, event_id)
                )
                expense_id = cur.lastrowid
                cur.execute("UPDATE Budget SET RemainingAmount=RemainingAmount-%s "
                            "WHERE ClubID=(SELECT club_id FROM events WHERE event_id=%s) "
                            "AND RemainingAmount >= %s", (amount, event_id, amount))
                if cur.rowcount != 1:
                    conn.rollback()
                    return None
                conn.commit()
                return expense_id
            finally:
                cur.close()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def get_budget_summary(event_id):
        conn = get_connection()
        try:
            cur = conn.cursor(dictionary=True)
            try:
                cur.execute(
                    """
                    SELECT event_id AS id, title, COALESCE(budget, 0) AS budget
                    FROM events
                    WHERE event_id = %s
                    """,
                    (event_id,)
                )
                event = cur.fetchone()
                if not event:
                    return None

                cur.execute(
                    "SELECT COALESCE(SUM(amount), 0) AS total_spent FROM expenses WHERE event_id = %s",
                    (event_id,)
                )
                spent = cur.fetchone()['total_spent']
                return {
                    'id': event['id'],
                    'title': event['title'],
                    'budget': float(event['budget']),
                    'total_spent': float(spent)
                }
            finally:
                cur.close()
        finally:
            conn.close()

    @staticmethod
    def get_expenses_by_event(event_id):
        conn = get_connection()
        try:
            cur = conn.cursor(dictionary=True)
            try:
                cur.execute(
                    """
                    SELECT id, event_id, amount, category, description, created_at
                    FROM expenses
                    WHERE event_id = %s
                    ORDER BY created_at DESC
                    """,
                    (event_id,)
                )
                return cur.fetchall()
            finally:
                cur.close()
        finally:
            conn.close()
