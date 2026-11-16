import math

from database import get_places

# Weights of the scoring formula (they must add up to 1.0)
INTEREST_WEIGHT = 0.5
BUDGET_WEIGHT = 0.3
POPULARITY_WEIGHT = 0.2

# One place may use up to this share of a person's daily budget
MAX_SHARE_OF_DAY = 0.5

# Popularity: rating counts from 3.5 (0 points) to 4.8 (1 point);
# review count counts from 1 review (0 points) to 100,000 reviews (1 point).
RATING_LOW = 3.5
RATING_HIGH = 4.8
REVIEWS_FOR_FULL_SCORE = 100_000
UNKNOWN_POPULARITY = 0.3  # places without a rating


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


def popularity_score(place):
    """How popular the place is, from its rating and number of reviews (0 to 1)."""
    rating = place.get("rating")
    count = place.get("rating_count")
    if not rating or not count:
        return UNKNOWN_POPULARITY
    rating_part = (rating - RATING_LOW) / (RATING_HIGH - RATING_LOW)
    count_part = math.log10(count) / math.log10(REVIEWS_FOR_FULL_SCORE)
    rating_part = max(0.0, min(1.0, rating_part))
    count_part = max(0.0, min(1.0, count_part))
    return 0.5 * rating_part + 0.5 * count_part


def score_place(place, trip):
    """Total score of one place for the given trip."""
    i_score, matched = interest_score(place, trip["interests"])
    b_score = budget_score(place, trip["budget"], trip["days"], trip["travelers"])
    p_score = popularity_score(place)
    total = (
        INTEREST_WEIGHT * i_score
        + BUDGET_WEIGHT * b_score
        + POPULARITY_WEIGHT * p_score
    )
    return {
        **place,
        "score": round(total, 3),
        "interest_score": round(i_score, 2),
        "budget_score": round(b_score, 2),
        "popularity_score": round(p_score, 2),
        "matched_tags": matched,
    }


def recommend(trip, category=None):
    """Return the places of the destination sorted from best to worst."""
    places = get_places(trip["destination"], category)
    scored = [score_place(p, trip) for p in places]
    # Higher score first; more reviews, then cheaper, then alphabetical break ties
    scored.sort(key=lambda p: (-p["score"], -(p["rating_count"] or 0), p["price_tl"], p["name"]))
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
        print("\n=== - recommender.py:114", title, "===")
        for p in recommend(trip)[:8]:
            print(
                f"{p['score']:.3f}  {p['name']:<38} {p['category']:<13}"
                f" {p['price_tl']:>6.0f} TL  pop {p['popularity_score']:.2f}  {p['matched_tags']}"
            )