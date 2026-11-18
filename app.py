from flask import Flask, g, jsonify, make_response, redirect, request, url_for

from editing import apply_action, build_itinerary, parse_state
from i18n import LANGUAGES, register_language, safe_next, set_language_cookie, t
from info import register_info_pages
from itinerary import generate_itinerary
from assistant import find_topic
from budget import calculate_budget
from pages import prepare_plan, render_form, render_plan
from replacing import apply_replace, start_choosing
from validation import validate_trip

app = Flask(__name__)
register_language(app)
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


@app.route("/pdf", methods=["POST"])
def pdf():
    """Download the current plan as a PDF file."""
    state = parse_state(request.form.get("state", ""))
    if state is None:
        return redirect(url_for("home"))
    from pdf_export import build_pdf  # imported here so the rest of the site works without reportlab

    trip, itinerary = state["trip"], build_itinerary(state)
    ai = prepare_plan(trip, itinerary)
    data = build_pdf(trip, itinerary, calculate_budget(itinerary, trip), ai)
    response = make_response(data)
    response.headers["Content-Type"] = "application/pdf"
    response.headers["Content-Disposition"] = 'attachment; filename="lifemove-plan-{}.pdf"'.format(
        trip["destination"].lower())
    return response


@app.route("/ask", methods=["POST"])
def ask():
    """Answer a question about the website. The question is not stored."""
    data = request.get_json(silent=True) or {}
    question = str(data.get("question", "")).strip()
    topic = find_topic(question) if question else None
    answer = t("a_" + topic) if topic else t("as_fallback")
    return jsonify(answer=answer, topic=topic)


@app.route("/language", methods=["POST"])
def language():
    """Switch the language. On a plan page the plan is shown again, translated."""
    code = request.form.get("lang", "")
    valid = code in LANGUAGES
    if valid:
        g.lang = code
    state = parse_state(request.form.get("state", ""))
    if state is not None:
        response = make_response(render_plan(state["trip"], build_itinerary(state)))
    else:
        response = redirect(safe_next(request.form.get("next", "")))
    if valid:
        set_language_cookie(response, code)
    return response


if __name__ == "__main__":
    app.run(debug=True)
