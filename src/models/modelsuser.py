# ahmed
import os
from flask import current_app
import mysql.connector


def get_connection():
    return mysql.connector.connect(
        host="127.0.0.1",
        port=3306,
        user="campus_app",
        password=os.environ["CAMPUS_DB_PASSWORD"],
        database=current_app.config["DB_NAME"]
    )

