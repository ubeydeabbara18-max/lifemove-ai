import math

from recommender import recommend

SIGHTS_PER_DAY = 3
MAX_SIGHT_MINUTES = 480       # max total visiting time of sights per day
MAX_RADIUS_KM = 7             # a day's places must be within this distance of its first place
FULL_DAY_MINUTES = 300        # a day with this much sightseeing gets no separate lunch stop
PROXIMITY_PENALTY = 0.08      # score points lost per km between sights
RESTAURANT_PENALTY = 0.12     # score points lost per km of detour for a meal
POOL_FACTOR = 3               # candidate places considered per needed place

DAY_START = 9 * 60 + 30       # 09:30
LUNCH_NOT_BEFORE = 12 * 60 + 30
DINNER_NOT_BEFORE = 19 * 60

SIGHT_CATEGORIES = ("attraction", "entertainment")
# Evening events (shows, concerts, matches) are not daytime sightseeing stops.
EVENING_ONLY_TAGS = {"evening", "opera", "ballet", "concert", "football", "show"}


# ---------- distance and travel time ----------

def haversine_km(lat1, lng1, lat2, lng2):
    """Straight-line distance between two coordinates in km."""
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = p2 - p1
    dlmb = math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlmb / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def distance(a, b):
    return haversine_km(a["lat"], a["lng"], b["lat"], b["lng"])


def travel_estimate(km):
    """Rough travel time. Real roads are longer than a straight line (x1.3)."""
    road_km = km * 1.3
    if km <= 1.2:
        return {"mode": "walk", "minutes": round(road_km / 5 * 60)}
    return {"mode": "transit", "minutes": round(10 + road_km / 20 * 60)}


def format_time(minutes):
    minutes = int(minutes) % (24 * 60)
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


# ---------- choosing places ----------

def tags_of(place):
    return {t.strip() for t in (place["tags"] or "").split(";") if t.strip()}


def is_daytime_sight(place):
    """Sights for the day: attractions and entertainment, except evening-only events."""
    return place["category"] in SIGHT_CATEGORIES and not (tags_of(place) & EVENING_ONLY_TAGS)


def can_serve(restaurant, meal):
    """Check that a restaurant suits the meal ('lunch' or 'dinner') using its tags."""
    tags = tags_of(restaurant)
    if "breakfast" in tags:
        return False
    if meal == "lunch" and "dinner" in tags and "lunch" not in tags:
        return False
    if meal == "dinner" and "lunch" in tags and "dinner" not in tags:
        return False
    return True


def build_day_groups(sights, days):
    """Split the best sights into groups of nearby places, one group per day."""
    pool = sights[: days * SIGHTS_PER_DAY * POOL_FACTOR]
    unused = list(pool)
    groups = []

    for _ in range(days):
        if not unused:
            break
        anchor = unused.pop(0)  # best remaining place
        group = [anchor]
        minutes = anchor["duration_min"]

        while len(group) < SIGHTS_PER_DAY:
            candidates = [
                p for p in unused
                if distance(anchor, p) <= MAX_RADIUS_KM
                and minutes + p["duration_min"] <= MAX_SIGHT_MINUTES
            ]
            if not candidates:
                break
            best = max(
                candidates,
                key=lambda p: p["score"] - PROXIMITY_PENALTY * distance(anchor, p),
            )
            unused.remove(best)
            group.append(best)
            minutes += best["duration_min"]

        groups.append(group)
    return groups


def order_route(group):
    """Order the places of one day: always go to the nearest remaining place."""
    route = [group[0]]
    rest = list(group[1:])
    while rest:
        nearest = min(rest, key=lambda p: distance(route[-1], p))
        rest.remove(nearest)
        route.append(nearest)
    return route


def pick_restaurant(restaurants, meal, before, after=None):
    """Best restaurant for a meal, considering its score and the detour it causes.

    before: the place visited before the meal; after: the place visited after it.
    """
    options = [r for r in restaurants if can_serve(r, meal)]
    if not options:
        return None
    # Prefer restaurants that fit the budget (budget_score above 0), if there are any.
    affordable = [r for r in options if r["budget_score"] > 0]
    options = affordable or options

    def detour_km(r):
        km = distance(before, r)
        if after:
            km += distance(r, after) - distance(before, after)
        return km

    return max(options, key=lambda r: r["score"] - RESTAURANT_PENALTY * detour_km(r))


# ---------- building the timetable ----------

def schedule_day(day_number, route, lunch, dinner):
    """Put the places of one day in order and calculate the times."""
    lunch_index = min(2, len(route))  # lunch after the 2nd sight
    sequence = [("sight", p) for p in route[:lunch_index]]
    if lunch:
        sequence.append(("lunch", lunch))
    sequence += [("sight", p) for p in route[lunch_index:]]
    if dinner:
        sequence.append(("dinner", dinner))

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


def generate_itinerary(trip):
    """Main function: returns a list of days for the given trip."""
    ranked = recommend(trip)
    sights = [p for p in ranked if is_daytime_sight(p)]
    restaurants = [p for p in ranked if p["category"] == "restaurant"]

    routes = [order_route(g) for g in build_day_groups(sights, trip["days"])]

    lunches = []
    for route in routes:
        full_day = sum(p["duration_min"] for p in route) >= FULL_DAY_MINUTES
        lunch = None
        if not full_day:
            index = min(2, len(route))
            before = route[index - 1]
            after = route[index] if index < len(route) else None
            lunch = pick_restaurant(restaurants, "lunch", before, after)
        if lunch:
            restaurants.remove(lunch)
        lunches.append(lunch)

    dinners = []
    for route in routes:
        dinner = pick_restaurant(restaurants, "dinner", route[-1])
        if dinner:
            restaurants.remove(dinner)
        dinners.append(dinner)

    return [
        schedule_day(i + 1, routes[i], lunches[i], dinners[i])
        for i in range(len(routes))
    ]
    

if __name__ == "__main__":
    tests = {
        "2 days, history + food": {
            "destination": "Istanbul", "days": 2, "travelers": 3,
            "budget": 8000, "interests": ["history", "food"],
        },
        "3 days, history + food": {
            "destination": "Istanbul", "days": 3, "travelers": 2,
            "budget": 20000, "interests": ["history", "food"],
        },
        "7 days, culture + view": {
            "destination": "Istanbul", "days": 7, "travelers": 2,
            "budget": 40000, "interests": ["culture", "view"],
        },
    }

    for title, trip in tests.items():
        itinerary = generate_itinerary(trip)
        print("\n##########", title, "##########")
        print(f"Days requested: {trip['days']}, days generated: {len(itinerary)}")

        for day in itinerary:
            print(f"\nDAY {day['day']}  (travel time: {day['travel_minutes']} min)")
            for s in day["stops"]:
                t = s["travel_from_previous"]
                move = f"  <- {t['mode']} {t['minutes']} min ({t['km']} km)" if t else ""
                print(f"{s['start']}-{s['end']}  {s['kind']:<6} {s['name']} [{s['area']}]{move}")

        names = [s["name"] for d in itinerary for s in d["stops"]]
        print("\nDuplicate places:", len(names) - len(set(names)))