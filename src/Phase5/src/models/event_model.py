
from database.connection import get_db_connection


def get_pending_events():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
        SELECT
            EventID,
            Title,
            Date,
            Time,
            Location,
            Capacity,
            Description,
            ApprovalStatus
        FROM Event
        WHERE ApprovalStatus = 'Pending'
    """

    cursor.execute(query)
    events = cursor.fetchall()

    cursor.close()
    conn.close()

    return events


def update_event_status(event_id, status):
    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
        UPDATE Event
        SET ApprovalStatus = %s
        WHERE EventID = %s
    """

    cursor.execute(query, (status, event_id))

    conn.commit()

    cursor.close()
    conn.close()
