"""Editing a generated itinerary: remove a stop or move it up or down.

The page keeps the plan as a small "state" (trip + list of place ids per day).
Each edit button sends that state back, the server changes it, rebuilds the
timetable and the budget, and shows the page again.
"""
import json

from database import get_connection
from itinerary import (
    DAY_START,
    DINNER_NOT_BEFORE,
    LUNCH_NOT_BEFORE,
    distance,
    format_time,
    travel_estimate,
)

KINDS = ("sight", "lunch", "dinner")
MAX_STOPS_PER_DAY = 12


def state_from_itinerary(trip, itinerary):
    """Make the small state that the page sends back with every edit."""
    return {
        "trip": {
            "destination": trip["destination"],
            "days": trip["days"],
            "travelers": trip["travelers"],
            "budget": trip["budget"],
            "interests": list(trip["interests"]),
        },
        "days": [
            [{"kind": s["kind"], "id": s["id"]} for s in day["stops"]]
            for day in itinerary
        ],
    
            }


def parse_state(text):
    """Read and check the state sent by the browser. Returns None if it is invalid."""
    try:
        raw = json.loads(text)
        t = raw["trip"]
        trip = {
            "destination": str(t["destination"]),
            "days": int(t["days"]),
            "travelers": int(t["travelers"]),
            "budget": float(t["budget"]),
            "interests": [str(i) for i in t["interests"]],
        }
        days = []
        for day in raw["days"]:
            stops = []
            for s in day:
                if s["kind"] not in KINDS:
                    return None
                stops.append({"kind": s["kind"], "id": int(s["id"])})
            if len(stops) > MAX_STOPS_PER_DAY:
                return None
            days.append(stops)
    except (ValueError, KeyError, TypeError):
        return None

    if not (1 <= trip["days"] <= 7 and 1 <= trip["travelers"] <= 10):
        return None
    if not (0 < trip["budget"] <= 10_000_000):
        return None
    if not days or len(days) > 7:
        return None
    return {"trip": trip, "days": days}
def apply_action(state, action):
    """Apply 'remove:DAY:INDEX', 'up:DAY:INDEX' or 'down:DAY:INDEX'. Returns True if done."""
    parts = action.split(":")
    if len(parts) != 3:
        return False
    name = parts[0]
    try:
        day, index = int(parts[1]), int(parts[2])
    except ValueError:
        return False
    if not (0 <= day < len(state["days"])):
        return False
    stops = state["days"][day]
    if not (0 <= index < len(stops)):
        return False

    if name == "remove":
        stops.pop(index)
    elif name == "up" and index > 0:
        stops[index - 1], stops[index] = stops[index], stops[index - 1]
    elif name == "down" and index < len(stops) - 1:
        stops[index + 1], stops[index] = stops[index], stops[index + 1]
    else:
        return False
    return True


def load_places(ids):
    """Read the places with the given ids from the database."""
    ids = sorted(set(ids))
    if not ids:
        return {}
    marks = ",".join("?" for _ in ids)
    conn = get_connection()
    rows = conn.execute(f"SELECT * FROM places WHERE id IN ({marks})", ids).fetchall()
    conn.close()
    return {row["id"]: dict(row) for row in rows}
def schedule_sequence(day_number, sequence):
    """Calculate the times of one day from an ordered list of (kind, place)."""
    stops = []
    clock = DAY_START
    previous = None
    total_travel = 0

    for kind, place in sequence:
        travel = None
        if previous:
            km = distance(previous, place)
            travel = travel_estimate(km)
            travel["km"] = round(km, 1)
            clock += travel["minutes"]
            total_travel += travel["minutes"]

        if kind == "lunch":
            clock = max(clock, LUNCH_NOT_BEFORE)
        elif kind == "dinner":
            clock = max(clock, DINNER_NOT_BEFORE)

        start = clock
        end = start + place["duration_min"]
        stops.append({
            **place,
            "kind": kind,
            "start": format_time(start),
            "end": format_time(end),
            "travel_from_previous": travel,
        })
        clock = end
        previous = place

    return {"day": day_number, "stops": stops, "travel_minutes": total_travel}


def build_itinerary(state):
    """Rebuild the full timetable from the state."""
    places = load_places([s["id"] for day in state["days"] for s in day])
    itinerary = []
    for number, day in enumerate(state["days"], start=1):
        sequence = [(s["kind"], places[s["id"]]) for s in day if s["id"] in places]
        itinerary.append(schedule_sequence(number, sequence))
    return itinerary
