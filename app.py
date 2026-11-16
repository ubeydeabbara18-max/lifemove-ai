from flask import Flask, render_template, request

from budget import calculate_budget
from itinerary import generate_itinerary
from validation import DESTINATIONS, INTERESTS, validate_trip

app = Flask(__name__)


def render_form(values, selected, errors, status=200):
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


@app.route("/")
def home():
    return render_form({}, [], {})


@app.route("/plan", methods=["POST"])
def plan():
    data, errors = validate_trip(request.form)
    if errors:
        return render_form(request.form, request.form.getlist("interests"), errors, 400)

    itinerary = generate_itinerary(data)
    budget = calculate_budget(itinerary, data)
    return render_template("plan.html", trip=data, itinerary=itinerary, budget=budget)


if __name__ == "__main__":
    app.run(debug=True)