import csv

from werkzeug.datastructures import MultiDict

from budget import calculate_budget
from itinerary import generate_itinerary
from recommender import place_tags
from scenario_list import SCENARIOS
from validation import validate_trip


def run(number, destination, days, travelers, budget, interests):
    form = MultiDict({"destination": destination, "days": days,
                      "travelers": travelers, "budget": budget})
    for item in interests:
        form.add("interests", item)
    trip, errors = validate_trip(form)
    row = [number, destination, days, travelers, budget, "+".join(interests) or "(none)"]
    if errors:
        return row + ["Rejected: " + ", ".join(errors), "-", "-", "-", "-"]
    plan = generate_itinerary(trip)
    stops = [s for d in plan for s in d["stops"]]
    ids = [s["id"] for s in stops]
    wanted = set(trip["interests"])
    matching = sum(1 for s in stops if place_tags(s) & wanted)
    cost = calculate_budget(plan, trip)
    status = "Over budget" if cost["over_budget"] else "Within budget"
    ok = len(plan) == trip["days"] and len(ids) == len(set(ids))
    return row + [status, f"{cost['totals']['total']:,.0f}", len(stops),
                  f"{100 * matching // len(stops)}%", "OK" if ok else "FAIL"]


rows = [run(i + 1, *s) for i, s in enumerate(SCENARIOS)]
header = ["#", "City", "Days", "Travelers", "Budget", "Interests", "Result",
          "Total TL", "Stops", "Interest match", "Check"]
with open("scenarios.csv", "w", newline="", encoding="utf-8-sig") as f:
    csv.writer(f).writerows([header] + rows)
for r in rows:
    print("| - run_scenarios.py:39".join(str(x) for x in r))