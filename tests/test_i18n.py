import re

import pytest

from app import app
from translations import TEXT

PLAN_FORM = {"destination": "Antalya", "days": "2", "travelers": "2",
             "budget": "12000", "interests": ["history", "food"]}


def test_every_text_exists_in_all_languages():
    english = set(TEXT["en"])
    for code in ("tr", "ar"):
        assert set(TEXT[code]) == english, code
        assert all(TEXT[code][k].strip() for k in english), code


def test_english_is_the_default_language():
    r = app.test_client().get("/limitations")
    assert b'lang="en"' in r.data and b'dir="ltr"' in r.data
    assert b"Prices and costs" in r.data


@pytest.mark.parametrize("code,word", [("tr", "Fiyatlar ve maliyetler"),
                                       ("ar", "الأسعار والتكاليف")])
def test_language_cookie_changes_the_page(code, word):
    client = app.test_client()
    client.set_cookie("lang", code)
    assert word in client.get("/limitations").get_data(as_text=True)


def test_arabic_page_is_right_to_left():
    client = app.test_client()
    client.set_cookie("lang", "ar")
    assert b'dir="rtl"' in client.get("/limitations").data


def test_switching_language_sets_the_cookie_and_goes_back():
    client = app.test_client()
    r = client.post("/language", data={"lang": "tr", "next": "/limitations"})
    assert r.status_code == 302 and r.headers["Location"].endswith("/limitations")
    assert "lang=tr" in r.headers["Set-Cookie"]
    assert b"Fiyatlar" in client.get("/limitations").data


def test_unknown_language_is_ignored():
    r = app.test_client().post("/language", data={"lang": "xx", "next": "/"})
    assert "Set-Cookie" not in r.headers


@pytest.mark.parametrize("target", ["https://evil.example", "//evil.example", "/plan"])
def test_unsafe_next_goes_home(target):
    r = app.test_client().post("/language", data={"lang": "en", "next": target})
    assert r.headers["Location"] in ("/", "http://localhost/")


def test_switching_on_a_plan_page_keeps_the_plan():
    client = app.test_client()
    page = client.post("/plan", data=PLAN_FORM).get_data(as_text=True)
    state = re.search(r"name=\"state\" value='(.*?)'", page).group(1)
    r = client.post("/language", data={"lang": "ar", "state": state})
    html = r.get_data(as_text=True)
    assert r.status_code == 200 and 'dir="rtl"' in html
    assert "Hadrian" in html


def test_error_page_is_translated():
    client = app.test_client()
    client.set_cookie("lang", "tr")
    r = client.get("/no-such-page")
    assert r.status_code == 404 and "Sayfa bulunamadı" in r.get_data(as_text=True)
    

def test_form_is_translated():
    client = app.test_client()
    client.set_cookie("lang", "tr")
    html = client.get("/").get_data(as_text=True)
    assert "Gezinizi planlayın" in html and "Tarih" in html and "window.I18N" in html


def test_validation_message_is_translated():
    client = app.test_client()
    client.set_cookie("lang", "ar")
    r = client.post("/plan", data={"destination": "Antalya", "days": "3", "travelers": "2",
                                   "budget": "5000", "interests": ["history"]})
    html = r.get_data(as_text=True)
    assert r.status_code == 400 and "أنطاليا" in html and "الحد الأقصى" in html


def test_every_key_used_in_templates_and_validation_exists():
    import glob
    import re as regex
    used = set()
    for path in glob.glob("templates/*.html"):
        used |= set(regex.findall(r"(?<![\w.])t\('(\w+)'\s*[,)]", open(path, encoding="utf-8").read()))
    used |= set(regex.findall(r'"(err_\w+)"', open("validation.py", encoding="utf-8").read()))
    assert used, "no keys found"
    assert not used - set(TEXT["en"]), used - set(TEXT["en"])