
import sqlite3
DATABASE_NAME = "person_database.db"


def create_table():
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            city TEXT,
            photo_path TEXT NOT NULL,
            consent INTEGER NOT NULL
        )
    """)

    connection.commit()
    connection.close()


def register_user(name, city, photo_path, consent):
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO users (name, city, photo_path, consent)
        VALUES (?, ?, ?, ?)
    """, (name, city, photo_path, consent))

    connection.commit()
    connection.close()


def get_users():
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM users WHERE consent = 1")
    users = cursor.fetchall()

    connection.close()
    return users


def get_user_by_id(user_id):
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE id = ? AND consent = 1",
        (user_id,)
    )

    user = cursor.fetchone()

    connection.close()
    return user

def get_dashboard_stats():
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            COUNT(*),
            COUNT(DISTINCT city)
        FROM users
        WHERE consent = 1
    """)

    stats = cursor.fetchone()

    connection.close()
    return stats
def update_user(user_id, name, city):
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE users
        SET name = ?, city = ?
        WHERE id = ? AND consent = 1
    """, (name, city, user_id))

    connection.commit()
    updated = cursor.rowcount
    connection.close()

    return updated
            

