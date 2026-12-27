# -*- coding: utf-8 -*-
"""Shared metadata for the full Persian translation of
'The Art of Exploit Development, 2nd Edition'.

Translation files live in _src_dev/translation/<unit>.md and are produced from
the author's PDF.  The author explicitly permits copying and translating the
book with attribution (page 2 of the PDF):

    "Copying, translating, and using this content on any website or platform
     is permitted, provided that the author's name is credited. ..."

COMPLETE_UNITS lists the units whose translation is verified complete against
the available source text.  Units with files that are still in progress are
not published as finished pages.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRANS_DIR = ROOT / "_src_dev" / "translation"

AUTHOR = "Ayukotsu Tenryoku Kazama"
BOOK_EN = "The Art of Exploit Development"
EDITION_EN = "2nd Edition"
SUBTITLE_EN = "A Practical Guide to Building Exploits for Modern Systems"
TAGLINE_EN = "From Memory Corruption to Kernel Privilege Escalation"

PERMISSION_EN = (
    "Copying, translating, and using this content on any website or platform "
    "is permitted, provided that the author's name is credited. You are free to "
    "copy or translate it anywhere, as long as you include the author's name. "
    "This is a gift for all cybersecurity enthusiasts."
)
PERMISSION_FA = (
    "کپی کردن، ترجمه کردن و استفاده از این محتوا در هر وب‌سایت یا بستر دیگر "
    "مجاز است، به شرط آن‌که نام نویسنده ذکر شود. شما آزادید آن را در هر جا کپی "
    "یا ترجمه کنید، تا زمانی که نام نویسنده را بیاورید. این هدیه‌ای است برای "
    "همهٔ علاقه‌مندان امنیت سایبری."
)

# Part divider pages of the PDF (PDF pages 16, 92, 184, 266, 364, 458, 558).
DIVIDER_EN = {
    1: "What exploitation means in an era of hardware-enforced control flow, memory tagging, and ubiquitous sandboxing — and the lab, architecture, and reversing skills the rest of the book assumes.",
    2: "The durable bug classes — stack, integer, format string, and the code-reuse techniques that replaced injected shellcode once the stack stopped being executable.",
    3: "ASLR, canaries, CFI, and the hardware defenses — CET, PAC, MTE — that define the current arms race, with the leak-and-bypass patterns that get around them.",
    4: "How modern allocators really lay out memory, and how use-after-free, type confusion, and allocator metadata corruption become arbitrary read and write.",
    5: "The most hardened userland target on earth: JavaScript engine internals, JIT type-confusion primitives, escaping the V8 sandbox, and breaking out of the renderer.",
    6: "Crossing the user/kernel boundary on modern Linux and Windows: allocator internals, contemporary bug classes and target objects, cross-cache attacks, and defeating VBS/HVCI.",
    7: "Finding the bugs: coverage-guided and structure-aware fuzzing, static and variant analysis, symbolic execution, patch diffing, and turning a crash into a reliable full chain.",
}
DIVIDER_FA = {
    1: "معنای بهره‌کشی در عصر جریان کنترل اعمال‌شده با سخت‌افزار، برچسب‌گذاری حافظه و جعبه‌های شنی همه‌جا حاضر — و مهارت‌های آزمایشگاه، معماری و مهندسی معکوس که بقیهٔ کتاب فرض می‌کند.",
    2: "رده‌های ماندگار باگ — پشته، عدد صحیح، قالب رشته — و تکنیک‌های کدگزینی که پس از غیراجرایی‌شدن پشته جای شل‌کد تزریقی را گرفتند.",
    3: "ASLR، قناری‌ها، CFI و دفاع‌های سخت‌افزاری — CET، PAC، MTE — که مسابقهٔ تسلیحات کنونی را تعریف می‌کنند، همراه با الگوهای نشت و دورزدن که از آن‌ها عبور می‌کنند.",
    4: "این‌که تخصیص‌دهنده‌های مدرن حافظه را واقعاً چگونه می‌چینند، و چگونه استفادهٔ پس از آزادسازی، سردرگمی نوع و خرابی فرادادهٔ تخصیص‌دهنده به خواندن و نوشتن دلخواه تبدیل می‌شوند.",
    5: "سخت‌شده‌ترین هدف فضای کاربر روی زمین: درون موتور جاوااسکریپت، اولیه‌های سردرگمی نوع JIT، فرار از جعبهٔ شنی V8 و شکستن حصار رندرر.",
    6: "عبور از مرز کاربر/هسته در لینوکس و ویندوز مدرن: درون تخصیص‌دهنده، رده‌های باگ و اشیای هدف معاصر، حمله‌های میان‌کشی (cross-cache) و شکست VBS/HVCI.",
    7: "یافتن باگ‌ها: فازینگ پوشش‌محور و ساختارآگاه، تحلیل ایستا و گونه‌یابی، اجرای نمادین، مقایسهٔ وصله، و تبدیل یک کرش به یک زنجیرهٔ کامل قابل‌اتکا.",
}

# Units whose translation is verified complete.  Updated as each unit is
# checked against the source PDF text.
COMPLETE_UNITS = {
    "front",
    "01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12", "13", "14", "15",
    "16", "17", "18", "19", "20", "21", "22", "23", "24", "25", "26", "27", "28", "29", "30",
    "31", "32", "33", "34",
    "appendix-a", "appendix-b", "appendix-c", "appendix-d", "appendix-e",
}

# Source-PDF defects / notes shown on the translated page.
SOURCE_NOTES = {
    "12": "در فایل PDF منبع، متن فصل ۱۲ در پایان صفحهٔ ۲۴۰ چاپی و در میانهٔ کد reuse.c قطع می‌شود و ادامهٔ کد و بخش‌های پایانی در فایل موجود نیست. این ترجمه تمام متن موجود در PDF را پوشش می‌دهد.",
    "03": "در فایل PDF منبع، صفحهٔ ۷۶ چاپی (صفحهٔ ۷۷ فایل) خالی است؛ ادامهٔ لیستینگ ۳-۱، بدنهٔ بخش «حافظهٔ مجازی، امتیاز و فضای آدرس» و بخش‌های «عمیق‌تر» و «تمرین‌ها» در فایل منبع موجود نیست. این ترجمه تمام متن موجود در PDF را پوشش می‌دهد.",
    "06": "متن فصل ۶ در فایل PDF منبع در میانهٔ لیستینگ ۶-۴ (پایان صفحهٔ ۱۲۶ چاپی) قطع می‌شود و ادامهٔ آن در فایل موجود نیست. این ترجمه تمام متن موجود در PDF را پوشش می‌دهد.",
    "08": "متن فصل ۸ در فایل PDF منبع در میانهٔ لیستینگ کد (پایان صفحهٔ ۱۵۸ چاپی) قطع می‌شود و ادامهٔ لیستینگ و بخش‌های پایانی در فایل موجود نیست. این ترجمه تمام متن موجود در PDF را پوشش می‌دهد.",
    "04": "متن فصل ۴ در فایل PDF منبع در میانهٔ لیستینگ ۴-۳ (پایان صفحهٔ ۸۹ چاپی) قطع می‌شود؛ ادامهٔ فصل، از جمله بخش «خواندن کد بهینه‌شده: اصطلاحات کامپایلر»، تمرین ۳ و «عمیق‌تر»، در فایل موجود نیست. این ترجمه تمام متن موجود در PDF را پوشش می‌دهد.",
    "18": "متن فصل ۱۸ در فایل PDF منبع در میانهٔ لیستینگ ۱۸-۱ (پایان صفحهٔ ۳۶۲ چاپی) قطع می‌شود و ادامهٔ کد و بخش‌های پایانی در فایل موجود نیست؛ صفحهٔ بعد در PDF صفحهٔ جداکنندهٔ بخش V است. این ترجمه تمام متن موجود را پوشش می‌دهد.",
    "23": "متن فصل ۲۳ در فایل PDF منبع در میانهٔ لیستینگ ۲۳-۱ (صفحهٔ ۴۵۵ چاپی) قطع می‌شود و ادامهٔ لیستینگ و بخش‌های پایانی در فایل موجود نیست؛ صفحهٔ ۴۵۶ خالی و صفحهٔ بعد صفحهٔ جداکنندهٔ بخش VI است. این ترجمه تمام متن موجود را پوشش می‌دهد.",
    "24": "متن فصل ۲۴ در فایل PDF منبع در میانهٔ لیستینگ ۲۴-۲ (پایان صفحهٔ ۴۷۲ چاپی) قطع می‌شود و ادامهٔ کد و بخش‌های پایانی در فایل موجود نیست. این ترجمه تمام متن موجود در PDF را پوشش می‌دهد.",
    "33": "متن فصل ۳۳ در فایل PDF منبع در میانهٔ لیستینگ ۳۳-۲ (صفحهٔ ۶۵۶ چاپی) قطع می‌شود و ادامهٔ کد، نسخهٔ وصله‌شده و بخش‌های پایانی در فایل موجود نیست. این ترجمه تمام متن موجود در PDF را پوشش می‌دهد.",
}

PART_CHAPTERS = {
    1: [1, 2, 3, 4],
    2: [5, 6, 7, 8, 9],
    3: [10, 11, 12, 13],
    4: [14, 15, 16, 17, 18],
    5: [19, 20, 21, 22, 23],
    6: [24, 25, 26, 27, 28],
    7: [29, 30, 31, 32, 33, 34],
}


def unit_path(unit):
    return TRANS_DIR / f"{unit}.md"


def available():
    """Set of unit keys that have a complete translation file on disk."""
    out = set()
    for u in COMPLETE_UNITS:
        p = unit_path(u)
        if p.is_file() and p.stat().st_size > 200:
            out.add(u)
    return out


def chapter_available(n, avail=None):
    avail = available() if avail is None else avail
    return f"{n:02d}" in avail


def appendix_available(letter, avail=None):
    avail = available() if avail is None else avail
    return f"appendix-{letter.lower()}" in avail


def persian_word_count(text):
    return len(text.split())
