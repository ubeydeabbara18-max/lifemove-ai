import json

SETTINGS_PATH = "data/transport_settings.json"
FALLBACK_FARE_TL = 46.20  # used only if the settings file is missing


def load_transit_fare():
    """Return (fare per ride in TL, date from which the fare is valid)."""
    try:
        with open(SETTINGS_PATH, encoding="utf-8") as f:
            info = json.load(f)["istanbulkart"]
        return float(info["full_fare_per_ride"]), info.get("valid_from", "")
    except (OSError, KeyError, ValueError):
        return FALLBACK_FARE_TL, ""


TRANSIT_FARE_TL, FARE_VALID_FROM = load_transit_fare()


def calculate_budget(itinerary, trip):
    """Calculate daily and total estimated costs for an itinerary."""
    travelers = trip["travelers"]
    days = []
    totals = {"activities": 0.0, "food": 0.0, "transport": 0.0}

    for day in itinerary:
        activities = 0.0
        food = 0.0
        transit_trips = 0

        for stop in day["stops"]:
            cost = (stop["price_tl"] or 0) * travelers
            if stop["kind"] in ("lunch", "dinner"):
                food += cost
            else:
                activities += cost

            travel = stop["travel_from_previous"]
            if travel and travel["mode"] == "transit":
                transit_trips += 1

        transport = transit_trips * TRANSIT_FARE_TL * travelers
        total = activities + food + transport
        days.append({"activities": activities, "food": food,
                     "transport": transport, "total": total})
        totals["activities"] += activities
        totals["food"] += food
        totals["transport"] += transport

    grand_total = sum(totals.values())
    totals["total"] = grand_total

    return {
        "days": days,
        "totals": totals,
        "budget": trip["budget"],
        "difference": trip["budget"] - grand_total,
        "over_budget": grand_total > trip["budget"],
        "per_person": grand_total / travelers,
        "transit_fare": TRANSIT_FARE_TL,
        "fare_valid_from": FARE_VALID_FROM,
    }


if __name__ == "__main__":
    from itinerary import generate_itinerary

    trip = {"destination": "Istanbul", "days": 3, "travelers": 2,
            "budget": 20000, "interests": ["history", "food"]}
    result = calculate_budget(generate_itinerary(trip), trip)
    for i, d in enumerate(result["days"], start=1):
        print(f"Day {i}: activities {d['activities']:.0f}, food {d['food']:.0f}, - budget.py:72"
              f"transport {d['transport']:.0f}, total {d['total']:.0f} TL")
    t = result["totals"]
    print(f"TOTAL: {t['total']:.0f} TL for {trip['travelers']} travelers - budget.py:75"
          f"({result['per_person']:.0f} TL per person)")
    print(f"Transit fare used: {result['transit_fare']} TL (valid from {result['fare_valid_from']}) - budget.py:77")
    print(f"Budget: {trip['budget']} TL, over budget: {result['over_budget']}, - budget.py:78"
          f"difference: {result['difference']:.0f} TL")