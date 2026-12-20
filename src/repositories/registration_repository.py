import secrets
# saif
from models.modelsuser import get_connection


def get_event_by_id(event_id):
    con = get_connection()
    cur = con.cursor(dictionary=True)

    try:
        cur.execute(
            "SELECT event_id, title, description, capacity, status, start_date, location, start_date > NOW() AS upcoming "
            "FROM events WHERE event_id = %s",
            (event_id,)
        )
        event = cur.fetchone()
        if event:
            cur.execute("SELECT COUNT(*) AS taken FROM registrations "
                        "WHERE event_id = %s AND status IN ('Active', 'Attended')", (event_id,))
            event["available"] = max(0, event["capacity"] - cur.fetchone()["taken"])
        return event
    finally:
        cur.close()
        con.close()


def has_active_registration(student_id, event_id):
    con = get_connection()
    cur = con.cursor()

    try:
        cur.execute(
            "SELECT 1 FROM registrations "
            "WHERE student_id = %s AND event_id = %s "
            "AND status = 'Active' LIMIT 1",
            (student_id, event_id)
        )
        return cur.fetchone() is not None
    finally:
        cur.close()
        con.close()


def register_student(student_id, event_id):
    con = get_connection()
    cur = con.cursor()

    try:
        con.start_transaction()

        cur.execute(
            "SELECT capacity FROM events "
            "WHERE event_id = %s AND status = 'Approved' AND start_date > NOW() FOR UPDATE",
            (event_id,)
        )
        event = cur.fetchone()

        if event is None:
            con.rollback()
            return "Event not found or not approved."

        cur.execute(
            "SELECT status FROM registrations "
            "WHERE student_id = %s AND event_id = %s",
            (student_id, event_id)
        )
        existing = cur.fetchone()

        if existing and existing[0] in ("Active","Attended"):
            con.rollback()
            return "You are already registered."

        cur.execute(
            "SELECT COUNT(*) FROM registrations "
            "WHERE event_id = %s AND status IN ('Active','Attended')",
            (event_id,)
        )
        count = cur.fetchone()[0]

        if count >= event[0]:
            con.rollback()
            return "Event is full."

        ticket_code = secrets.token_hex(24)
        if existing:
            cur.execute(
                "UPDATE registrations SET status = 'Active', ticket=%s, checked_in=NULL "
                "WHERE student_id = %s AND event_id = %s",
                (ticket_code, student_id, event_id)
            )
        else:
            cur.execute(
                "INSERT INTO registrations "
                "(student_id, event_id, status, ticket) "
                "VALUES (%s, %s, 'Active', %s)",
                (student_id, event_id, ticket_code)
            )

        con.commit()
        return "Registration successful."

    except Exception:
        con.rollback()
        raise

    finally:
        cur.close()
        con.close()


def cancel_registration(student_id, event_id):
    con = get_connection()
    cur = con.cursor()

    try:
        cur.execute(
            "UPDATE registrations SET status = 'Cancelled',ticket=NULL "
            "WHERE student_id = %s AND event_id = %s "
            "AND status = 'Active' AND event_id IN (SELECT event_id FROM events WHERE start_date > NOW())",
            (student_id, event_id)
        )

        if cur.rowcount == 0:
            con.rollback()
            return "No active registration found."

        con.commit()
        return "Registration cancelled successfully."

    except Exception:
        con.rollback()
        raise

    finally:
        cur.close()
        con.close()
