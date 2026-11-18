"""Information page (limitations) and friendly error pages."""
from flask import render_template

from i18n import t

ERROR_CODES = (404, 405, 500)


def register_info_pages(app):
    @app.route("/limitations")
    def limitations():
        return render_template("limitations.html")

    def show_error(error):
        code = getattr(error, "code", 500)
        if code not in ERROR_CODES:
            code = 500
        page = render_template(
            "error.html",
            title=t(f"err{code}_title"),
            message=t(f"err{code}_text"),
            code=code,
        )
        return page, code

    for code in ERROR_CODES:
        app.register_error_handler(code, show_error)