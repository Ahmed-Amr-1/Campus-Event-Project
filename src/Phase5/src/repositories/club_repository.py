
from database.connection import get_db_connection


class ClubRepository:

    def get_all(self):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT * FROM Club")
        clubs = cursor.fetchall()

        cursor.close()
        conn.close()

        return clubs

    def get_by_id(self, club_id):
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

    def add(self, name, description, logo):
        conn = get_db_connection()
        cursor = conn.cursor()

        query = """
            INSERT INTO clubs (name,description,Logo,status)
            VALUES (%s,%s,%s,'approved')
        """

        cursor.execute(query, (name, description, logo))

        conn.commit()
        cursor.close()
        conn.close()

    def update(self, club_id, name, description, logo):
        conn = get_db_connection()
        cursor = conn.cursor()

        query = """
            UPDATE Club
            SET Name = %s,
                Description = %s,
                Logo = %s
            WHERE ClubID = %s
        """

        cursor.execute(
            query,
            (name, description, logo, club_id)
        )

        conn.commit()
        cursor.close()
        conn.close()

    def delete(self, club_id):
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM Club WHERE ClubID = %s",
            (club_id,)
        )

        conn.commit()
        cursor.close()
        conn.close()


club_repository = ClubRepository()
