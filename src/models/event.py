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