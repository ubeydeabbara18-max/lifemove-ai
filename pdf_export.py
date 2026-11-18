"""Create the PDF version of a plan (the "Download plan" button).

Uses the reportlab library and the DejaVu Sans font that is stored in static/fonts
(it contains Latin, Turkish and Arabic letters). Arabic text is prepared by arabic_text.py.
"""
import io
import os

from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from arabic_text import visual
from i18n import current_language, t

FONT_DIR = os.path.join(os.path.dirname(__file__), "static", "fonts")
NORMAL, BOLD = "DejaVu", "DejaVu-Bold"
NAVY, BLUE, GREY, LINE = (0.05, 0.14, 0.25), (0.11, 0.31, 0.85), (0.35, 0.41, 0.47), (0.85, 0.89, 0.92)
GREEN, RED = (0.08, 0.45, 0.23), (0.71, 0.14, 0.09)
MARGIN = 48
TOPICS_KEY = "interest_"


def _register_fonts():
    if NORMAL not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont(NORMAL, os.path.join(FONT_DIR, "DejaVuSans.ttf")))
        pdfmetrics.registerFont(TTFont(BOLD, os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")))


def money(value):
    return "{:,.0f} TL".format(value)


class Writer:
    """Writes lines of text down the pages, left to right or right to left."""

    def __init__(self, buffer, rtl, title):
        self.pdf = canvas.Canvas(buffer, pagesize=A4)
        self.pdf.setTitle(title)
        self.rtl = rtl
        self.width, self.height = A4
        self.y = self.height - MARGIN
        self.page_number = 1

    # ----- text helpers -----
    def prepare(self, text):
        return visual(text) if self.rtl else text

    def lines(self, text, font, size, max_width):
        """Split text into lines that fit max_width (cut on spaces, before reordering)."""
        result, current = [], ""
        for word in text.split():
            trial = (current + " " + word).strip()
            if current and pdfmetrics.stringWidth(self.prepare(trial), font, size) > max_width:
                result.append(current)
                current = word
            else:
                current = trial
        if current:
            result.append(current)
        return result or [""]

    def draw(self, text, font, size, color, indent=0, align=None, x_limit=None):
        """Draw one prepared line at the current height. align is 'start' or 'end'."""
        shown = self.prepare(text)
        self.pdf.setFont(font, size)
        self.pdf.setFillColorRGB(*color)
        width = pdfmetrics.stringWidth(shown, font, size)
        start_side = "right" if self.rtl else "left"
        side = start_side if align in (None, "start") else ("left" if self.rtl else "right")
        left_edge, right_edge = MARGIN, self.width - MARGIN
        if side == "right":
            self.pdf.drawString(right_edge - indent - width, self.y, shown)
        else:
            self.pdf.drawString(left_edge + indent, self.y, shown)

    # ----- layout -----
    def room(self, needed):
        if self.y - needed < MARGIN + 20:
            self.new_page()

    def new_page(self):
        self.footer()
        self.pdf.showPage()
        self.page_number += 1
        self.y = self.height - MARGIN

    def footer(self):
        self.pdf.setFont(NORMAL, 7.5)
        self.pdf.setFillColorRGB(*GREY)
        note = self.prepare(t("footer_note"))
        # the note is long: cut it into two lines if needed
        parts = self.lines(t("footer_note"), NORMAL, 7.5, self.width - 2 * MARGIN - 40)
        y = MARGIN - 14 + 9 * (len(parts) - 1)
        for part in parts:
            shown = self.prepare(part)
            w = pdfmetrics.stringWidth(shown, NORMAL, 7.5)
            self.pdf.drawString((self.width - w) / 2, y, shown)
            y -= 9
        label = "LifeMove AI  -  {}".format(self.page_number)
        w = pdfmetrics.stringWidth(label, NORMAL, 7.5)
        self.pdf.drawString(self.width - MARGIN - w, MARGIN - 34, label)

    def paragraph(self, text, font=NORMAL, size=10, color=NAVY, indent=0, gap=3, leading=1.35):
        max_width = self.width - 2 * MARGIN - indent
        for line in self.lines(text, font, size, max_width):
            self.room(size * leading)
            self.y -= size * leading
            self.draw(line, font, size, color, indent)
        self.y -= gap

    def row(self, label, value, bold=False, color=NAVY):
        font = BOLD if bold else NORMAL
        self.room(16)
        self.y -= 15
        self.draw(label, font, 10, color)
        self.draw(value, font, 10, color, align="end")
        self.y -= 3
        self.rule()

    def rule(self, color=LINE):
        self.pdf.setStrokeColorRGB(*color)
        self.pdf.setLineWidth(0.6)
        self.pdf.line(MARGIN, self.y, self.width - MARGIN, self.y)

    def gap(self, amount):
        self.y -= amount

    def finish(self):
        self.footer()
        self.pdf.save()


def stop_details(stop):
    parts = [t("d_duration") + ": " + t("d_minutes", n=stop["duration_min"])]
    if stop.get("rating"):
        rating = "★ {}".format(stop["rating"])
        if stop.get("rating_count"):
            rating += " ({})".format(t("d_reviews", n="{:,}".format(stop["rating_count"])))
        parts.append(t("d_rating") + ": " + rating)
    if stop.get("price_level"):
        parts.append(t("d_price") + ": " + "$" * stop["price_level"])
    if stop.get("topics"):
        names = [t(TOPICS_KEY + k) for k in stop["topics"]]
        parts.append(t("d_topics") + ": " + t("join_sep").join(names))
    return "  |  ".join(parts)


def build_pdf(trip, itinerary, budget, ai):
    """Return the PDF as bytes. `itinerary` stops must already have why/description/topics."""
    _register_fonts()
    rtl = current_language() == "ar"
    city = t("city_" + trip["destination"])
    title = t("plan_title", city=city)
    buffer = io.BytesIO()
    w = Writer(buffer, rtl, "LifeMove AI - " + title)

    interests = t("join_sep").join(t("interest_" + i) for i in trip["interests"])

    w.paragraph("LifeMove AI", BOLD, 9, BLUE, gap=0)
    w.paragraph(title, BOLD, 20, NAVY, gap=4, leading=1.25)
    w.paragraph(t("plan_summary", days=trip["days"], travelers=trip["travelers"],
                  budget="{:,.0f}".format(trip["budget"]), interests=interests),
                NORMAL, 9.5, GREY, gap=8)

    # ----- cost -----
    tot = budget["totals"]
    w.paragraph(t("b_title"), BOLD, 12, NAVY, gap=2)
    w.rule()
    w.row(t("b_activities"), money(tot["activities"]))
    w.row(t("b_food"), money(tot["food"]))
    w.row(t("b_transport"), money(tot["transport"]))
    w.row(t("b_total", n=trip["travelers"]), money(tot["total"]), bold=True)
    w.row(t("b_budget"), money(budget["budget"]))
    w.gap(6)
    if budget["over_budget"]:
        if tot["food"] >= tot["activities"] and tot["food"] >= tot["transport"]:
            hint = t("b_hint_food")
        elif tot["activities"] >= tot["transport"]:
            hint = t("b_hint_activities")
        else:
            hint = t("b_hint_transport")
        w.paragraph(t("b_over", amount="{:,.0f}".format(-budget["difference"])) + " " + hint,
                    BOLD, 10, RED)
    else:
        w.paragraph(t("b_ok", amount="{:,.0f}".format(budget["difference"])), BOLD, 10, GREEN)
    fare_note = t("b_note_1", fare=budget["transit_fare"], label=t(budget["fare_label"]),
                  valid=(t("b_valid_from", date=budget["fare_valid_from"]) if budget["fare_valid_from"] else ""),
                  unverified=("" if budget["fare_verified"] else t("b_unverified")))
    w.paragraph(fare_note + " " + t("b_note_2"), NORMAL, 8, GREY, gap=8)

    # ----- how the plan was built -----
    w.paragraph(t("plan_ai_title"), BOLD, 11, BLUE, gap=1)
    w.paragraph(t("plan_ai_text", match=ai["match"], interests=interests,
                  wi=ai["weights"]["interest"], wb=ai["weights"]["budget"],
                  wp=ai["weights"]["popularity"]), NORMAL, 9, NAVY, gap=10)

    # ----- days -----
    for day, cost in zip(itinerary, budget["days"]):
        w.room(90)
        w.gap(6)
        w.paragraph(t("day_n", n=day["day"]), BOLD, 14, NAVY, gap=0)
        w.rule(BLUE)
        w.gap(2)
        for number, stop in enumerate(day["stops"], start=1):
            travel = stop.get("travel_from_previous")
            if travel and travel["minutes"] > 0:
                w.paragraph(t("travel_line", mode=t("mode_" + travel["mode"]),
                              minutes=travel["minutes"], km=travel["km"]),
                            NORMAL, 8, GREY, indent=20, gap=0)
            w.room(95)
            w.gap(5)
            price = t("free") if not stop["price_tl"] else t("per_person", price="{:,.0f}".format(stop["price_tl"]))
            w.paragraph("{}.  {} - {}   {}".format(number, stop["start"], stop["end"],
                                                   t("cat_" + stop["category"])),
                        NORMAL, 8.5, GREY, gap=0)
            w.paragraph(stop["name"], BOLD, 11, NAVY, indent=0, gap=0)
            w.paragraph("{}  |  {}".format(stop["area"], price), NORMAL, 9, GREY, gap=0)
            if stop.get("description"):
                w.paragraph(stop["description"], NORMAL, 9.5, NAVY, gap=0)
            if stop.get("why"):
                w.paragraph(t("why_label") + " " + stop["why"], NORMAL, 8.5, BLUE, gap=0)
            w.paragraph(stop_details(stop), NORMAL, 8, GREY, gap=2)
            w.rule()
        w.gap(4)
        w.paragraph(t("day_footer", minutes=day["travel_minutes"], cost="{:,.0f}".format(cost["total"])),
                    BOLD, 9.5, NAVY, gap=8)

    w.finish()
    return buffer.getvalue()
