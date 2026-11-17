import pytest
from werkzeug.datastructures import MultiDict

from validation import validate_trip


def form(**changes):
    values = {"destination": "Istanbul", "days": "3", "travelers": "2",
              "budget": "20000", "interests": ["history", "food"]}
    values.update(changes)
    return MultiDict(values)


def test_valid_trip_has_no_errors():
    data, errors = validate_trip(form())
    assert errors == {}
    assert data["days"] == 3 and data["travelers"] == 2
    assert data["budget"] == 20000.0
    assert data["interests"] == ["history", "food"]


@pytest.mark.parametrize("days", ["1", "7"])
def test_days_limits_are_accepted(days):
    assert "days" not in validate_trip(form(days=days))[1]


@pytest.mark.parametrize("days", ["0", "8", "-1", "abc", "", "2.5"])
def test_bad_days_are_rejected(days):
    assert "days" in validate_trip(form(days=days))[1]


@pytest.mark.parametrize("travelers", ["1", "10"])
def test_traveler_limits_are_accepted(travelers):
    assert "travelers" not in validate_trip(form(travelers=travelers))[1]


@pytest.mark.parametrize("travelers", ["0", "11", "-2", "two", ""])
def test_bad_travelers_are_rejected(travelers):
    assert "travelers" in validate_trip(form(travelers=travelers))[1]


@pytest.mark.parametrize("budget", ["0", "-100", "abc", "", "99999999999"])
def test_bad_budget_is_rejected(budget):
    assert "budget" in validate_trip(form(budget=budget))[1]


def test_small_positive_budget_is_accepted():
    assert "budget" not in validate_trip(form(budget="500"))[1]


@pytest.mark.parametrize("destination", ["", "Paris"])
def test_bad_destination_is_rejected(destination):
    assert "destination" in validate_trip(form(destination=destination))[1]


def test_no_interest_is_rejected():
    assert "interests" in validate_trip(form(interests=[]))[1]


def test_unknown_interest_is_ignored():
    data, errors = validate_trip(form(interests=["history", "hacking"]))
    assert errors == {}
    assert data["interests"] == ["history"]


@pytest.mark.parametrize("budget", ["nan", "inf"])
def test_special_number_words_are_rejected(budget):
    assert "budget" in validate_trip(form(budget=budget))[1]


@pytest.mark.parametrize("city", ["Istanbul", "Antalya"])
def test_all_pilot_cities_are_accepted(city):
    assert "destination" not in validate_trip(form(destination=city, days="2"))[1]


@pytest.mark.parametrize("city,days", [("Antalya", "2"), ("Istanbul", "7")])
def test_city_day_limit_is_accepted(city, days):
    assert "days" not in validate_trip(form(destination=city, days=days))[1]


@pytest.mark.parametrize("city,days", [("Antalya", "3"), ("Istanbul", "8")])
def test_city_day_limit_is_enforced(city, days):
    assert "days" in validate_trip(form(destination=city, days=days))[1]