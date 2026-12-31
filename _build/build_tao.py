#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Builder for the full Persian translation section of
'Hacking: The Art of Exploitation, 2nd Edition' by Jon Erickson.

Reads Markdown translations from _src/translation/*.md and writes a static,
fully offline RTL reading site under books/art-of-exploit/translation/:

    index.html                 translation landing page, source note, TOC
    front.html                 title page, copyright, permission note, preface
    0x100.html … 0x800.html    chapters 0x100 through 0x800
    references.html            references, tools and publisher's colophon

The translation is published under the author's public permission notice
(PDF page 3), with the author's name credited on every page.
"""
import html
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import md2html  # noqa: E402

ROOT = HERE.parent
SRC = ROOT / "_src"
TRANS_SRC = SRC / "translation"
OUT = ROOT / "books" / "art-of-exploit" / "translation"

BOOK = {
    "title_fa": "هنر اکسپلویت",
    "title_en": "Hacking: The Art of Exploitation",
    "edition_en": "2nd Edition",
    "author_en": "Jon Erickson",
}

PERMISSION_EN = (
    "This book has been published for public use, completely free of charge. "
    "Copying, translating, and using this content on any website or platform is "
    "permitted, provided that the author's name is credited. You are free to copy "
    "or translate it anywhere as long as you include the author's name. This is a "
    "gift for all cybersecurity enthusiasts."
)

UNITS = [
    {"u": "front", "n": 0, "fa": "شناسنامه، حق نشر و پیشگفتار", "en": "Front Matter & Preface",
     "tagline": "اطلاعات نشر، یادداشت اجازهٔ ترجمه، سپاسگزاری و پیشگفتار کتاب."},
    {"u": "0x100", "n": 1, "fa": "مقدمه", "en": "Introduction",
     "tagline": "بازی‌های هکری، چرا هک کردن کار می‌کند و چگونه یاد بگیریم."},
    {"u": "0x200", "n": 2, "fa": "برنامه‌نویسی", "en": "Programming",
     "tagline": "از متغیرها و اشاره‌گرها تا اسمبلی، حافظه و پشته."},
    {"u": "0x300", "n": 3, "fa": "اکسپلویت", "en": "Exploitation",
     "tagline": "سرریز بافر، رشته‌های قالبی و بهره‌برداری از حافظه."},
    {"u": "0x400", "n": 4, "fa": "شبکه", "en": "Networking",
     "tagline": "سوکت‌ها، شنود، حمله‌های سیلابی، ربودن نشست و اسکن پورت."},
    {"u": "0x500", "n": 5, "fa": "شل‌کد", "en": "Shellcode",
     "tagline": "از اسمبلی و فراخوانی سیستمی تا شل‌کد اتصال پورت و بازگشتی."},
    {"u": "0x600", "n": 6, "fa": "اقدامات متقابل", "en": "Countermeasures",
     "tagline": "تشخیص، پنهان‌کاری، پشتهٔ غیرقابل‌اجرا، ASLR و ret2libc."},
    {"u": "0x700", "n": 7, "fa": "رمزنگاری", "en": "Cryptology",
     "tagline": "نظریهٔ اطلاعات، رمزهای متقارن و نامتقارن، شکستن گذرواژه و WEP."},
    {"u": "0x800", "n": 8, "fa": "نتیجه‌گیری", "en": "Conclusion",
     "tagline": "جمع‌بندی مسیر و نگاه به آیندهٔ یادگیری."},
    {"u": "references", "n": 9, "fa": "منابع و یادداشت ناشر", "en": "References & Colophon",
     "tagline": "منابع، ابزارها، وب‌سایت‌ها و یادداشت ناشر."},
]
UNIT_BY_U = {u["u"]: u for u in UNITS}
UNIT_ORDER = [u["u"] for u in UNITS]

FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def fa(n):
    return str(n).translate(FA_DIGITS)


def fa2(n):
    return ("۰" + fa(n))[-2:] if int(n) < 10 else fa(n)


def e(s):
    return html.escape(str(s), quote=True)


def icon(name, cls="ico"):
    paths = {
        "arrow": '<path d="M19 12H5M11 6l-6 6 6 6"/>',
        "back": '<path d="M5 12h14M13 6l6 6-6 6"/>',
        "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
        "check": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
        "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
        "flask": '<path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 1.8 3h10.4a2 2 0 0 0 1.8-3l-5-9V3"/><path d="M8 15h8"/>',
        "book": '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5z"/><path d="M4 20.5A2.5 2.5 0 0 1 6.5 18H20v3H6.5A2.5 2.5 0 0 1 4 20.5Z"/>',
        "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5 19 19M19 5l-1.5 1.5M6.5 17.5 5 19"/>',
        "moon": '<path d="M20 14.5A8.5 8.5 0 0 1 9.5 4 8.5 8.5 0 1 0 20 14.5Z"/>',
        "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
        "shield": '<path d="M12 3 5 6v5c0 4.5 3 8 7 10 4-2 7-5.5 7-10V6z"/><path d="m9 12 2 2 4-4"/>',
        "code": '<path d="m9 7-5 5 5 5M15 7l5 5-5 5"/>',
    }
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            f'{paths.get(name, "")}</svg>')


def book_mark(cls="dna-mark"):
    return (f'<svg class="{cls}" viewBox="0 0 32 32" fill="none" aria-hidden="true">'
            '<rect x="5" y="3.5" width="22" height="25" rx="3.2" stroke="currentColor" stroke-width="2.1"/>'
            '<path d="M10 3.5v25M25 24.5H10" stroke="currentColor" stroke-width="1.8"/>'
            '<path d="m15.5 10-3.5 4 3.5 4M20 10l3.5 4-3.5 4" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>'
            '</svg>')


# --------------------------------------------------------------------------
# Markdown helpers
# --------------------------------------------------------------------------
def read_md(uid):
    return (TRANS_SRC / f"{uid}.md").read_text(encoding="utf-8")


def reading_minutes(text):
    return max(1, round(len(text.split()) / 170))


def unit_label(uid):
    u = UNIT_BY_U[uid]
    if uid == "front":
        return "شناسنامه و پیشگفتار", "Front matter & preface"
    if uid == "references":
        return "منابع و یادداشت ناشر", "References & colophon"
    return f"فصل {uid} · {u['fa']}", f"Chapter {uid} · {u['en']}"


def toc_list(heads):
    if not heads:
        return ""
    parts = []
    in_h2 = False
    sub_open = False
    for level, hid, text in heads:
        if level == 2:
            if sub_open:
                parts.append("</ul></li>")
                sub_open = False
            elif in_h2:
                parts.append("</li>")
            parts.append(f'<li><a href="#{hid}">{e(text)}</a>')
            in_h2 = True
        elif level == 3:
            if not in_h2:
                continue
            if not sub_open:
                parts.append('<ul class="toc-sub">')
                sub_open = True
            parts.append(f'<li><a href="#{hid}">{e(text)}</a></li>')
    if sub_open:
        parts.append("</ul></li>")
    elif in_h2:
        parts.append("</li>")
    return '<ol class="toc-box-list">' + "".join(parts) + "</ol>"


# --------------------------------------------------------------------------
# Shared shell
# --------------------------------------------------------------------------
def shell(title, desc, body, active="translation", body_class=""):
    def nav_link(key, href, label):
        cls = ' class="active" aria-current="page"' if key == active else ""
        return f'<a href="{href}"{cls}>{label}</a>'

    nav = (nav_link("home", "../index.html", "خانهٔ کتاب")
           + nav_link("translation", "index.html", "ترجمهٔ کامل")
           + nav_link("guide", "../index.html#chapters", "راهنمای مطالعه")
           + nav_link("labs", "../lab.html", "آزمایشگاه")
           + nav_link("resources", "../resources.html", "منابع و واژه‌نامه"))
    full_title = f"{title} — {BOOK['title_fa']}" if title else BOOK["title_fa"]
    return f"""<!DOCTYPE html>
<html lang="fa" dir="rtl" data-theme="dark">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(full_title)}</title>
  <meta name="description" content="{e(desc)}">
  <meta name="author" content="gray-deer">
  <meta name="theme-color" content="#06090f">
  <meta property="og:title" content="{e(full_title)}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:type" content="website">
  <link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="assets/css/style.css">
  <script>document.documentElement.classList.add("js");try{{var t=localStorage.getItem("tao-theme");if(t==="dark"||t==="light")document.documentElement.dataset.theme=t;}}catch(err){{}}</script>
</head>
<body class="{body_class}">
  <a class="skip-link" href="#main">پرش به محتوای اصلی</a>
  <div class="paper-bg" aria-hidden="true"></div>
  <div class="read-progress" aria-hidden="true"><i id="readBar"></i></div>

  <header class="site-head" id="siteHead">
    <div class="container head-inner">
      <a class="brand" href="index.html" aria-label="{e(BOOK['title_fa'])} — ترجمهٔ فارسی">
        <span class="brand-mark">{book_mark("dna-mark")}</span>
        <span class="brand-text">
          <b>{e(BOOK['title_fa'])}</b>
          <small lang="en" dir="ltr">HACKING · 2ND EDITION · FA</small>
        </span>
      </a>
      <nav class="site-nav" id="siteNav" aria-label="ناوبری اصلی">{nav}</nav>
      <div class="head-actions">
        <a class="lib-link" href="../../../index.html" title="بازگشت به کتابخانهٔ gray-deer">{icon("back", "ico")}<span>کتابخانه</span></a>
        <button class="icon-btn" id="themeToggle" type="button" aria-label="تغییر تم روشن و تیره" title="تغییر تم">
          <span class="ico-sun">{icon("sun", "ico")}</span><span class="ico-moon">{icon("moon", "ico")}</span>
        </button>
        <button class="icon-btn nav-btn" id="navToggle" type="button" aria-label="باز و بسته کردن منو" aria-expanded="false" aria-controls="siteNav">{icon("menu", "ico")}</button>
      </div>
    </div>
  </header>

  <main id="main">
{body}
  </main>

  <footer class="site-foot">
    <div class="container foot-grid">
      <div class="foot-brand">
        <a class="brand" href="index.html">
          <span class="brand-mark">{book_mark("dna-mark")}</span>
          <span class="brand-text"><b>{e(BOOK['title_fa'])}</b><small lang="en" dir="ltr">TRANSLATION &amp; STUDY GUIDE</small></span>
        </a>
        <p>ترجمهٔ فارسی کتاب <span lang="en" dir="ltr">Hacking: The Art of Exploitation, 2nd Edition</span> نوشتهٔ <span lang="en" dir="ltr">Jon Erickson</span>. صفحهٔ ۳ فایل PDF منبع، کپی و ترجمهٔ این محتوا را با ذکر نام نویسنده مجاز اعلام کرده است؛ این ترجمه با ذکر نام نویسنده و برای مطالعهٔ آموزشی عرضه می‌شود و حق نشر اثر اصلی از آنِ نویسنده و ناشر است. آزمایشگاه‌ها صرفاً شبیه‌سازی مرورگری و آفلاین‌اند.</p>
      </div>
      <div class="foot-col">
        <h3>مسیرهای کتاب</h3>
        <a href="../index.html">خانهٔ کتاب و راهنمای مطالعه</a>
        <a href="index.html">ترجمهٔ کامل کتاب</a>
        <a href="front.html">شناسنامه و پیشگفتار</a>
        <a href="0x100.html">فصل 0x100 · مقدمه</a>
        <a href="references.html">منابع و یادداشت ناشر</a>
        <a href="../lab.html">آزمایشگاه جامع</a>
      </div>
      <div class="foot-col">
        <h3>یادآوری</h3>
        <p class="foot-note">نویسندهٔ کتاب <span lang="en" dir="ltr">Jon Erickson</span> است. آنچه در این بخش می‌خوانی ترجمهٔ فارسی با کمک ابزارهای ترجمهٔ ماشینی است و بازبینی انسانیِ کامل خط‌به‌خط نشده؛ این اثر رسمی یا مورد تأیید نویسنده یا ناشر نیست. کدها و خروجی ترمینال به شکل اصلی نگه داشته شده‌اند.</p>
        <a class="foot-lib" href="../index.html">{icon("book", "ico")} راهنمای مطالعهٔ فارسی</a>
      </div>
    </div>
    <div class="container foot-bottom">
      <span>© ۲۰۲۶ gray-deer · ترجمهٔ فارسی برای مطالعهٔ آموزشی · یادگیری مسئولانه</span>
      <span class="foot-signal"><i></i> OFFLINE · NO EXTERNAL ASSETS</span>
    </div>
  </footer>

  <script src="assets/js/app.js" defer></script>
</body>
</html>
"""


# --------------------------------------------------------------------------
# Translation index, sidebar, unit pages
# --------------------------------------------------------------------------
def sidebar_index(current=None):
    blocks = []
    for p in [
        ("شروع کتاب", ["front"]),
        ("فصل‌ها", ["0x100", "0x200", "0x300", "0x400", "0x500", "0x600", "0x700", "0x800"]),
        ("پایان کتاب", ["references"]),
    ]:
        links = []
        for uid in p[1]:
            u = UNIT_BY_U[uid]
            cls = ' class="current" aria-current="page"' if uid == current else ""
            no = "§" if uid == "front" else ("✦" if uid == "references" else uid[2:])
            links.append(
                f'<a href="{uid}.html"{cls}><span class="side-no">{no}</span>'
                f'<span>{e(u["fa"])}</span></a>'
            )
        blocks.append(
            f'<p class="side-label">{e(p[0])}</p>'
            f'<nav class="side-nav">{"".join(links)}</nav>'
        )
    idx_cls = ' class="current" aria-current="page"' if current == "index" else ""
    return (
        '<aside class="chapter-side translation-side"><details class="side-details" open>'
        '<summary><span>فهرست ترجمهٔ کامل</span><span class="side-count">۱۰ واحد</span></summary>'
        '<p class="side-label">فهرست</p><nav class="side-nav">'
        f'<a href="index.html"{idx_cls}><span class="side-no">☰</span><span>یادداشت منبع و فهرست</span></a>'
        '</nav>'
        f'{"".join(blocks)}'
        '<p class="side-label">مسیرهای دیگر</p><nav class="side-nav">'
        f'<a href="../index.html"><span class="side-no">⌂</span><span>خانهٔ کتاب و راهنمای مطالعه</span></a>'
        f'<a href="../lab.html"><span class="side-no">⚗</span><span>آزمایشگاه جامع</span></a>'
        f'<a href="../resources.html"><span class="side-no">☰</span><span>منابع و واژه‌نامه</span></a>'
        '</nav></details></aside>'
    )


def credit_box():
    return f"""
    <aside class="credit-box reveal" aria-label="اعتبار و یادداشت منبع">
      <div class="credit-mark">{book_mark("dna-mark")}</div>
      <div>
        <span class="mini-kicker">CREDIT &amp; PERMISSION / اعتبار و یادداشت منبع</span>
        <h2>ترجمهٔ فارسی با ذکر نام نویسنده</h2>
        <p>نویسندهٔ کتاب <b lang="en" dir="ltr">{e(BOOK['author_en'])}</b> است. صفحهٔ ۳ فایل PDF منبع، کپی و ترجمهٔ این محتوا را در هر وب‌سایت یا بستر دیگر «به شرط ذکر نام نویسنده» مجاز اعلام کرده است. این ترجمه بر پایهٔ همان اجازه و با ذکر نام نویسنده عرضه می‌شود؛ ترجمه‌ای رسمی و مورد تأیید نویسنده یا ناشر نیست و حق نشر اثر اصلی از آنِ نویسنده و ناشر است.</p>
        <p class="credit-en" lang="en" dir="ltr">“{e(PERMISSION_EN)}”</p>
      </div>
    </aside>"""


def pager_html(uid):
    idx = UNIT_ORDER.index(uid)
    if idx > 0:
        pu = UNIT_ORDER[idx - 1]
        pl, pe = unit_label(pu)
        prev = (f"{pu}.html", pl, pe)
    else:
        prev = ("index.html", "یادداشت منبع و فهرست", "Translation index")
    if idx < len(UNIT_ORDER) - 1:
        nu = UNIT_ORDER[idx + 1]
        nl, ne = unit_label(nu)
        nxt = (f"{nu}.html", nl, ne)
    else:
        nxt = ("../index.html", "خانهٔ کتاب و راهنمای مطالعه", "Book home & study guide")
    return (
        '<nav class="pager reveal" aria-label="بخش قبلی و بعدی ترجمه">'
        f'<a class="pager-link pager-prev" href="{prev[0]}"><span class="pager-dir">{icon("back", "ico")} قبلی</span>'
        f'<b>{e(prev[1])}</b><small lang="en" dir="ltr">{e(prev[2])}</small></a>'
        f'<a class="pager-link pager-next" href="{nxt[0]}"><span class="pager-dir">بعدی {icon("arrow", "ico")}</span>'
        f'<b>{e(nxt[1])}</b><small lang="en" dir="ltr">{e(nxt[2])}</small></a>'
        '</nav>'
    )


def toc_item(uid):
    u = UNIT_BY_U[uid]
    if uid == "front":
        label = "شناسنامه، حق نشر و پیشگفتار"
        no = "§"
    elif uid == "references":
        label = "منابع و یادداشت ناشر"
        no = "✦"
    else:
        label = f"فصل {uid}: {u['fa']}"
        no = uid[2:]
    return (
        f'<li class="toc-item" data-search="{e(label)} {e(u["en"])}"><a href="{uid}.html" aria-label="{e(label)}">'
        f'<span class="toc-no">{no}</span>'
        f'<span class="toc-body"><span class="toc-title">{e(u["fa"])}</span>'
        f'<span class="toc-en" lang="en" dir="ltr">{e(u["en"])}</span>'
        f'<span class="toc-tag">{e(u["tagline"])}</span></span>'
        f'<span class="toc-status toc-done">مطالعهٔ ترجمه</span></a></li>'
    )


def toc_section():
    chapters = "".join(toc_item(u) for u in UNIT_ORDER if u.startswith("0x"))
    return f"""
    <section class="translation-toc" id="toc" aria-labelledby="toc-title">
      <div class="section-head reveal">
        <div>
          <div class="eyebrow"><span class="pulse"></span> CONTENTS / فهرست مطالب</div>
          <h2 id="toc-title">پیشگفتار، هشت فصل و منابع</h2>
        </div>
        <p>فهرست کامل ترجمه به ترتیب متن اصلی کتاب. هر واحد جداگانه قابل مطالعه است و با کلیک روی هر عنوان مستقیم به همان واحد می‌روی. راهنمای مطالعهٔ فارسی و آزمایشگاه‌های کتاب نیز در بخش‌های دیگر همین سایت در دسترس‌اند.</p>
      </div>
      <div class="toc-parts">
        <section class="toc-part reveal" aria-labelledby="toc-part-front">
          <header class="toc-part-head">
            <span class="toc-part-no">شروع</span>
            <div><p class="toc-part-en" lang="en" dir="ltr">Front matter &amp; preface</p>
            <h3 id="toc-part-front">شناسنامه و پیشگفتار</h3>
            <p class="toc-part-desc">اطلاعات نشر، یادداشت اجازهٔ ترجمه، سپاسگزاری و پیشگفتار نویسنده.</p></div>
          </header>
          <ol class="toc-list">{toc_item("front")}</ol>
        </section>
        <section class="toc-part reveal" id="part-chapters" aria-labelledby="toc-part-chapters">
          <header class="toc-part-head">
            <span class="toc-part-no">بدنهٔ کتاب</span>
            <div><p class="toc-part-en" lang="en" dir="ltr">Chapters 0x100 – 0x800</p>
            <h3 id="toc-part-chapters">هشت فصل اصلی</h3>
            <p class="toc-part-desc">از مقدمه و مبانی برنامه‌نویسی و حافظه تا اکسپلویت، شبکه، شل‌کد، اقدامات متقابل و رمزنگاری.</p></div>
          </header>
          <ol class="toc-list">{chapters}</ol>
        </section>
        <section class="toc-part reveal" aria-labelledby="toc-part-refs">
          <header class="toc-part-head">
            <span class="toc-part-no">پایان</span>
            <div><p class="toc-part-en" lang="en" dir="ltr">References &amp; colophon</p>
            <h3 id="toc-part-refs">منابع و یادداشت ناشر</h3>
            <p class="toc-part-desc">فهرست منابع و ابزارها و یادداشت پایانی ناشر نسخهٔ اصلی.</p></div>
          </header>
          <ol class="toc-list">{toc_item("references")}</ol>
        </section>
      </div>
    </section>"""


def render_translation_index():
    body = f"""
    <section class="page-hero translation-hero">
      <div class="container trans-hero-grid">
        <div class="trans-hero-copy">
          <div class="eyebrow"><span class="pulse"></span> PERSIAN TRANSLATION · 2ND EDITION<span class="eyebrow-more"> · 8 CHAPTERS + FRONT &amp; REFERENCES</span></div>
          <h1>هنر <span class="grad">اکسپلویت</span></h1>
          <p class="hero-en" lang="en" dir="ltr">{e(BOOK['title_en'])} — {e(BOOK['edition_en'])}</p>
          <p class="hero-sub-en" lang="en" dir="ltr">By {e(BOOK['author_en'])}</p>
          <p class="page-hero-lead">ترجمهٔ کامل فارسی کتاب <b>هنر اکسپلویت</b> نوشتهٔ <b lang="en" dir="ltr">Jon Erickson</b>؛ از مبانی برنامه‌نویسی و حافظه و اسمبلی تا سرریز بافر، شبکه، شل‌کد، اقدامات متقابل و رمزنگاری. این ترجمه با ذکر نام نویسنده و بر پایهٔ اجازهٔ عمومی مندرج در صفحهٔ ۳ فایل PDF منبع عرضه می‌شود و ترجمه‌ای رسمی یا مورد تأیید ناشر نیست.</p>
          <p class="hero-author">نویسندهٔ کتاب: <b lang="en" dir="ltr">{e(BOOK['author_en'])}</b> <span>·</span> <span>ترجمهٔ فارسی برای مطالعهٔ آموزشی</span></p>
          <div class="hero-cta">
            <a class="btn btn-crimson" href="front.html">شروع از شناسنامه و پیشگفتار {icon("arrow", "ico")}</a>
            <a class="btn btn-ghost" href="#toc">{icon("book", "ico")} فهرست کامل مطالب</a>
            <a class="btn btn-ghost" href="../index.html">{icon("flask", "ico")} راهنمای مطالعهٔ فارسی</a>
          </div>
        </div>
        <div class="trans-hero-art" aria-label="جلد کتاب">
          <div class="art-orbit orbit-a" aria-hidden="true"></div>
          <div class="art-orbit orbit-b" aria-hidden="true"></div>
          <div class="cover3d" data-tilt>
            <div class="cover3d-inner">
              <img src="assets/img/book-cover.jpg" alt="جلد کتاب Hacking: The Art of Exploitation, 2nd Edition نوشتهٔ Jon Erickson" width="265" height="345">
              <span class="cover-edge" aria-hidden="true"></span>
            </div>
            <span class="float-tag tag-1">ترجمهٔ کامل فارسی</span>
            <span class="float-tag tag-2">۸ فصل · متن کامل</span>
          </div>
        </div>
      </div>
    </section>

    <div class="container translation-index-layout">
      {sidebar_index(current="index")}
      <div class="translation-index-main">
        <section class="permission-card reveal" id="source-note" aria-labelledby="source-note-title">
          <div class="permission-head">
            <span class="permission-seal">{icon("check", "ico")}</span>
            <div>
              <span class="mini-kicker">SOURCE NOTE / یادداشت منبع و اجازهٔ ترجمه</span>
              <h2 id="source-note-title">آنچه صفحهٔ ۳ کتاب منبع می‌گوید</h2>
            </div>
          </div>
          <blockquote lang="en" dir="ltr">“{e(PERMISSION_EN)}”<cite>— Page 3 of the source PDF</cite></blockquote>
          <p class="permission-fa"><b>برگردان:</b> «این کتاب برای استفادهٔ عمومی و کاملاً رایگان منتشر شده است. کپی‌کردن، ترجمه‌کردن و استفاده از این محتوا در هر وب‌سایت یا بستر دیگر مجاز است، به شرط آن‌که نام نویسنده ذکر شود. شما آزادید آن را در هر جا کپی یا ترجمه کنید، تا زمانی که نام نویسنده را بیاورید. این هدیه‌ای است برای همهٔ علاقه‌مندان امنیت سایبری.»</p>
          <p class="permission-note">این ترجمهٔ فارسی با ذکر نام نویسنده، <b lang="en" dir="ltr">{e(BOOK['author_en'])}</b>، و بر پایهٔ همین اجازهٔ مندرج در فایل PDF منبع عرضه می‌شود. این پروژه ترجمهٔ رسمی نیست، از سوی نویسنده یا ناشر تأیید نشده و هیچ‌گونه وابستگی یا تأییدیه‌ای ندارد. حق نشر اثر اصلی و مطالب آن از آنِ نویسنده و ناشر است. ترجمه با کمک ابزارهای ترجمهٔ ماشینی و ویرایش ساختاری انجام شده و بازبینی انسانیِ کامل خط‌به‌خط نشده است.</p>
        </section>

        <article class="chapter translation-front translation-body" aria-label="دربارهٔ این ترجمه">
          <h2 id="about-translation">دربارهٔ این ترجمه</h2>
          <p>این بخش متن فارسی کامل کتاب <b>Hacking: The Art of Exploitation, 2nd Edition</b> نوشتهٔ <b>Jon Erickson</b> را در ۱۰ واحد عرضه می‌کند: شناسنامه، حق نشر و پیشگفتار؛ هشت فصل اصلی از <span dir="ltr">0x100</span> تا <span dir="ltr">0x800</span>؛ و منابع و یادداشت ناشر. کدها، خروجی ترمینال، نام فایل‌ها و فرمان‌ها به شکل اصلی نگه داشته شده‌اند تا مثال‌های کتاب قابل اجرا و دنبال‌کردن بمانند.</p>
          <p>ترجمه با کمک ابزارهای ترجمهٔ ماشینی انجام شده است؛ بنابراین ممکن است در برخی جمله‌ها لحن ماشینی یا خطای نگارشی دیده شود. عنوان‌های تخصصی، نام ابزارها و نمونه‌کدها تا حد امکان به شکل اصلی حفظ شده‌اند. برای دقت بیشتر در مفاهیم فنی، کنار متن هر فصل می‌توانی به راهنمای مطالعهٔ فارسی، آزمایشگاه جامع و واژه‌نامه مراجعه کنی.</p>
          <p>این ترجمه یک اثر رسمی یا مورد تأیید نویسنده یا ناشر نیست و هدف آن صرفاً کمک به مطالعهٔ فارسی‌زبانان است. اگر به متن اصلی دسترسی داری، برای ارجاع دقیق به کتاب چاپی یا PDF اصلی مراجعه کن. <a href="front.html">شناسنامه و یادداشت کامل منبع</a> را نیز ببین.</p>
        </article>
      </div>
    </div>

    <div class="container">{toc_section()}</div>
    """
    desc = ("ترجمهٔ کامل فارسی کتاب Hacking: The Art of Exploitation, 2nd Edition نوشتهٔ Jon Erickson: "
            "یادداشت منبع، شناسنامه و پیشگفتار، هشت فصل 0x100 تا 0x800 و منابع.")
    return shell("ترجمهٔ کامل کتاب", desc, body, active="translation",
                 body_class="page-translation page-translation-index")


def render_unit(uid):
    raw = read_md(uid)
    body_html, heads, _title = md2html.md_to_html(raw)
    words = len(raw.split())
    mins = reading_minutes(raw)
    toc = toc_list([h for h in heads if h[0] in (2, 3)])
    u = UNIT_BY_U[uid]

    if uid == "front":
        crumbs = ('<nav class="crumbs" aria-label="مسیر صفحه">'
                  '<a href="../index.html">خانهٔ کتاب</a><span>/</span>'
                  '<a href="index.html">ترجمهٔ کامل</a><span>/</span>'
                  '<span>شناسنامه و پیشگفتار</span></nav>')
        kicker = '<span class="pill pill-crimson">ترجمهٔ کامل · پیشگفتار</span><span class="pill">آغاز کتاب</span>'
        en = "Front Matter & Preface"
        h1 = u["fa"]
        tagline = u["tagline"]
        title_tag = "شناسنامه، حق نشر و پیشگفتار"
        desc = ("شناسنامه، اطلاعات نشر، یادداشت اجازهٔ ترجمه، سپاسگزاری و پیشگفتار کتاب "
                "Hacking: The Art of Exploitation, 2nd Edition نوشتهٔ Jon Erickson.")
    elif uid == "references":
        crumbs = ('<nav class="crumbs" aria-label="مسیر صفحه">'
                  '<a href="../index.html">خانهٔ کتاب</a><span>/</span>'
                  '<a href="index.html">ترجمهٔ کامل</a><span>/</span>'
                  '<span>منابع و یادداشت ناشر</span></nav>')
        kicker = '<span class="pill pill-crimson">ترجمهٔ کامل · پایان کتاب</span><span class="pill">منابع و یادداشت ناشر</span>'
        en = "References & Colophon"
        h1 = u["fa"]
        tagline = u["tagline"]
        title_tag = "منابع و یادداشت ناشر"
        desc = ("منابع، ابزارها و وب‌سایت‌های معرفی‌شده در کتاب Hacking: The Art of Exploitation, 2nd Edition "
                "نوشتهٔ Jon Erickson و یادداشت ناشر نسخهٔ اصلی.")
    else:
        crumbs = ('<nav class="crumbs" aria-label="مسیر صفحه">'
                  '<a href="../index.html">خانهٔ کتاب</a><span>/</span>'
                  '<a href="index.html">ترجمهٔ کامل</a><span>/</span>'
                  f'<span>فصل {uid}</span></nav>')
        kicker = (f'<span class="pill pill-crimson">ترجمهٔ کامل · فصل {uid}</span>'
                  f'<span class="pill">فصل {fa(u["n"])} از ۸</span>')
        en = f'Chapter {uid} · {u["en"]}'
        h1 = u["fa"]
        tagline = u["tagline"]
        title_tag = f"فصل {uid} · {u['fa']}"
        desc = (f"ترجمهٔ کامل فارسی فصل {uid} ({u['en']}) کتاب Hacking: The Art of Exploitation, 2nd Edition "
                f"نوشتهٔ Jon Erickson: {u['fa']}.")

    actions = (
        f'<button type="button" class="btn btn-ink js-complete" data-complete="{uid}">'
        f'{icon("check", "ico")} علامت‌گذاری به‌عنوان خوانده‌شده</button>'
        f'<span class="read-time">{icon("clock", "ico")} حدود {fa(mins)} دقیقه · '
        f'{fa(f"{words:,}".replace(",", "٬"))} کلمه</span>'
    )

    body = f"""
    <div class="container chapter-layout">
      {sidebar_index(current=uid)}
      <article class="chapter translation-page" data-chapter="{uid}" data-chapter-title="{e(u['fa'])}">
        {crumbs}

        <header class="chapter-head">
          <div class="chapter-kicker">{kicker}</div>
          <p class="chapter-en" lang="en" dir="ltr">{e(en)}</p>
          <h1>{e(h1)}</h1>
          <p class="chapter-tagline">{e(tagline)}</p>
          <div class="chapter-actions">{actions}</div>
          <p class="translation-credit-line">{icon("book", "ico")} ترجمهٔ فارسی با ذکر نام نویسنده · نویسندهٔ کتاب: <b lang="en" dir="ltr">{e(BOOK['author_en'])}</b> · <a href="index.html#source-note">یادداشت منبع</a> · <a href="front.html">اطلاعات نشر</a></p>
        </header>

        <details class="toc-box reveal translation-toc-box"{' open' if len(heads) <= 10 else ''}>
          <summary>{icon("book", "ico")} در این {'بخش' if uid in ('front', 'references') else 'فصل'} می‌خوانید</summary>
          {toc}
        </details>

        <p class="translation-disclosure"><b>یادداشت ترجمه:</b> این متن ترجمهٔ ماشینی ویرایش‌شده است و بازبینی انسانیِ کامل خط‌به‌خط نشده؛ کدها و خروجی‌ها به شکل اصلی حفظ شده‌اند. برای ارجاع دقیق به متن اصلی رجوع کن.</p>

        <div class="translation-body">
          {body_html}
        </div>

        {credit_box()}
        {pager_html(uid)}
      </article>
    </div>
    """
    return shell(title_tag, desc, body, active="translation", body_class="page-translation")


# --------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------
def copy_assets():
    for sub in ("css", "js", "fonts", "img", "fig"):
        (OUT / "assets" / sub).mkdir(parents=True, exist_ok=True)
    shutil.copy2(TRANS_SRC / "css" / "style.css", OUT / "assets" / "css" / "style.css")
    shutil.copy2(TRANS_SRC / "js" / "app.js", OUT / "assets" / "js" / "app.js")
    shutil.copy2(TRANS_SRC / "assets" / "fonts" / "Vazirmatn.woff2", OUT / "assets" / "fonts" / "Vazirmatn.woff2")
    shutil.copy2(ROOT / "books" / "art-of-exploit" / "assets" / "img" / "book-cover.jpg", OUT / "assets" / "img" / "book-cover.jpg")
    shutil.copy2(ROOT / "books" / "art-of-exploit" / "assets" / "img" / "favicon.svg", OUT / "assets" / "img" / "favicon.svg")
    for fig in (TRANS_SRC / "assets" / "fig").glob("*"):
        shutil.copy2(fig, OUT / "assets" / "fig" / fig.name)


def build():
    copy_assets()
    for old in OUT.glob("*.html"):
        old.unlink()
    pages = [(OUT / "index.html", render_translation_index())]
    for uid in UNIT_ORDER:
        pages.append((OUT / f"{uid}.html", render_unit(uid)))
    for path, content in pages:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    missing = [u for u in UNIT_ORDER if not (TRANS_SRC / f"{u}.md").exists()]
    print(f"Built {len(pages)} pages in {OUT.relative_to(ROOT)}.")
    print(f"Translated units: {len(UNIT_ORDER) - len(missing)}/{len(UNIT_ORDER)}; missing: {', '.join(missing) if missing else '—'}")


if __name__ == "__main__":
    build()
