from flask import Flask, redirect, request, url_for

from editing import apply_action, build_itinerary, parse_state
from info import register_info_pages
from itinerary import generate_itinerary
from pages import render_form, render_plan
from replacing import apply_replace, start_choosing
from validation import validate_trip

app = Flask(__name__)
register_info_pages(app)


@app.route("/")
def home():
    return render_form({}, [], {})


@app.route("/plan", methods=["POST"])
def plan():
    data, errors = validate_trip(request.form)
    if errors:
        return render_form(request.form, request.form.getlist("interests"), errors, 400)
    return render_plan(data, generate_itinerary(data))


@app.route("/edit", methods=["POST"])
def edit():
    state = parse_state(request.form.get("state", ""))
    if state is None:
        return redirect(url_for("home"))
    action = request.form.get("action", "")
    choosing = None
    if action.startswith("choose:"):
        choosing = start_choosing(state, action)
    elif action.startswith("replace:"):
        apply_replace(state, action)
    else:
        apply_action(state, action)
    return render_plan(state["trip"], build_itinerary(state), choosing)


if __name__ == "__main__":
    app.run(debug=True)