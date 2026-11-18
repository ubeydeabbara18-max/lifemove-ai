"""Functions that build the pages (form page and plan page)."""
from flask import render_template

from budget import calculate_budget
from editing import state_from_itinerary
from explain import why_text
from i18n import t
from place_text import describe
from recommender import BUDGET_WEIGHT, INTEREST_WEIGHT, POPULARITY_WEIGHT, place_tags
from validation import DESTINATIONS, INTERESTS


TOPICS = {"history", "architecture", "culture", "food", "nature", "shopping",
          "view", "family", "nightlife", "relaxation"}
WEIGHTS = {
    "interest": round(INTEREST_WEIGHT * 100),
    "budget": round(BUDGET_WEIGHT * 100),
    "popularity": round(POPULARITY_WEIGHT * 100),
}


def translate_errors(errors):
    """Turn (key, values) pairs from validation into text in the current language."""
    texts = {}
    for field, (key, params) in errors.items():
        params = dict(params)
        if "city" in params:
            params["city"] = t("city_" + params["city"])
        texts[field] = t(key, **params)
    return texts


def render_form(values, selected, errors, status=200):
    errors = translate_errors(errors)
    return (
        render_template(
            "index.html",
            destinations=DESTINATIONS,
            interests=INTERESTS,
            values=values,
            selected=selected,
            errors=errors,
            weights=WEIGHTS,
        ),
        status,
    )


def prepare_plan(trip, itinerary):
    """Add the text each stop needs (reason, description, topics) and the AI summary."""
    for day in itinerary:
        for stop in day["stops"]:
            stop["why"] = why_text(stop, trip)
            stop["description"] = describe(stop)
            stop["topics"] = sorted(place_tags(stop) & TOPICS)
    stops = [s for day in itinerary for s in day["stops"]]
    wanted = set(trip["interests"])
    matching = sum(1 for s in stops if place_tags(s) & wanted)
    return {"match": 100 * matching // len(stops) if stops else 0, "weights": WEIGHTS}


def render_plan(trip, itinerary, choosing=None):
    ai = prepare_plan(trip, itinerary)
    return render_template(
        "plan.html",
        ai=ai,
        trip=trip,
        itinerary=itinerary,
        budget=calculate_budget(itinerary, trip),
        state=state_from_itinerary(trip, itinerary),
        choosing=choosing,
    )
