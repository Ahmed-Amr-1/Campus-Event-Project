
from database.connection import get_db_connection


def get_all_clubs():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM Club")
    clubs = cursor.fetchall()

    cursor.close()
    conn.close()

    return clubs


def add_club(name, description, logo):
    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
        INSERT INTO Club (Name, Description, Logo)
        VALUES (%s, %s, %s)
    """

    cursor.execute(query, (name, description, logo))
    conn.commit()

    cursor.close()
    conn.close()


def update_club(club_id, name, description, logo):
    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
        UPDATE Club
        SET Name = %s, Description = %s, Logo = %s
        WHERE ClubID = %s
    """

    cursor.execute(query, (name, description, logo, club_id))
    conn.commit()

    cursor.close()
    conn.close()


def delete_club(club_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM Club WHERE ClubID = %s",
        (club_id,)
    )

    conn.commit()

    cursor.close()
    conn.close()


def get_club_by_id(club_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM Club WHERE ClubID = %s",
        (club_id,)
    )

    club = cursor.fetchone()

    cursor.close()
    conn.close()

    return club
