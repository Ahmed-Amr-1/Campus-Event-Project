from models.modelsuser import get_connection


def get_events(keyword="", date_from="", date_to="", club_category=""):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT event_id, title, description,
               start_date, location, capacity,
               status, club_category
        FROM events
        WHERE status = 'Approved'
        AND start_date > NOW()
        AND title LIKE %s
    """

    params = ["%" + keyword + "%"]

    if date_from:
        query += " AND DATE(start_date) >= %s"
        params.append(date_from)

    if date_to:
        query += " AND DATE(start_date) <= %s"
        params.append(date_to)

    if club_category:
        query += " AND club_category = %s"
        params.append(club_category)

    query += " ORDER BY start_date ASC"

    try:
        cursor.execute(query, tuple(params))
        return cursor.fetchall()
    finally:
        cursor.close()
        connection.close()


def get_owned_event(event_id, user_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT *
            FROM events
            WHERE event_id = %s
            AND created_by = %s
            AND start_date > NOW()
            AND status IN ('Approved', 'Pending')
        """, (event_id, user_id))

        return cursor.fetchone()
    finally:
        cursor.close()
        connection.close()


def cancel_owned_event(event_id, user_id):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            UPDATE events
            SET status = 'Cancelled'
            WHERE event_id = %s
            AND created_by = %s
            AND start_date > NOW()
            AND status IN ('Approved', 'Pending')
        """, (event_id, user_id))

        connection.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        connection.close()


def update_owned_event(event_id, user_id, title, description,
                       start_date, location, capacity):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            UPDATE events
            SET title = %s,
            description = %s,
            start_date = %s,
            location = %s,
            capacity = %s
            WHERE event_id = %s
            AND created_by = %s
            AND start_date > NOW()
            AND status IN ('Approved', 'Pending')
            AND %s >= (
                SELECT COUNT(*)
                FROM registrations
                WHERE event_id = %s AND status = 'Active'
            )
        """, (title, description, start_date, location,
              capacity, event_id, user_id, capacity, event_id))

        connection.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        connection.close()

def is_club_manager(user_id):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT role FROM users
            WHERE id = %s
        """, (user_id,))

        user = cursor.fetchone()

        return user is not None and user[0] in (
            "manager", "club_manager"
        )
    finally:
        cursor.close()
        connection.close()


def get_manager_events(user_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT *
            FROM events
            WHERE created_by = %s
            ORDER BY start_date
        """, (user_id,))

        return cursor.fetchall()
    finally:
        cursor.close()
        connection.close()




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


def get_calendar_events(year, month):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT event_id, title, start_date, location
            FROM events
            WHERE status = 'Approved'
            AND YEAR(start_date) = %s
            AND MONTH(start_date) = %s
            ORDER BY start_date
        """, (year, month))

        return cursor.fetchall()
    finally:
        cursor.close()
        connection.close()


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


def insert_feedback(user_id, event_id, rating, review):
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


def get_favorite_events(user_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT e.*
            FROM events e
            JOIN event_favorites f ON e.event_id = f.event_id
            WHERE f.student_id = %s
            ORDER BY e.start_date
        """, (user_id,))

        return cursor.fetchall()
    finally:
        cursor.close()
        connection.close()


def add_favorite(user_id, event_id):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO event_favorites (student_id, event_id)
            SELECT %s, event_id
            FROM events
            WHERE event_id = %s
            AND status = 'Approved'
            AND start_date > NOW()
            ON DUPLICATE KEY UPDATE
                student_id = event_favorites.student_id
        """, (user_id, event_id))

        connection.commit()
    finally:
        cursor.close()
        connection.close()


def remove_favorite(user_id, event_id):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            DELETE FROM event_favorites
            WHERE student_id = %s AND event_id = %s
        """, (user_id, event_id))

        connection.commit()
    finally:
        cursor.close()
        connection.close()


def get_user_role(user_id):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT role FROM users
            WHERE id = %s
        """, (user_id,))

        user = cursor.fetchone()
        return user[0] if user else None
    finally:
        cursor.close()
        connection.close()
