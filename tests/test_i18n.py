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


def test_every_place_has_a_turkish_and_arabic_description():
    import csv
    from place_text import DESCRIPTIONS
    with open("data/places.csv", newline="", encoding="utf-8-sig") as f:
        names = {row["name"] for row in csv.DictReader(f)}
    assert names == set(DESCRIPTIONS)
    assert all(tr.strip() and ar.strip() for tr, ar in DESCRIPTIONS.values())


@pytest.mark.parametrize("code,cost,desc", [
    ("tr", "Tahmini maliyet", "Eski şehrin girişinde"),
    ("ar", "التكلفة المقدّرة", "بوابة رومانية"),
])
def test_plan_page_is_translated(code, cost, desc):
    client = app.test_client()
    client.set_cookie("lang", code)
    html = client.post("/plan", data=PLAN_FORM).get_data(as_text=True)
    assert cost in html and desc in html
    assert "Hadrian" in html and "Kaleici Old Town" in html   # names are not translated
    assert "Estimated cost" not in html and "Why:" not in html


def test_plan_page_in_english_is_unchanged():
    html = app.test_client().post("/plan", data=PLAN_FORM).get_data(as_text=True)
    assert "Estimated cost" in html and "Why:" in html and "Roman triple-arched gate" in html


@pytest.mark.parametrize("code", ["en", "tr", "ar"])
def test_editing_keeps_the_language(code):
    client = app.test_client()
    client.set_cookie("lang", code)
    page = client.post("/plan", data=PLAN_FORM).get_data(as_text=True)
    state = re.search(r"name=\"state\" value='(.*?)'", page).group(1)
    r = client.post("/edit", data={"state": state, "action": "choose:0:2"})
    assert r.status_code == 200 and b"opt_" not in r.data and b"{" not in re.sub(
        rb"<script.*?</script>|value='.*?'", b"", r.data, flags=re.S)


@pytest.mark.parametrize("code,word", [("en", "How LifeMove AI chooses your places"),
                                       ("tr", "LifeMove AI yerleri nasıl seçer"),
                                       ("ar", "كيف يختار LifeMove AI أماكنك")])
def test_home_page_explains_the_ai_and_privacy(code, word):
    client = app.test_client()
    client.set_cookie("lang", code)
    html = client.get("/").get_data(as_text=True)
    assert word in html and "50%" in html and "30%" in html and "20%" in html
    assert "privacy" in html.lower() or "gizli" in html or "خاصة" in html


@pytest.mark.parametrize("code,word", [("en", "How this plan was built"),
                                       ("tr", "Bu plan nasıl oluşturuldu"),
                                       ("ar", "كيف بُنيت هذه الخطة")])
def test_plan_page_shows_how_it_was_built(code, word):
    client = app.test_client()
    client.set_cookie("lang", code)
    html = client.post("/plan", data=PLAN_FORM).get_data(as_text=True)
    assert word in html and 'class="meter"' in html


def test_pages_load_no_external_fonts():
    html = app.test_client().get("/").get_data(as_text=True)
    assert "fonts.googleapis" not in html and "fonts.gstatic" not in html


@pytest.mark.parametrize("code,word", [("en", "Suggested time"), ("tr", "Önerilen süre"), ("ar", "المدة المقترحة")])
def test_stop_details_are_translated(code, word):
    client = app.test_client()
    client.set_cookie("lang", code)
    html = client.post("/plan", data=PLAN_FORM).get_data(as_text=True)
    assert 'class="more"' in html and word in html


def test_no_zero_minute_travel_lines():
    html = app.test_client().post("/plan", data=PLAN_FORM).get_data(as_text=True)
    assert "0 min (0.0 km)" not in html


@pytest.mark.parametrize("code,word", [("en", "Download plan (PDF)"), ("tr", "Planı indir (PDF)"), ("ar", "تنزيل الخطة (PDF)")])
def test_plan_page_has_pdf_button(code, word):
    client = app.test_client()
    client.set_cookie("lang", code)
    html = client.post("/plan", data=PLAN_FORM).get_data(as_text=True)
    assert 'id="pdf-btn"' in html and word in html


