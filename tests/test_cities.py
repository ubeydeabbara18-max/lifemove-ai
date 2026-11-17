import pytest

from app import app
from budget import calculate_budget
from explain import why_text
from itinerary import generate_itinerary


def trip_for(city, days):
    return {"destination": city, "days": days, "travelers": 2,
            "budget": 20000, "interests": ["history", "food"]}


@pytest.mark.parametrize("city,days", [("Antalya", 1), ("Antalya", 2)])
def test_new_cities_build_valid_plans(city, days):
    trip = trip_for(city, days)
    plan = generate_itinerary(trip)
    ids = [s["id"] for d in plan for s in d["stops"]]
    assert len(plan) == days
    assert len(ids) == len(set(ids))
    assert all(s["city"] == city for d in plan for s in d["stops"])


@pytest.mark.parametrize("city", ["Antalya"])
def test_new_cities_have_a_transport_note(city):
    trip = trip_for(city, 2)
    result = calculate_budget(generate_itinerary(trip), trip)
    assert result["fare_verified"] is False


def test_why_text_mentions_interest_and_price():
    trip = trip_for("Istanbul", 1)
    stop = generate_itinerary(trip)[0]["stops"][0]
    text = why_text(stop, trip)
    assert "interest" in text and ("Free" in text or "budget" in text)


def test_plan_page_shows_why_line():
    r = app.test_client().post("/plan", data={
        "destination": "Antalya", "days": "2", "travelers": "2",
        "budget": "12000", "interests": ["history", "food"]})
    assert r.status_code == 200 and b"Why:" in r.data


def test_city_over_limit_shows_error():
    r = app.test_client().post("/plan", data={
        "destination": "Antalya", "days": "3", "travelers": "2",
        "budget": "12000", "interests": ["history"]})
    assert r.status_code == 400 and b"up to 2 days" in r.data