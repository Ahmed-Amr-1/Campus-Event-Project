import mysql.connector

def get_db_connection():

    con = mysql.connector.connect(
        host="127.0.0.1",
        port=3306,
        user="campus_app",
        password="1234",
        database="campus_hub"
    )

    return con