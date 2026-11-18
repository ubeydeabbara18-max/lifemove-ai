"""The question assistant: answers questions about the website with ready-made answers.

It is rule based, like the rest of LifeMove AI. The words of the question are
compared with a list of keywords for each topic (English, Turkish and Arabic),
and the topic with the most matching keywords gives the answer. Nothing is stored.
"""
import re

# topic -> keywords. They are normalised below, so accents and Arabic letter variants do not matter.
TOPICS = {
    "how": ["how does it work", "how do you choose", "how does lifemove", "how are places", "choose places",
            "select places", "recommend", "algorithm", "scoring", "how is the plan", "nasil calis",
            "nasil sec", "nasil olustur", "algoritma", "yerleri nasil", "oneri", "كيف يعمل", "كيف تختار",
            "كيف يختار", "كيف تم", "كيف بنيت", "الخوارزمي", "اختيار الاماكن", "التوصي", "كيف يتم اختيار"],
    "ai": ["artificial", "real ai", "chatgpt", "machine learning", "chatbot", "intelligen", " ai ", "yapay zeka",
           "yapay zek", "makine ogren", "akilli", "ذكاء", "الذكاء", "روبوت", "شات", "ذكي"],
    "cost": ["cost", "price", "how much", "expens", "total", "spend", "calculated", "maliyet", "fiyat",
             "ne kadar", "ucret", "harca", "toplam", "hesapl", "التكلف", "تكلف", "سعر", "اسعار", "كم يكلف",
             "الاجمالي", "المصاريف", "الثمن", "تحسب", "تحسب"],
    "privacy": ["privacy", "personal", "my data", "safe", "secure", "store", "tracking", "cookie", "gizlilik",
                "kisisel", "veri", "guvenli", "sakla", "cerez", "خصوصي", "بيانات", "شخصي", "آمن", "امن", "محفوظ",
                "تخزين", "تتبع", "الكوكيز"],
    "cities": ["which cit", "cities", "destination", "istanbul", "antalya", "other city", "more cities",
               "hangi sehir", "sehirler", "destinasyon", "baska sehir", "اي مدين", "ما المدن", "المدن", "وجهه",
               "اسطنبول", "انطاليا", "مدينه اخرى", "مدن"],
    "edit": ["edit", "change my", "replace", "remove", "move", "swap", "delete", "modify", "reorder", "duzenle",
             "degistir", "kaldir", "tasi", "yer degis", "تعديل", "عدل", "استبدل", "احذف", "حذف", "انقل",
             "ازاله", "غير خطتي", "تغيير الخطه"],
    "pdf": ["pdf", "download", "print", "export", "save plan", "indir", "yazdir", "dosya", "تنزيل", "نزل",
            "طباع", "ملف", "تحميل", "حفظ الخطه"],
    "language": ["language", "change the language", "dili degistir", "dil degistir", "dili nasil", "english", "turkish", "arabic", "translate", " dil ", "dili", "turkce", "arapca",
                 "ingilizce", "cevir", "لغه", "اللغه", "العربي", "التركي", "الانجليزي", "ترجم", "لغت"],
    "over": ["over budget", "over my budget", "above my budget", "exceed", "not enough", "too expensive", "cheaper", "lower the cost", "reduce",
             "save money", "butce asil", "butcemi asi", " asti ", "asiyor", "yetmiyor", "pahali", "ucuz", "dusur", "azalt",
             "tasarruf", "تجاوز", "غالي", "ارخص", "تقليل", "خفض", "لا تكفي", "توفير", "اوفر"],
    "accuracy": ["accurate", "correct", "reliable", "estimate", "verified", "source", "up to date", "rating",
                 "review", "opening hours", "dogru", "guvenilir", "tahmin", "kaynak", "guncel", "puan",
                 "yorum", "calisma saat", "دقيق", "دقه", "موثوق", "تقدير", "مصدر", "محدث", "تقييم", "مراجع",
                 "ساعات العمل", "صحيح"],
    "interests": ["interest", "hobby", "prefer", "categor", "ilgi", "kategori", "tercih", "hobi", "اهتمام",
                  "فئات", "تصنيف"],
    "limits": ["how many days", "how many people", "travelers", "travellers", "maximum", "limit", "kac gun",
               "kac kisi", "yolcu", "maksimum", "sinir", "كم يوم", "كم مسافر", "عدد الايام", "مسافر", "الحد",
               "اسبوع", "كم شخص"],
    "map": ["map", "route", "directions", "navigation", "marker", "harita", "rota", "yol tarifi", "isaret",
            "خريط", "مسار", "اتجاهات", "علامه", "الخرائط"],
    "transport": ["travel time", "walk", "transit", "bus", "metro", "tram", "how long", "distance", "transport",
                  "seyahat suresi", "yuru", "toplu tasima", "otobus", "tramvay", "mesafe", "ulasim",
                  "وقت التنقل", "مشي", "مواصلات", "باص", "مترو", "ترام", "مسافه", "نقل عام", "تنقل"],
    "about": ["who made", "who created", "who built", "university", "graduation", "developer", "about the",
              "kim yapti", "universite", "mezuniyet", "gelistirici", "hakkinda", "من صنع", "من طور", "من انشا",
              "جامعه", "تخرج", "عن الموقع", "المطور", "مشروع"],
}

# Short social messages (they are not topics with a suggested question).
SOCIAL = {
    "hello": ["hello", " hi ", "hey", "merhaba", "selam", "gunaydin", "مرحبا", "اهلا", "السلام عليكم", "سلام", "هلا"],
    "thanks": ["thank", "tesekkur", "sagol", "شكرا", "يعطيك العافيه"],
}

# Questions shown as buttons.
CHIPS = ["how", "cost", "privacy", "edit"]

_ARABIC_MARKS = re.compile("[ً-ٰٟـ]")
_REPLACE = str.maketrans({
    "أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه", "ؤ": "و", "ئ": "ي",
    "ı": "i", "İ": "i", "ş": "s", "Ş": "s", "ğ": "g", "Ğ": "g", "ü": "u", "Ü": "u",
    "ö": "o", "Ö": "o", "ç": "c", "Ç": "c", "â": "a", "î": "i", "û": "u",
})


def normalize(text):
    text = _ARABIC_MARKS.sub("", text or "").translate(_REPLACE).lower()
    text = re.sub(r"[^\w\s]", " ", text)
    return " " + re.sub(r"\s+", " ", text).strip() + " "


KEYWORDS = {topic: [normalize(k).strip() if not k.startswith(" ") else normalize(k)
                    for k in words] for topic, words in TOPICS.items()}


def find_topic(question):
    """Return the topic id that best matches the question, or None."""
    q = normalize(question[:300])
    best, best_score = None, 0
    for topic, words in KEYWORDS.items():
        score = sum(len(w.strip()) for w in words if w and w in q)  # longer matches count more
        if score > best_score:
            best, best_score = topic, score
    if best is None:
        for name, words in SOCIAL.items():
            if any((normalize(w) if w.startswith(" ") else normalize(w).strip()) in q for w in words):
                return name
    return best
