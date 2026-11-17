import csv

from city_data import ANTALYA

PATH = "data/places.csv"
NEW = {"Antalya": ANTALYA}
REMOVE = {"Antalya", "Cappadocia"}  # old versions of these cities are replaced

with open(PATH, newline="", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    header = reader.fieldnames
    rows = [r for r in reader if r["city"] not in REMOVE]

for city, places in NEW.items():
    for p in places:
        (name, cat, lat, lng, price, minutes, tags, level, area, district,
         desc, note, rating, count, coord_source) = p
        row = dict.fromkeys(header, "")
        row.update(name=name, city=city, category=cat, lat=lat, lng=lng,
                   price_tl=price, duration_min=minutes, tags=tags,
                   price_level=level, area=area, district=district,
                   description=desc, rating="" if rating is None else rating,
                   rating_count="" if count is None else count,
                   rating_source="Google via Wanderlog 2026-11-17" if rating else "not collected",
                   coord_source=coord_source,
                   price_source="estimate_unverified", price_basis="estimate",
                   price_note=note)
        rows.append(row)
    print(f"{city}: {len(places)} places written - merge_cities.py:29")

with open(PATH, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=header)
    writer.writeheader()
    writer.writerows(rows)