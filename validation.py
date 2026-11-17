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
    """Check the trip form. Returns (clean_data, errors)."""
    data = {}
    errors = {}

    destination = form.get("destination", "").strip()
    if not destination:
        errors["destination"] = "Please choose a destination."
    elif destination not in DESTINATIONS:
        errors["destination"] = "This destination is not available yet."
    else:
        data["destination"] = destination

    days = _to_int(form.get("days"))
    if days is None:
        errors["days"] = "Please enter the number of days as a whole number."
    elif not MIN_DAYS <= days <= MAX_DAYS:
        errors["days"] = f"Trip duration must be between {MIN_DAYS} and {MAX_DAYS} days."
    elif "destination" in data and days > CITY_MAX_DAYS[destination]:
        errors["days"] = (
            f"{destination} is available for up to "
            f"{CITY_MAX_DAYS[destination]} days in this version."
        )
    else:
        data["days"] = days

    travelers = _to_int(form.get("travelers"))
    if travelers is None:
        errors["travelers"] = "Please enter the number of travelers as a whole number."
    elif not MIN_TRAVELERS <= travelers <= MAX_TRAVELERS:
        errors["travelers"] = (
            f"Number of travelers must be between {MIN_TRAVELERS} and {MAX_TRAVELERS}."
        )
    else:
        data["travelers"] = travelers

    budget = _to_float(form.get("budget"))
    if budget is None:
        errors["budget"] = "Please enter your total budget as a number."
    elif budget <= 0:
        errors["budget"] = "Budget must be greater than zero."
    elif budget > MAX_BUDGET:
        errors["budget"] = "Budget is too large. Please enter a realistic amount."
    else:
        data["budget"] = budget

    valid_values = {value for value, _ in INTERESTS}
    chosen = [i for i in form.getlist("interests") if i in valid_values]
    if not chosen:
        errors["interests"] = "Please select at least one interest."
    else:
        data["interests"] = chosen

    return data, errors