"""Information page (limitations) and friendly error pages."""
from flask import render_template

MESSAGES = {
    404: ("Page not found", "The page you are looking for does not exist."),
    405: ("This page cannot be opened directly", "Please start from the trip form."),
    500: ("Something went wrong", "An unexpected error happened. Please try again."),
}


def register_info_pages(app):
    @app.route("/limitations")
    def limitations():
        return render_template("limitations.html")

    def show_error(error):
        code = getattr(error, "code", 500)
        title, message = MESSAGES.get(code, MESSAGES[500])
        page = render_template("error.html", title=title, message=message, code=code)
        return page, code

    for code in MESSAGES:
        app.register_error_handler(code, show_error)