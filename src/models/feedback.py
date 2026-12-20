from repositories.event_repository import get_feedback_events
from repositories.event_repository import insert_feedback


def add_feedback(user_id, event_id, rating, review):
    if rating < 1 or rating > 5 or len(review) > 500:
        return False

    return insert_feedback(user_id, event_id, rating, review)