"""Short, honest explanation of why a place is in the plan ("Why this place?")."""
from recommender import budget_score, place_tags
from validation import INTERESTS

LABELS = dict(INTERESTS)


def join_words(words):
    if len(words) <= 1:
        return "".join(words)
    return ", ".join(words[:-1]) + " and " + words[-1]


def why_text(stop, trip):
    """Build the reason line from the same rules the recommender uses."""
    reasons = []
    matched = sorted(place_tags(stop) & set(trip["interests"]))
    if matched:
        names = [LABELS.get(tag, tag.title()) for tag in matched]
        reasons.append("Matches your interest in " + join_words(names))
    elif stop["kind"] in ("lunch", "dinner"):
        reasons.append("A meal stop close to your route")
    else:
        reasons.append("Added to fill the day with nearby places")

    price = stop["price_tl"] or 0
    if price == 0:
        reasons.append("Free to enter")
    else:
        score = budget_score(stop, trip["budget"], trip["days"], trip["travelers"])
        if score >= 1:
            reasons.append("Fits your budget")
        elif score > 0:
            reasons.append("A little expensive for your budget")
        else:
            reasons.append("Expensive for your budget")

    rating, count = stop.get("rating"), stop.get("rating_count")
    if rating and count and rating >= 4.5 and count >= 1000:
        reasons.append(f"Highly rated ({rating} from {count:,} reviews)")
    return " \u00b7 ".join(reasons)