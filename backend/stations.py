import sqlite3

DATABASE = "swapsense.db"


def get_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS stations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            total_batteries INTEGER DEFAULT 0,
            available_batteries INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()


def get_all_stations():
    conn = get_connection()

    stations = conn.execute(
        "SELECT * FROM stations"
    ).fetchall()

    conn.close()

    return [dict(station) for station in stations]