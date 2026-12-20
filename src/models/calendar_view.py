import calendar
from repositories.event_repository import get_calendar_events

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