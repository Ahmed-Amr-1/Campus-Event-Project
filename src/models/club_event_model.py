# aya

class Club:
    def __init__(self, name, description, category, created_by, status='pending', id=None, created_at=None, creator_name=None):
        self.id = id
        self.name = name
        self.description = description
        self.category = category
        self.created_by = created_by
        self.status = status
        self.created_at = created_at
        self.creator_name = creator_name


class Event:
    def __init__(self, club_id, title, description, event_date, event_time, location, capacity, created_by, status='pending', id=None, created_at=None, club_name=None, creator_name=None):
        self.id = id
        self.club_id = club_id
        self.title = title
        self.description = description
        self.event_date = event_date
        self.event_time = event_time
        self.location = location
        self.capacity = capacity
        self.created_by = created_by
        self.status = status
        self.created_at = created_at
        self.club_name = club_name
        self.creator_name = creator_name