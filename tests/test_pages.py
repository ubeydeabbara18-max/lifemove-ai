from app import app


def test_home_page_opens():
    assert app.test_client().get("/").status_code == 200


def test_limitations_page_opens():
    r = app.test_client().get("/limitations")
    assert r.status_code == 200
    assert b"Limitations" in r.data


def test_unknown_page_gives_404():
    assert app.test_client().get("/no-such-page").status_code == 404


def test_get_on_plan_gives_405():
    assert app.test_client().get("/plan").status_code == 405


def test_bad_edit_state_redirects_home():
    r = app.test_client().post("/edit", data={"state": "garbage", "action": "remove:0:0"})
    assert r.status_code == 302