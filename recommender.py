from database import get_places

# Weights of the scoring formula (they must add up to 1.0)
INTEREST_WEIGHT = 0.6
BUDGET_WEIGHT = 0.4

# One place may use up to this share of a person's daily budget
MAX_SHARE_OF_DAY = 0.5


def place_tags(place):
    """Return the tags of a place as a set. Restaurants always count as 'food'."""
    tags = {t.strip() for t in (place["tags"] or "").split(";") if t.strip()}
    if place["category"] == "restaurant":
        tags.add("food")
    return tags


def interest_score(place, interests):
    """How well the place matches the user's interests (0 to 1)."""
    matched = place_tags(place) & set(interests)
    needed = min(len(interests), 2)
    if needed == 0:
        return 0.0, []
    return min(1.0, len(matched) / needed), sorted(matched)


def budget_score(place, budget, days, travelers):
    """How affordable the place is for this trip (0 to 1)."""
    price = place["price_tl"] or 0
    if price <= 0:
        return 1.0

    per_person_per_day = budget / (days * travelers)
    limit = per_person_per_day * MAX_SHARE_OF_DAY
    ratio = price / limit

    if ratio <= 0.5:
        return 1.0
    if ratio >= 1.5:
        return 0.0
    return 1.5 - ratio


def score_place(place, trip):
    """Total score of one place for the given trip."""
    i_score, matched = interest_score(place, trip["interests"])
    b_score = budget_score(place, trip["budget"], trip["days"], trip["travelers"])
    total = INTEREST_WEIGHT * i_score + BUDGET_WEIGHT * b_score
    return {
        **place,
        "score": round(total, 3),
        "interest_score": round(i_score, 2),
        "budget_score": round(b_score, 2),
        "matched_tags": matched,
    }


def recommend(trip, category=None):
    """Return the places of the destination sorted from best to worst."""
    places = get_places(trip["destination"], category)
    scored = [score_place(p, trip) for p in places]
    # Higher score first; cheaper and then alphabetical order break ties
    scored.sort(key=lambda p: (-p["score"], p["price_tl"], p["name"]))
    return scored


if __name__ == "__main__":
    tests = {
        "High budget, history + food": {
            "destination": "Istanbul", "days": 3, "travelers": 2,
            "budget": 20000, "interests": ["history", "food"],
        },
        "Low budget, history + food": {
            "destination": "Istanbul", "days": 3, "travelers": 2,
            "budget": 4000, "interests": ["history", "food"],
        },
        "Family, nature": {
            "destination": "Istanbul", "days": 2, "travelers": 4,
            "budget": 15000, "interests": ["family", "nature"],
        },
    }

    for title, trip in tests.items():
        print("\n=== - recommender.py:85", title, "===")
        for p in recommend(trip)[:8]:
            print(
                f"{p['score']:.3f}  {p['name']:<38} {p['category']:<10}"
                f" {p['price_tl']:>6.0f} TL  {p['matched_tags']}"
            )