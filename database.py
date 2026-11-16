import csv
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "lifemove.db"
CSV_PATH = BASE_DIR / "data" / "places.csv"


def get_connection():
    """Open a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # rows can be used like dictionaries
    return conn


def init_db():
    """Create the places table if it does not exist."""
    conn = get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS places (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            city TEXT NOT NULL,
            category TEXT NOT NULL,
            lat REAL,
            lng REAL,
            price_tl REAL DEFAULT 0,
            duration_min INTEGER DEFAULT 60,
            tags TEXT,
            price_level INTEGER DEFAULT 2,
            area TEXT,
            description TEXT
        )
        """
    )
    conn.commit()
    conn.close()


def import_places_from_csv():
    """Delete old rows and reload all places from data/places.csv."""
    init_db()
    conn = get_connection()
    conn.execute("DELETE FROM places")
    conn.execute("DELETE FROM sqlite_sequence WHERE name = 'places'")

    with open(CSV_PATH, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            conn.execute(
                """
                INSERT INTO places
                (name, city, category, lat, lng, price_tl, duration_min,
                 tags, price_level, area, description)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    row["name"],
                    row["city"],
                    row["category"],
                    float(row["lat"]),
                    float(row["lng"]),
                    float(row["price_tl"]),
                    int(row["duration_min"]),
                    row["tags"],
                    int(row["price_level"]),
                    row["area"],
                    row["description"],
                ),
            )

    conn.commit()
    conn.close()


def get_places(city, category=None):
    """Return all places of a city, optionally filtered by category."""
    conn = get_connection()
    if category:
        rows = conn.execute(
            "SELECT * FROM places WHERE city = ? AND category = ?",
            (city, category),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM places WHERE city = ?", (city,)
        ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


if __name__ == "__main__":
    import_places_from_csv()
    print("Database created and places imported.")
    for p in get_places("Istanbul"):
        print(p["id"], p["name"], "-", p["category"], "-", p["price_tl"], "TL")