from repositories.event_repository import (
    get_favorite_events,
    add_favorite,
    remove_favorite,
    get_user_role
)
def is_student(user_id):
    return user_id is not None and get_user_role(user_id) == "student"