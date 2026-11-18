"""Functions that build the pages (form page and plan page)."""
from flask import render_template

from budget import calculate_budget
from editing import state_from_itinerary
from explain import why_text
from i18n import t
from place_text import describe
from validation import DESTINATIONS, INTERESTS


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
        ),
        status,
    )


def render_plan(trip, itinerary, choosing=None):
    for day in itinerary:
        for stop in day["stops"]:
            stop["why"] = why_text(stop, trip)
            stop["description"] = describe(stop)
    return render_template(
        "plan.html",
        trip=trip,
        itinerary=itinerary,
        budget=calculate_budget(itinerary, trip),
        state=state_from_itinerary(trip, itinerary),
        choosing=choosing,
    )
