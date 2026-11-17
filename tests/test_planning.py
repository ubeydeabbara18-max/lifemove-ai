import pytest

from budget import calculate_budget
from editing import apply_action, build_itinerary, state_from_itinerary
from itinerary import generate_itinerary

CASES = [
    (1, 1, 3000, ["history"]),
    (2, 3, 8000, ["history", "food"]),
    (3, 2, 20000, ["history", "food", "view"]),
    (5, 4, 15000, ["culture", "nature"]),
    (7, 2, 40000, ["history", "food"]),
    (4, 10, 50000, ["family"]),
]


def make_trip(days, travelers, budget, interests):
    return {"destination": "Istanbul", "days": days, "travelers": travelers,
            "budget": budget, "interests": interests}


def all_ids(itinerary):
    return [s["id"] for day in itinerary for s in day["stops"]]


@pytest.mark.parametrize("case", CASES)
def test_number_of_days_matches(case):
    trip = make_trip(*case)
    assert len(generate_itinerary(trip)) == trip["days"]


@pytest.mark.parametrize("case", CASES)
def test_no_place_is_repeated(case):
    ids = all_ids(generate_itinerary(make_trip(*case)))
    assert len(ids) == len(set(ids))


@pytest.mark.parametrize("case", CASES)
def test_every_day_has_stops(case):
    for day in generate_itinerary(make_trip(*case)):
        assert len(day["stops"]) >= 1


@pytest.mark.parametrize("case", CASES)
def test_times_are_in_order(case):
    for day in generate_itinerary(make_trip(*case)):
        starts = [s["start"] for s in day["stops"]]
        assert starts == sorted(starts)


@pytest.mark.parametrize("case", CASES)
def test_budget_total_is_sum_of_parts(case):
    trip = make_trip(*case)
    result = calculate_budget(generate_itinerary(trip), trip)
    t = result["totals"]
    assert t["total"] == pytest.approx(t["activities"] + t["food"] + t["transport"])
    assert result["over_budget"] == (t["total"] > trip["budget"])


def test_more_travelers_cost_more():
    a = make_trip(2, 1, 20000, ["history", "food"])
    b = make_trip(2, 4, 20000, ["history", "food"])
    cost_a = calculate_budget(generate_itinerary(a), a)["totals"]["total"]
    cost_b = calculate_budget(generate_itinerary(b), b)["totals"]["total"]
    assert cost_b > cost_a


def test_removing_a_stop_works():
    trip = make_trip(2, 2, 15000, ["history", "food"])
    state = state_from_itinerary(trip, generate_itinerary(trip))
    before = len(state["days"][0])
    apply_action(state, "remove:0:0")
    assert len(state["days"][0]) == before - 1
    assert len(build_itinerary(state)) == 2


def test_moving_a_stop_down_changes_order():
    trip = make_trip(2, 2, 15000, ["history", "food"])
    state = state_from_itinerary(trip, generate_itinerary(trip))
    first = state["days"][0][0]
    apply_action(state, "down:0:0")
    assert state["days"][0][1] == first