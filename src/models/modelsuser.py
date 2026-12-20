# ahmed
import os
import mysql.connector


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("CAMPUS_DB_HOST","127.0.0.1"),
        port=int(os.getenv("CAMPUS_DB_PORT","3306")),
        user="campus_app",
        password=os.environ["CAMPUS_DB_PASSWORD"],
        database=os.getenv("CAMPUS_DB_NAME", "campus_hub")
    )

