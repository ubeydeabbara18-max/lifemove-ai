"""Find places that can replace a stop of the itinerary."""
from editing import load_places
from itinerary import (
    PROXIMITY_PENALTY,
    RESTAURANT_PENALTY,
    can_serve,
    distance,
    is_daytime_sight,
)
from recommender import recommend

MAX_OPTIONS = 5
MAX_DISTANCE_KM = 7


def find_alternatives(state, day, index):
    """Return up to 5 places of the same kind that are near the stop and not yet planned."""
    stop = state["days"][day][index]
    current = load_places([stop["id"]]).get(stop["id"])
    if current is None:
        return []

    used = {s["id"] for d in state["days"] for s in d}
    ranked = recommend(state["trip"])
    if stop["kind"] == "sight":
        pool = [p for p in ranked if is_daytime_sight(p)]
        penalty = PROXIMITY_PENALTY
    else:
        pool = [p for p in ranked if p["category"] == "restaurant" and can_serve(p, stop["kind"])]
        penalty = RESTAURANT_PENALTY

    options = []
    for place in pool:
        km = distance(current, place)
        if place["id"] not in used and km <= MAX_DISTANCE_KM:
            options.append({**place, "distance_km": round(km, 1), "rank": place["score"] - penalty * km})

    # Meals: places that fit the budget come first. Then the best score and the nearest.
    options.sort(key=lambda p: (stop["kind"] != "sight" and p["budget_score"] <= 0, -p["rank"]))
    return options[:MAX_OPTIONS]