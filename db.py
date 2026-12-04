import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "booking.db"


def get_connection(db_path: Path | str | None = None) -> sqlite3.Connection:
    target = str(db_path or DB_PATH)
    conn = sqlite3.connect(target)
    conn.row_factory = sqlite3.Row  # Lets you access columns like row["name"]
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path: Path | str | None = None) -> None:
    with get_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS services (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                duration_minutes INTEGER NOT NULL CHECK (duration_minutes > 0),
                price_zar INTEGER NOT NULL DEFAULT 0
            );
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                service_id INTEGER NOT NULL,
                client_name TEXT NOT NULL,
                booking_date TEXT NOT NULL,   -- Format: YYYY-MM-DD
                start_time TEXT NOT NULL,     -- Format: HH:MM (24h)
                end_time TEXT NOT NULL,       -- Format: HH:MM (24h)
                status TEXT NOT NULL DEFAULT 'CONFIRMED' CHECK (status IN ('CONFIRMED', 'CANCELLED')),
                FOREIGN KEY (service_id) REFERENCES services (id)
            );
            """
        )
        seed_services(conn)


def seed_services(conn: sqlite3.Connection) -> None:
    default_services = [
        ("1-on-1 Strength Session", 60, 450),
        ("HIIT & Conditioning", 45, 350),
        ("Mobility & Recovery", 30, 250),
    ]
    conn.executemany(
        """
        INSERT OR IGNORE INTO services (name, duration_minutes, price_zar)
        VALUES (?, ?, ?);
        """,
        default_services,
    )