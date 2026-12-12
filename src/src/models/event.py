#hamza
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
