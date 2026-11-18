"""Prepare Arabic text for a PDF library that draws characters left to right.

A PDF library does not join Arabic letters or reverse right-to-left text by
itself, so this small module does both:
1. shape()   - choose the right form of each letter (start, middle, end, alone).
2. visual()  - reorder the text so it can be drawn from left to right.
Numbers and Latin words (such as place names) keep their own left-to-right order.
"""
import unicodedata

DIACRITICS = set(range(0x064B, 0x0660)) | {0x0670}
ARABIC_RANGES = ((0x0600, 0x06FF), (0x0750, 0x077F), (0xFB50, 0xFDFF), (0xFE70, 0xFEFF))
ALEF_FORMS = {"ا", "آ", "أ", "إ"}
LAM = "ل"
MIRROR = str.maketrans("()[]<>", ")(][><")
NUMBER_JOINERS = set(",.:/%-'’&+")


def _build_tables():
    forms, ligatures = {}, {}
    for cp in list(range(0xFB50, 0xFE00)) + list(range(0xFE70, 0xFF00)):
        decomposition = unicodedata.decomposition(chr(cp))
        if not decomposition.startswith("<"):
            continue
        kind, *codes = decomposition.split()
        kind = kind.strip("<>")
        if kind not in ("isolated", "initial", "medial", "final"):
            continue
        chars = "".join(chr(int(c, 16)) for c in codes)
        if len(chars) == 1:
            forms.setdefault(chars, {})[kind] = chr(cp)
        elif chars[0] == LAM and chars[1] in ALEF_FORMS:
            ligatures.setdefault(chars, {})[kind] = chr(cp)
    return forms, ligatures


FORMS, LIGATURES = _build_tables()


def is_arabic(ch):
    code = ord(ch)
    return any(low <= code <= high for low, high in ARABIC_RANGES)


def _joins_next(ch):
    """Letter that connects to the letter after it."""
    return "initial" in FORMS.get(ch, {})


def _joins_prev(ch):
    """Letter that can connect to the letter before it."""
    return "final" in FORMS.get(ch, {})


def shape(text):
    text = "".join(c for c in text if ord(c) not in DIACRITICS)
    out = []
    i = 0
    while i < len(text):
        ch = text[i]
        if ch not in FORMS:
            out.append(ch)
            i += 1
            continue
        before = text[i - 1] if i > 0 else ""
        connect_prev = bool(before) and _joins_next(before) and _joins_prev(ch)
        nxt = text[i + 1] if i + 1 < len(text) else ""
        if ch == LAM and nxt in ALEF_FORMS and (ch + nxt) in LIGATURES:
            lig = LIGATURES[ch + nxt]
            out.append(lig["final"] if connect_prev and "final" in lig else lig["isolated"])
            i += 2
            continue
        connect_next = bool(nxt) and _joins_next(ch) and _joins_prev(nxt)
        if connect_prev and connect_next:
            kind = "medial"
        elif connect_prev:
            kind = "final"
        elif connect_next:
            kind = "initial"
        else:
            kind = "isolated"
        out.append(FORMS[ch].get(kind, FORMS[ch].get("isolated", ch)))
        i += 1
    return "".join(out)


def _kind(text, i):
    ch = text[i]
    if is_arabic(ch):
        return "R"
    if ch.isalnum():
        return "L"
    if ch in NUMBER_JOINERS and 0 < i < len(text) - 1:
        if text[i - 1].isalnum() and not is_arabic(text[i - 1]) and text[i + 1].isalnum():
            return "L"
    return "N"


def visual(text):
    """Shape the text and return it in the order it must be drawn (left to right)."""
    text = shape(text)
    kinds = [_kind(text, i) for i in range(len(text))]
    # neutral characters between two left-to-right characters stay left to right;
    # everywhere else they follow the paragraph direction (right to left)
    i = 0
    while i < len(text):
        if kinds[i] != "N":
            i += 1
            continue
        j = i
        while j < len(text) and kinds[j] == "N":
            j += 1
        left = kinds[i - 1] if i > 0 else "R"
        right = kinds[j] if j < len(text) else "R"
        fill = "L" if left == "L" and right == "L" else "R"
        for k in range(i, j):
            kinds[k] = fill
        i = j
    runs = []
    for ch, kind in zip(text, kinds):
        if runs and runs[-1][0] == kind:
            runs[-1][1].append(ch)
        else:
            runs.append((kind, [ch]))
    pieces = []
    for kind, chars in reversed(runs):
        piece = "".join(chars)
        pieces.append(piece[::-1].translate(MIRROR) if kind == "R" else piece)
    return "".join(pieces)
