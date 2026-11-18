"""Language support: English (default), Turkish and Arabic.

The chosen language is kept in a small cookie ("lang"). Nothing else about
the visitor is stored.
"""
from flask import g, request

from assistant import CHIPS
from translations import TEXT

LANGUAGES = {"en": "English", "tr": "Türkçe", "ar": "العربية"}
DEFAULT_LANGUAGE = "en"
RTL_LANGUAGES = {"ar"}

COOKIE_NAME = "lang"
COOKIE_MAX_AGE = 60 * 60 * 24 * 365

# Pages that can be opened again with a plain GET after switching language.
SAFE_NEXT_PAGES = {"/", "/limitations"}


def current_language():
    try:
        return g.get("lang", DEFAULT_LANGUAGE)
    except RuntimeError:  # used outside a web request (tests, scripts)
        return DEFAULT_LANGUAGE


def t(key, **values):
    """Text for `key` in the current language (English if it is missing)."""
    text = TEXT.get(current_language(), {}).get(key)
    if text is None:
        text = TEXT[DEFAULT_LANGUAGE].get(key, key)
    return text.format(**values) if values else text


def safe_next(path):
    return path if path in SAFE_NEXT_PAGES else "/"


def set_language_cookie(response, code):
    response.set_cookie(
        COOKIE_NAME, code, max_age=COOKIE_MAX_AGE,
        samesite="Lax", httponly=True, secure=request.is_secure,
    )
    return response


def register_language(app):
    @app.before_request
    def pick_language():
        code = request.cookies.get(COOKIE_NAME, DEFAULT_LANGUAGE)
        g.lang = code if code in LANGUAGES else DEFAULT_LANGUAGE

    @app.context_processor
    def language_context():
        lang = current_language()
        return {
            "t": t,
            "lang": lang,
            "text_dir": "rtl" if lang in RTL_LANGUAGES else "ltr",
            "languages": LANGUAGES,
            "assistant_chips": CHIPS,
        }
