"""Short, honest explanation of why a place is in the plan ("Why this place?")."""
from i18n import t
from recommender import budget_score, place_tags


def join_words(words):
    if len(words) <= 1:
        return "".join(words)
    return t("join_sep").join(words[:-1]) + t("join_last") + words[-1]


def why_text(stop, trip):
    """Build the reason line from the same rules the recommender uses."""
    reasons = []
    matched = sorted(place_tags(stop) & set(trip["interests"]))
    if matched:
        names = [t("interest_" + tag) for tag in matched]
        reasons.append(t("why_match", names=join_words(names)))
    elif stop["kind"] in ("lunch", "dinner"):
        reasons.append(t("why_meal"))
    else:
        reasons.append(t("why_fill"))

    price = stop["price_tl"] or 0
    if price == 0:
        reasons.append(t("why_free"))
    else:
        score = budget_score(stop, trip["budget"], trip["days"], trip["travelers"])
        if score >= 1:
            reasons.append(t("why_fits"))
        elif score > 0:
            reasons.append(t("why_little"))
        else:
            reasons.append(t("why_expensive"))

    rating, count = stop.get("rating"), stop.get("rating_count")
    if rating and count and rating >= 4.5 and count >= 1000:
        reasons.append(t("why_rated", rating=rating, count=f"{count:,}"))
    return " · ".join(reasons)
