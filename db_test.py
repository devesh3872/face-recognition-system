import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="deveshyadav94",
    database="face_db"
)

print("Database Connected Successfully!")

conn.close()