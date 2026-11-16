import csv
import sqlite3

DB_PATH = "data/lifemove.db"
CSV_PATH = "data/places.csv"

# Categories that are not used as sightseeing stops in the itinerary.
# Cafes are short stops (coffee, dessert); they are kept in the database for later use.
EXCLUDED_FROM_PLANNING = ("cafe",)

# Columns the CSV must have. Any other column is optional.
REQUIRED_COLUMNS = ["name", "city", "category", "lat", "lng", "price_tl", "duration_min"]


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute("DROP TABLE IF EXISTS places")
    conn.execute(
        """
        CREATE TABLE places (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            city TEXT NOT NULL,
            category TEXT NOT NULL,
            lat REAL NOT NULL,
            lng REAL NOT NULL,
            price_tl REAL,
            duration_min INTEGER NOT NULL,
            tags TEXT,
            price_level INTEGER,
            area TEXT,
            district TEXT,
            description TEXT,
            rating REAL,
            rating_count INTEGER,
            price_source TEXT,
            price_basis TEXT,
            price_note TEXT
        )
        """
    )
    conn.commit()
    conn.close()


def text(row, column):
    return (row.get(column) or "").strip()


def to_float(value):
    value = (value or "").strip()
    return float(value) if value else None


def to_int(value):
    value = (value or "").strip()
    return int(value) if value else None


def import_places_from_csv():
    with open(CSV_PATH, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        columns = reader.fieldnames or []
        missing = [c for c in REQUIRED_COLUMNS if c not in columns]
        if missing:
            raise SystemExit(
                f"places.csv is missing required column(s): {', '.join(missing)}\n"
                f"Columns found: {columns}\n"
                "Check that the file uses commas and has the correct header line."
            )
        rows = list(reader)

    # Only touch the database after the file has been read successfully.
    init_db()
    conn = get_connection()
    for row in rows:
        conn.execute(
            """
            INSERT INTO places (name, city, category, lat, lng, price_tl,
                duration_min, tags, price_level, area, district, description,
                rating, rating_count, price_source, price_basis, price_note)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                text(row, "name"),
                text(row, "city"),
                text(row, "category"),
                float(row["lat"]),
                float(row["lng"]),
                to_float(row.get("price_tl")),
                int(row["duration_min"]),
                text(row, "tags"),
                to_int(row.get("price_level")),
                text(row, "area"),
                text(row, "district"),
                text(row, "description"),
                to_float(row.get("rating")),
                to_int(row.get("rating_count")),
                text(row, "price_source"),
                text(row, "price_basis"),
                text(row, "price_note"),
            ),
        )
    conn.commit()
    conn.close()


def get_places(city, category=None):
    """Places usable by the planner: a known price, and not an excluded category."""
    query = "SELECT * FROM places WHERE city = ? AND price_tl IS NOT NULL"
    params = [city]
    if category:
        query += " AND category = ?"
        params.append(category)
    else:
        marks = ",".join("?" for _ in EXCLUDED_FROM_PLANNING)
        query += f" AND category NOT IN ({marks})"
        params.extend(EXCLUDED_FROM_PLANNING)
    conn = get_connection()
    rows = [dict(r) for r in conn.execute(query, params)]
    conn.close()
    return rows


if __name__ == "__main__":
    import_places_from_csv()
    conn = get_connection()
    total = conn.execute("SELECT COUNT(*) FROM places").fetchone()[0]
    conn.close()
    print(f"Imported {total} places")
    usable = get_places("Istanbul")
    print(f"Usable by the planner: {len(usable)}")
    for place in usable[:5]:
        print(place["id"], place["name"], place["category"], place["price_tl"])