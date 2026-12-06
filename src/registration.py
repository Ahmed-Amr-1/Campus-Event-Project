from db import get_db_connection


# FR-9: Register Student
def register_student(student_id, event_id):

    con = get_db_connection()
    cur = con.cursor()

    # Check if event exists and is approved
    cur.execute(
        "SELECT capacity FROM events WHERE event_id = %s AND status = 'Approved'",
        (event_id,)
    )
    event = cur.fetchone()

    if event is None:
        con.close()
        return "Event not found or not approved."

    # Check if student is already registered
    cur.execute(
        "SELECT * FROM registrations WHERE student_id = %s AND event_id = %s AND status = 'Active'",
        (student_id, event_id)
    )

    if cur.fetchone():
        con.close()
        return "You are already registered."

    # Count current registrations
    cur.execute(
        "SELECT COUNT(*) FROM registrations WHERE event_id = %s AND status = 'Active'",
        (event_id,)
    )

    count = cur.fetchone()[0]

    # Check event capacity
    if count >= event[0]:
        con.close()
        return "Event is full."

    # Add registration
    cur.execute(
        "INSERT INTO registrations (student_id, event_id, status) VALUES (%s, %s, 'Active')",
        (student_id, event_id)
    )

    con.commit()
    con.close()

    return "Registration successful."


# FR-10: Cancel Registration
def cancel_registration(student_id, event_id):

    con = get_db_connection()
    cur = con.cursor()

    cur.execute(
        "SELECT * FROM registrations WHERE student_id = %s AND event_id = %s AND status = 'Active'",
        (student_id, event_id)
    )

    registration = cur.fetchone()

    if registration is None:
        con.close()
        return "No active registration found."

    cur.execute(
        "UPDATE registrations SET status = 'Cancelled' WHERE student_id = %s AND event_id = %s",
        (student_id, event_id)
    )

    con.commit()
    con.close()

    return "Registration cancelled successfully."