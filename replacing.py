"""Actions 'choose:DAY:INDEX' (show alternatives) and 'replace:DAY:INDEX:ID' (swap a stop)."""
from alternatives import find_alternatives


def parse_position(parts, state):
    """Return (day, index) from the action parts, or None if they are not valid."""
    try:
        day, index = int(parts[1]), int(parts[2])
    except (ValueError, IndexError):
        return None
    if 0 <= day < len(state["days"]) and 0 <= index < len(state["days"][day]):
        return day, index
    return None


def start_choosing(state, action):
    """Handle 'choose:DAY:INDEX'. Returns what the page needs to show the options."""
    position = parse_position(action.split(":"), state)
    if position is None:
        return None
    day, index = position
    return {"day": day, "index": index, "options": find_alternatives(state, day, index)}


def apply_replace(state, action):
    """Handle 'replace:DAY:INDEX:ID'. Only places from the offered options are accepted."""
    parts = action.split(":")
    position = parse_position(parts, state)
    if position is None or len(parts) != 4:
        return False
    try:
        new_id = int(parts[3])
    except ValueError:
        return False
    day, index = position
    if new_id not in {o["id"] for o in find_alternatives(state, day, index)}:
        return False
    state["days"][day][index]["id"] = new_id
    return True