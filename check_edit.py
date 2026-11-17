import html
import json
import re

import app

client = app.app.test_client()

form = {
    "destination": "Istanbul", "days": "2", "travelers": "3",
    "budget": "8000", "interests": ["history", "food"],
}
page = client.post("/plan", data=form).get_data(as_text=True)
print("1) /plan total: - check_edit.py:14", re.findall(r"Total for.*?([\d,]+) TL", page))

match = re.search(r"name=\"state\" value='([^']*)'", page)
print("2) state found in page: - check_edit.py:17", bool(match))
state_text = html.unescape(match.group(1))
state = json.loads(state_text)
print("stops on day 1 before: - check_edit.py:20", len(state["days"][0]))

response = client.post("/edit", data={"state": state_text, "action": "remove:0:4"})
page2 = response.get_data(as_text=True)
print("3) /edit status: - check_edit.py:24", response.status_code)
print("total after remove: - check_edit.py:25", re.findall(r"Total for.*?([\d,]+) TL", page2))
state2 = json.loads(html.unescape(re.search(r"name=\"state\" value='([^']*)'", page2).group(1)))
print("stops on day 1 after: - check_edit.py:27", len(state2["days"][0]))