def test_home_page_has_no_pdf_button():
    assert 'id="pdf-btn"' not in app.test_client().get("/").get_data(as_text=True)


def _state_of(client):
    import html
    page = client.post("/plan", data=PLAN_FORM).get_data(as_text=True)
    return html.unescape(re.search(r"name=\"state\" value='(.*?)'", page).group(1))


@pytest.mark.parametrize("code", ["en", "tr", "ar"])
def test_pdf_download_works_in_every_language(code):
    client = app.test_client()
    client.set_cookie("lang", code)
    response = client.post("/pdf", data={"state": _state_of(client)})
    assert response.status_code == 200
    assert response.headers["Content-Type"] == "application/pdf"
    assert "attachment" in response.headers["Content-Disposition"]
    assert response.data.startswith(b"%PDF") and len(response.data) > 5000


def test_pdf_without_a_plan_goes_back_home():
    response = app.test_client().post("/pdf", data={})
    assert response.status_code == 302


def test_arabic_letters_are_joined_for_the_pdf():
    from arabic_text import shape, visual
    assert shape("بي") == "ﺑﻲ"          # beginning form + final form
    assert shape("لا") == "ﻻ"                # lam-alef ligature
    assert visual("abc 12") == "abc 12"           # Latin text keeps its order


@pytest.mark.parametrize("code", ["en", "tr", "ar"])
def test_every_suggested_question_gets_its_own_answer(code):
    from assistant import TOPICS
    from translations import TEXT
    client = app.test_client()
    client.set_cookie("lang", code)
    for topic in TOPICS:
        reply = client.post("/ask", json={"question": TEXT[code]["q_" + topic]}).get_json()
        assert reply["topic"] == topic
        assert reply["answer"] == TEXT[code]["a_" + topic]


def test_assistant_understands_other_languages_and_answers_in_the_site_language():
    client = app.test_client()
    client.set_cookie("lang", "tr")
    reply = client.post("/ask", json={"question": "كم تكلف الرحلة؟"}).get_json()
    assert reply["topic"] == "cost" and "tahmin" in reply["answer"].lower()


def test_assistant_unknown_question_and_bad_input():
    client = app.test_client()
    assert client.post("/ask", json={"question": "xyzzy plugh"}).get_json()["topic"] is None
    assert client.post("/ask", data="not json").status_code == 200
    assert client.post("/ask", json={"question": 123}).status_code == 200


def test_assistant_is_on_every_page():
    client = app.test_client()
    assert 'id="assistant-toggle"' in client.get("/").get_data(as_text=True)
    assert 'id="assistant-toggle"' in client.get("/limitations").get_data(as_text=True)
    assert 'id="assistant-toggle"' in client.post("/plan", data=PLAN_FORM).get_data(as_text=True)


@pytest.mark.parametrize("text,topic", [("مرحبا", "hello"), ("Hello", "hello"), ("Merhaba", "hello"),
                                        ("شكراً", "thanks"), ("teşekkürler", "thanks"), ("this", None)])
def test_assistant_greetings_and_thanks(text, topic):
    reply = app.test_client().post("/ask", json={"question": text}).get_json()
    assert reply["topic"] == topic


@pytest.mark.parametrize("code,word", [("en", "Open in Google Maps"), ("tr", "Google Haritalar'da aç"),
                                       ("ar", "افتح في خرائط جوجل")])
def test_places_link_to_google_maps(code, word):
    client = app.test_client()
    client.set_cookie("lang", code)
    html = client.post("/plan", data=PLAN_FORM).get_data(as_text=True)
    import html as html_lib
    assert "google.com/maps/search/?api=1&amp;query=" in html
    assert "%2C%20Antalya" in html or "%2C%20Istanbul" in html
    assert word in html_lib.unescape(html) and "openMaps" in html
