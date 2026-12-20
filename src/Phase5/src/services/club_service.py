
from repositories.club_repository import club_repository


def get_clubs():
    return club_repository.get_all()


def create_club(name, description, logo):

    if not name:
        return False, "Club name is required."

    club_repository.add(name, description, logo)

    return True, "Club created successfully."


def edit_club(club_id, name, description, logo):

    if not name:
        return False, "Club name is required."

    club_repository.update(
        club_id,
        name,
        description,
        logo
    )

    return True, "Club updated successfully."


def remove_club(club_id):
    club_repository.delete(club_id)


def get_club_details(club_id):
    return club_repository.get_by_id(club_id)
