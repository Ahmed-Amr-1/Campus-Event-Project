# ahmed
import mysql.connector
from werkzeug.security import generate_password_hash
from models.modelsuser import get_connection


class UserRepository:

    def create_user(self, name, email, password):
        connection = get_connection()
        cursor = connection.cursor()

        try:
            password_hash = generate_password_hash(password)

            sql = """
                INSERT INTO users (name, email, password_hash, role)
                VALUES (%s, %s, %s, %s)
            """

            cursor.execute(
                sql,
                (name, email, password_hash, "student")
            )

            connection.commit()
            return True

        except mysql.connector.IntegrityError as error:
            connection.rollback()

            if error.errno == 1062:
                return False

            raise

        finally:
            cursor.close()
            connection.close()


    def get_user_by_email(self, email):
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        try:
            cursor.execute(
                "SELECT * FROM users WHERE email = %s",
                (email,)
            )

            return cursor.fetchone()

        finally:
            cursor.close()
            connection.close()


    def get_user_by_id(self, user_id):
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        try:
            cursor.execute(
                "SELECT id, name, email, role FROM users WHERE id = %s",
                (user_id,)
            )
            return cursor.fetchone()

        finally:
            cursor.close()
            connection.close()

    def update_user_name(self, user_id, new_name):
        connection = get_connection()
        cursor = connection.cursor()

        try:
            cursor.execute(
                "UPDATE users SET name = %s WHERE id = %s",
                (new_name, user_id)
            )

            connection.commit()

        finally:
            cursor.close()
            connection.close()
