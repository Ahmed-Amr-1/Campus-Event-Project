from models.modelsuser import get_connection

connection = get_connection()

cursor = connection.cursor()
cursor.execute("SELECT DATABASE()")

result = cursor.fetchone()

print("Connected to:", result[0])

cursor.close()
connection.close()