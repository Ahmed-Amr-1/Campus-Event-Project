
from repositories.approval_repository import event_repository


def get_events_waiting_for_approval():
    return event_repository.get_pending()


def approve_event(event_id):

    if not event_id:
        return False, "Invalid event ID."

    event_repository.update_status(event_id, "Approved")

    return True, "Event approved successfully."


def reject_event(event_id):

    if not event_id:
        return False, "Invalid event ID."

    event_repository.update_status(event_id, "Rejected")

    return True, "Event rejected successfully."
