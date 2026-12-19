from models.modelsuser import get_connection


def get_feedback_events(user_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT e.event_id, e.title, e.start_date
            FROM events e
            JOIN registrations r ON e.event_id = r.event_id
            WHERE r.student_id = %s
            AND r.status = 'Attended'
            AND e.status = 'Completed'
            AND e.start_date < NOW()
            AND NOT EXISTS (
                SELECT 1 FROM event_feedback f
                WHERE f.student_id = r.student_id
                AND f.event_id = e.event_id
            )
        """, (user_id,))

        return cursor.fetchall()
    finally:
        cursor.close()
        connection.close()


def add_feedback(user_id, event_id, rating, review):
    if rating < 1 or rating > 5 or len(review) > 500:
        return False

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO event_feedback
            (student_id, event_id, rating, review)

            SELECT r.student_id, e.event_id, %s, %s
            FROM events e
            JOIN registrations r ON e.event_id = r.event_id
            WHERE r.student_id = %s
            AND e.event_id = %s
            AND r.status = 'Attended'
            AND e.status = 'Completed'
            AND e.start_date < NOW()
            AND NOT EXISTS (
                SELECT 1 FROM event_feedback f
                WHERE f.student_id = r.student_id
                AND f.event_id = e.event_id
            )
        """, (rating, review, user_id, event_id))

        connection.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        connection.close()