import math

DESTINATIONS = ["Istanbul", "Antalya"]

# Longest trip each city supports with the current amount of place data.
CITY_MAX_DAYS = {"Istanbul": 7, "Antalya": 2}

# (value stored in the database tags, label shown to the user)
INTERESTS = [
    ("history", "History"),
    ("architecture", "Architecture"),
    ("culture", "Culture"),
    ("food", "Food"),
    ("nature", "Nature"),
    ("shopping", "Shopping"),
    ("view", "Views"),
    ("family", "Family"),
    ("nightlife", "Nightlife"),
    ("relaxation", "Relaxation"),
]

MIN_DAYS, MAX_DAYS = 1, 7
MIN_TRAVELERS, MAX_TRAVELERS = 1, 10
MAX_BUDGET = 10_000_000


def _to_int(text):
    try:
        return int(text)
    except (TypeError, ValueError):
        return None


def _to_float(text):
    try:
        number = float(text)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def validate_trip(form):
    """Check the trip form. Returns (clean_data, errors).

    Each error is (translation key, values for the text), so the page can show
    it in the visitor's language.
    """
    data = {}
    errors = {}

    destination = form.get("destination", "").strip()
    if not destination:
        errors["destination"] = ("err_destination_empty", {})
    elif destination not in DESTINATIONS:
        errors["destination"] = ("err_destination_unknown", {})
    else:
        data["destination"] = destination

    days = _to_int(form.get("days"))
    if days is None:
        errors["days"] = ("err_days_whole", {})
    elif not MIN_DAYS <= days <= MAX_DAYS:
        errors["days"] = ("err_days_range", {"min": MIN_DAYS, "max": MAX_DAYS})
    elif "destination" in data and days > CITY_MAX_DAYS[destination]:
        errors["days"] = (
            "err_days_city",
            {"city": destination, "max": CITY_MAX_DAYS[destination]},
        )
    else:
        data["days"] = days

    travelers = _to_int(form.get("travelers"))
    if travelers is None:
        errors["travelers"] = ("err_travelers_whole", {})
    elif not MIN_TRAVELERS <= travelers <= MAX_TRAVELERS:
        errors["travelers"] = (
            "err_travelers_range",
            {"min": MIN_TRAVELERS, "max": MAX_TRAVELERS},
        )
    else:
        data["travelers"] = travelers

    budget = _to_float(form.get("budget"))
    if budget is None:
        errors["budget"] = ("err_budget_number", {})
    elif budget <= 0:
        errors["budget"] = ("err_budget_zero", {})
    elif budget > MAX_BUDGET:
        errors["budget"] = ("err_budget_large", {})
    else:
        data["budget"] = budget

    valid_values = {value for value, _ in INTERESTS}
    chosen = [i for i in form.getlist("interests") if i in valid_values]
    if not chosen:
        errors["interests"] = ("err_interests", {})
    else:
        data["interests"] = chosen

    return data, errors