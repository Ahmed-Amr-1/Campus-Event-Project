import calendar
from models.modelsuser import get_connection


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


def build_calendar(year, month, events):
    weeks = calendar.Calendar(6).monthdayscalendar(year, month)
    result = []

    for week in weeks:
        days = []

        for day in week:
            day_events = []

            for event in events:
                if event["start_date"].day == day:
                    day_events.append(event)

            days.append({
                "day": day,
                "events": day_events
            })

        result.append(days)

    return result