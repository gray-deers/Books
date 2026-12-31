#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static site builder for the Persian companion to
'Practical Malware Analysis' by Michael Sikorski & Andrew Honig.

Reads the Persian Markdown translation units from _src_pma/translation/*.md
and writes a fully offline, RTL book site under
books/practical-malware-analysis/.
"""
import html
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import md2html  # noqa: E402
from pma_meta import (  # noqa: E402
    BOOK, PARTS, UNITS, UNIT_BY_U, PART_BY_N, UNIT_ORDER, LABS, LAB_ORDER,
    GLOSSARY, UNIT_TERMS, EXAMPLES,
)

ROOT = HERE.parent
SRC = ROOT / "_src_pma"
OUT = ROOT / "books" / BOOK["slug"]
TRANS_SRC = SRC / "translation"
TRANS_OUT = OUT / "translation"
TOTAL_UNITS = len(UNIT_ORDER)

FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def fa(n):
    return str(n).translate(FA_DIGITS)


def fa2(n):
    s = fa(n)
    return ("۰" + s)[-2:] if int(n) < 10 else s


def e(s):
    return html.escape(str(s), quote=True)


# --------------------------------------------------------------------------
# Icons / mark
# --------------------------------------------------------------------------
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
        "chip": '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
        "shield": '<path d="M12 3 5 6v5c0 4.5 3 8 7 10 4-2 7-5.5 7-10V6z"/><path d="m9 12 2 2 4-4"/>',
        "code": '<path d="m9 7-5 5 5 5M15 7l5 5-5 5"/>',
        "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.2 3 14.8 0 18M12 3c-3 3.2-3 14.8 0 18"/>',
    }
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            f'{paths.get(name, "")}</svg>')


def pma_mark(cls="dna-mark"):
    return (f'<svg class="{cls}" viewBox="0 0 32 32" fill="none" aria-hidden="true">'
            '<circle cx="14" cy="14" r="7.2" stroke="currentColor" stroke-width="2.1"/>'
            '<path d="m19.4 19.4 7 7" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/>'
            '<path d="M14 10.3v7.4M10.3 14h7.4" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>'
            '<circle cx="14" cy="14" r="2.1" fill="currentColor"/>'
            '</svg>')


# --------------------------------------------------------------------------
# Source Markdown helpers
# --------------------------------------------------------------------------
def available_units():
    out = []
    for uid in UNIT_ORDER:
        p = TRANS_SRC / f"{uid}.md"
        if p.exists() and len(p.read_text(encoding="utf-8").split()) >= 20:
            out.append(uid)
    return out


def read_md(uid):
    return (TRANS_SRC / f"{uid}.md").read_text(encoding="utf-8")


def reading_minutes(text):
    return max(1, round(len(text.split()) / 170))


def unit_no(uid):
    """Short badge shown on cards / TOC / atlas."""
    u = UNIT_BY_U[uid]
    if uid == "front":
        return "§"
    if uid == "index":
        return "ن"
    if u["kind"] == "appendix":
        return u["label"]
    return fa2(u["n"])


def unit_href(uid, root=""):
    """Relative link to a unit page; the subject index avoids index.html."""
    name = "subject-index.html" if uid == "index" else f"{uid}.html"
    return root + name


def unit_label(uid):
    u = UNIT_BY_U[uid]
    if uid == "front":
        return "پیشگفتار و مقدمه", "Front matter & introduction"
    if uid == "index":
        return "نمایهٔ موضوعی", "Subject index"
    if u["kind"] == "appendix":
        return f"پیوست {u['label']} · {u['fa']}", f"Appendix {u['label']} · {u['en']}"
    return f"فصل {fa(u['n'])} · {u['fa']}", f"Chapter {u['n']} · {u['en']}"


def part_no_label(p):
    if p["n"] == 0:
        return "شروع"
    if p["n"] == 7:
        return "پیوست‌ها"
    return f"بخش {fa2(p['n'])}"


def toc_list(heads):
    """Nested TOC markup from md2html headings [(level, id, text)]."""
    if not heads:
        return ""
    h2s = [h for h in heads if h[0] == 2]
    if not h2s:
        items = "".join(f'<li><a href="#{hid}">{e(text)}</a></li>'
                        for lvl, hid, text in heads if lvl == 3)
        return '<ol class="toc-box-list">' + items + "</ol>" if items else ""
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
def shell(root, title, desc, body, active="home", body_class=""):
    lib = root + "../../index.html"

    def nav_link(key, href, label):
        cls = ' class="active" aria-current="page"' if key == active else ""
        return f'<a href="{href}"{cls}>{label}</a>'

    nav = (nav_link("home", root + "index.html", "خانهٔ کتاب")
           + nav_link("translation", root + "translation/index.html", "متن کتاب")
           + nav_link("roadmap", root + "index.html#roadmap", "فصل‌ها")
           + nav_link("labs", root + "labs.html", "آزمایشگاه‌ها")
           + nav_link("resources", root + "resources.html", "منابع و واژه‌نامه"))
    full_title = f"{title} — {BOOK['title_fa']}" if title else BOOK["title_fa"]
    return f"""<!DOCTYPE html>
<html lang="fa" dir="rtl" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(full_title)}</title>
  <meta name="description" content="{e(desc)}">
  <meta name="author" content="gray-deer">
  <meta name="theme-color" content="#8f1424">
  <meta property="og:title" content="{e(full_title)}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:type" content="website">
  <link rel="icon" href="{root}assets/img/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{root}assets/css/style.css">
  <script>document.documentElement.classList.add("js");try{{var t=localStorage.getItem("pma-theme");if(t==="dark"||t==="light")document.documentElement.dataset.theme=t;}}catch(err){{}}</script>
</head>
<body class="{body_class}">
  <a class="skip-link" href="#main">پرش به محتوای اصلی</a>
  <div class="paper-bg" aria-hidden="true"></div>
  <div class="read-progress" aria-hidden="true"><i id="readBar"></i></div>

  <header class="site-head" id="siteHead">
    <div class="container head-inner">
      <a class="brand" href="{root}index.html" aria-label="{e(BOOK['title_fa'])} — خانهٔ کتاب">
        <span class="brand-mark">{pma_mark("dna-mark")}</span>
        <span class="brand-text">
          <b>{e(BOOK['title_fa'])}</b>
          <small lang="en" dir="ltr">PRACTICAL MALWARE ANALYSIS · FA</small>
        </span>
      </a>
      <nav class="site-nav" id="siteNav" aria-label="ناوبری اصلی">{nav}</nav>
      <div class="head-actions">
        <a class="lib-link" href="{lib}" title="بازگشت به کتابخانهٔ gray-deer">{icon("back", "ico")}<span>کتابخانه</span></a>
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
        <a class="brand" href="{root}index.html">
          <span class="brand-mark">{pma_mark("dna-mark")}</span>
          <span class="brand-text"><b>{e(BOOK['title_fa'])}</b><small lang="en" dir="ltr">TRANSLATION &amp; STUDY GUIDE</small></span>
        </a>
        <p>ترجمهٔ فارسی و راهنمای مطالعهٔ کتاب <span lang="en" dir="ltr">Practical Malware Analysis: The Hands-On Guide to Dissecting Malicious Software</span> نوشتهٔ <span lang="en" dir="ltr">Michael Sikorski &amp; Andrew Honig</span>. صفحهٔ ۵ فایل PDF منبع می‌گوید این کتاب برای استفادهٔ عمومی و کاملاً رایگان منتشر شده و کپی، ترجمه و استفاده از آن با ذکر نام نویسنده مجاز است. این ترجمه غیررسمی، با کمک ترجمهٔ ماشینی و بدون ویرایش کامل انسانی تهیه شده، ادعای اجازهٔ صریح ترجمه ندارد و حق نشر اثر اصلی از آنِ نویسندگان و ناشر است. آزمایشگاه‌ها شبیه‌سازی آفلاین‌اند و هیچ بدافزار واقعی اجرا نمی‌شود.</p>
      </div>
      <div class="foot-col">
        <h3>مسیرهای کتاب</h3>
        <a href="{root}index.html">خانهٔ کتاب</a>
        <a href="{root}translation/index.html">ترجمهٔ کامل کتاب</a>
        <a href="{root}index.html#roadmap">نقشهٔ راه ۶ بخش + پیوست‌ها</a>
        <a href="{root}labs.html">۶ آزمایشگاه تعاملی</a>
        <a href="{root}resources.html">منابع و واژه‌نامه</a>
      </div>
      <div class="foot-col">
        <h3>یادآوری</h3>
        <p class="foot-note">نویسندگان کتاب <span lang="en" dir="ltr">Michael Sikorski</span> و <span lang="en" dir="ltr">Andrew Honig</span> هستند. آنچه در این سایت می‌خوانی ترجمهٔ غیررسمی فارسی با کمک ابزارهای ترجمهٔ ماشینی است، نه اثری رسمی یا مورد تأیید نویسندگان یا ناشر. هرگز بدافزار واقعی را بیرون از محیط آزمایشگاهی ایزوله و مجاز اجرا نکن؛ آزمایشگاه‌های این سایت کاملاً ساختگی و آفلاین‌اند.</p>
        <a class="foot-lib" href="{lib}">{icon("book", "ico")} کتابخانهٔ gray-deer</a>
      </div>
    </div>
    <div class="container foot-bottom">
      <span>© ۲۰۲۶ gray-deer · ترجمهٔ فارسی برای مطالعهٔ آموزشی · یادگیری مسئولانه</span>
      <span class="foot-signal"><i></i> OFFLINE · SAFE SIMULATIONS ONLY</span>
    </div>
  </footer>

  <script src="{root}assets/js/app.js" defer></script>
</body>
</html>
"""


# --------------------------------------------------------------------------
# Home page
# --------------------------------------------------------------------------
def unit_card(u, delay=0):
    uid = u["u"]
    lab = LABS.get(u["lab"]) if u["lab"] else None
    part = PART_BY_N.get(u["part"])
    lab_badge = f'<span class="ch-lab">{icon("flask", "ico")} آزمایشگاه</span>' if lab else ""
    search = " ".join([
        u["fa"], u["en"], u["tagline"], " ".join(u["concepts"]),
        (part["fa"] + " " + part["en"]) if part else "پیش‌درآمد Introduction",
    ]).lower()
    return (
        f'<a class="ch-card reveal" href="translation/{unit_href(uid)}" '
        f'data-chapter="{uid}" data-search="{e(search)}" data-has-lab="{1 if lab else 0}" style="--d:{delay}ms">'
        f'<span class="ch-no">{e(unit_no(uid))}</span>'
        f'<div class="ch-body"><h3>{e(u["fa"])}</h3>'
        f'<p class="ch-en" lang="en" dir="ltr">{e(u["en"])}</p>'
        f'<p class="ch-tag">{e(u["tagline"])}</p></div>'
        f'<div class="ch-meta"><span class="ch-trans">ترجمهٔ کامل</span>{lab_badge}<span class="ch-state">خوانده‌شده</span></div>'
        f'</a>'
    )


def render_home():
    part_html = []
    for p in PARTS:
        cards = [unit_card(UNIT_BY_U[uid], i * 40) for i, uid in enumerate(p["units"])]
        part_html.append(
            f'<section class="part-block" data-part="{p["n"]}" aria-labelledby="part-{p["n"]}">'
            f'<header class="part-head reveal">'
            f'<span class="part-no">{e(part_no_label(p))}</span>'
            f'<div class="part-title"><h2 id="part-{p["n"]}">{e(p["fa"])}</h2>'
            f'<p class="part-en" lang="en" dir="ltr">{e(p["en"])}</p></div>'
            f'<p class="part-desc">{e(p["desc"])}</p>'
            f'</header>'
            f'<div class="chapter-grid">{"".join(cards)}</div>'
            f'</section>'
        )

    term_lines = [
        '<span class="c">C:\\&gt;</span> strings -n 8 sample.exe | findstr /i http',
        '<span class="g">http://update-check.example/gate.php</span>',
        '<span class="c">C:\\&gt;</span> python xor.py --key 0x12 dump.bin',
        '<span class="r">MZ</span> <span class="d">90 00 03 00 00 00 04 00 ...</span>',
        '<span class="c">[!]</span> .rsrc entropy = <span class="r">7.92</span> → packed?',
        '<span class="c">[+]</span> CreateRemoteThread · VirtualAllocEx · WriteProcessMemory<span class="cursor"></span>',
    ]
    term_html = "".join(f'<div class="line">{ln}</div>' for ln in term_lines)

    body = f"""
    <!-- HERO -->
    <section class="hero">
      <div class="container hero-grid">
        <div class="hero-copy">
          <div class="eyebrow"><span class="pulse"></span> PERSIAN TRANSLATION + STUDY GUIDE<span class="eyebrow-more"> · 6 PARTS / 21 CHAPTERS / 6 LABS</span></div>
          <h1>تحلیل عملی <span class="grad">بدافزار</span></h1>
          <p class="hero-en" lang="en" dir="ltr">{e(BOOK['title_en'])}</p>
          <p class="hero-sub-en" lang="en" dir="ltr">{e(BOOK['subtitle_en'])}</p>
          <p class="hero-lead">ترجمهٔ فارسی کتاب کلاسیک مایکل سیکورسکی و اندرو هونیگ دربارهٔ کالبدشکافی نرم‌افزار مخرب؛ از تحلیل ایستا و پویا و کار با IDA Pro، OllyDbg و WinDbg تا رفتارشناسی، کدگذاری داده‌ها، شکستن ضدتحلیل‌ها، بسته‌گشایی، شل‌کد، C++ و بدافزار ۶۴ بیتی. در کنار ترجمهٔ کامل، شش آزمایشگاه تعاملی آفلاین، نمونه‌های واقعی و واژه‌نامهٔ فارسی در دسترس است.</p>
          <p class="hero-author">نویسندگان کتاب: <b lang="en" dir="ltr">{e(BOOK['author_en'])}</b> <span>·</span> <span>ترجمهٔ غیررسمی برای مطالعهٔ آموزشی + آزمایشگاه‌های آفلاین</span></p>
          <div class="hero-cta">
            <a class="btn btn-crimson" href="translation/ch00.html">شروع ترجمه از فصل صفر {icon("arrow", "ico")}</a>
            <a class="btn btn-ink js-continue" href="translation/ch00.html" hidden>ادامهٔ مطالعه</a>
            <a class="btn btn-ghost" href="translation/index.html">{icon("book", "ico")} یادداشت منبع و فهرست ترجمه</a>
            <a class="btn btn-ghost" href="labs.html">{icon("flask", "ico")} آزمایشگاه‌های تعاملی</a>
          </div>
          <dl class="hero-stats">
            <div><dt>PARTS</dt><dd><b>۶</b><span>بخش اصلی</span></dd></div>
            <div><dt>CHAPTERS</dt><dd><b>۲۱</b><span>فصل</span></dd></div>
            <div><dt>LABS</dt><dd><b>۶</b><span>آزمایشگاه</span></dd></div>
            <div><dt>UNITS</dt><dd><b>۲۷</b><span>واحد مطالعه</span></dd></div>
          </dl>
        </div>

        <div class="hero-art" aria-label="جلد کتاب تحلیل عملی بدافزار">
          <div class="art-orbit orbit-a" aria-hidden="true"></div>
          <div class="art-orbit orbit-b" aria-hidden="true"></div>
          <div class="pma-scene">
            <div class="pma-ring" aria-hidden="true"></div>
            <div class="pma-ring-2" aria-hidden="true"></div>
            <span class="pma-strip" aria-hidden="true">PMALAB // STATIC + DYNAMIC // SAMPLE 01</span>
            <div class="cover3d" data-tilt>
              <div class="cover3d-inner">
                <img src="assets/img/cover.jpg" alt="جلد کتاب Practical Malware Analysis نوشتهٔ Michael Sikorski و Andrew Honig" width="968" height="1280">
                <span class="cover-edge" aria-hidden="true"></span>
              </div>
              <span class="float-tag tag-1">۶ بخش · ۲۱ فصل</span>
              <span class="float-tag tag-2">ترجمهٔ کامل فارسی</span>
            </div>
            <div class="pma-term" aria-hidden="true">
              <div class="pma-term-bar"><i></i><i></i><i></i><span>analyst@pmalab: ~/samples</span></div>
              <div class="pma-term-body">{term_html}</div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- PROGRESS + NOTE -->
    <section class="container home-band">
      <div class="progress-card reveal">
        <div class="progress-top">
          <div>
            <span class="mini-kicker">PROGRESS / پیشرفت مطالعه</span>
            <h2>مسیر تو در کتاب</h2>
          </div>
          <p class="progress-num"><b data-progress-count>۰</b><span>از ۲۷ واحد</span></p>
        </div>
        <div class="progress-track" role="progressbar" aria-label="پیشرفت مطالعه" aria-valuemin="0" aria-valuemax="27" aria-valuenow="0" data-progress-track><i data-progress-bar></i></div>
        <p class="progress-hint" data-progress-hint>هنوز واحدی را علامت نزده‌ای؛ از فصل صفر شروع کن و هر بخش را که تمام کردی علامت بزن.</p>
      </div>
      <aside class="safety-card reveal" style="--d:80ms">
        <span class="mini-kicker">SOURCE NOTE / یادداشت منبع</span>
        <h2>ترجمهٔ غیررسمی با ذکر نام نویسندگان</h2>
        <p>صفحهٔ ۵ فایل PDF منبع (یادداشت روی جلد) می‌گوید کتاب برای استفادهٔ عمومی و کاملاً رایگان منتشر شده و کپی، ترجمه و استفاده از آن با ذکر نام نویسنده مجاز است. این ترجمه با ذکر نام <b lang="en" dir="ltr">Michael Sikorski</b> و <b lang="en" dir="ltr">Andrew Honig</b> و فقط برای مطالعهٔ آموزشی عرضه می‌شود؛ ترجمه غیررسمی و با کمک ابزارهای ماشینی انجام شده، ویرایش کامل انسانی نشده و ادعای اجازهٔ صریح ترجمه وجود ندارد. حق نشر اثر اصلی از آنِ نویسندگان و ناشر است. آزمایشگاه‌ها شبیه‌سازی آفلاین و بدون هیچ بدافزار واقعی‌اند.</p>
      </aside>
    </section>

    <!-- ROADMAP -->
    <section class="roadmap" id="roadmap">
      <div class="container">
        <div class="section-head reveal">
          <div>
            <div class="eyebrow"><span class="pulse"></span> ROADMAP / نقشهٔ راه</div>
            <h2>شش بخش، ۲۱ فصل، سه پیوست و نمایه</h2>
          </div>
          <p>روی هر واحد کلیک کن تا مستقیم وارد متن فارسی شوی. فصل‌های دارای آزمایشگاه با نشان «آزمایشگاه» مشخص‌اند و پیشرفت مطالعه در همین مرورگر ذخیره می‌شود. برای مرور سریع‌تر می‌توانی بین «دارای آزمایشگاه»، «خوانده‌نشده» و «خوانده‌شده» جابه‌جا شوی.</p>
        </div>

        <div class="toolbar reveal">
          <label class="search-box">
            {icon("search", "ico")}
            <input type="search" id="chapterSearch" placeholder="جست‌وجو در عنوان، موضوع یا کلیدواژه‌ها…" aria-label="جست‌وجو در فصل‌ها" autocomplete="off">
          </label>
          <div class="filters" role="group" aria-label="پالایش فصل‌ها">
            <button type="button" class="filter-chip active" data-filter="all" aria-pressed="true">همه</button>
            <button type="button" class="filter-chip" data-filter="lab" aria-pressed="false">دارای آزمایشگاه</button>
            <button type="button" class="filter-chip" data-filter="unread" aria-pressed="false">خوانده‌نشده</button>
            <button type="button" class="filter-chip" data-filter="read" aria-pressed="false">خوانده‌شده</button>
          </div>
          <span class="search-count" data-search-count>۲۷ واحد</span>
        </div>
        <p class="empty-search" data-empty-search hidden>واحدی با این مشخصات پیدا نشد. عبارت دیگری امتحان کن یا پالایش را روی «همه» بگذار.</p>

        <div class="parts pma-parts" data-parts>
          {''.join(part_html)}
        </div>
      </div>
    </section>

    <!-- HOW TO READ -->
    <section class="container method-section">
      <div class="section-head reveal">
        <div>
          <div class="eyebrow"><span class="pulse"></span> METHOD / روش مطالعه</div>
          <h2>چطور از این ترجمه بیشترین استفاده را ببریم؟</h2>
        </div>
      </div>
      <div class="method-grid">
        <article class="method-card reveal"><span class="method-no">۰۱</span><h3>ترجمه را بخوان</h3><p>هر واحد را از متن فارسی بخوان، سرعنوان‌ها، شکل‌ها و نمونه‌کدها را دنبال کن و پس از پایان آن را «خوانده‌شده» علامت بزن تا مسیر ادامه پیدا کند.</p></article>
        <article class="method-card reveal" style="--d:70ms"><span class="method-no">۰۲</span><h3>آزمایشگاه را تمرین کن</h3><p>شش آزمایشگاه آفلاین، کاوش سرآیند PE، ماشین گام‌به‌گام x86، رمزگشایی XOR/ROT/Base64، خط زمانی رفتار، آزمون‌های ضد دیباگ و تحلیل شل‌کد را بی‌خطر و دیداری تمرین می‌دهند.</p></article>
        <article class="method-card reveal" style="--d:140ms"><span class="method-no">۰۳</span><h3>واژه‌نامه و منابع را ببین</h3><p>در صفحهٔ منابع، واژه‌نامهٔ فارسی، اطلس ۲۷ واحد، جعبه‌ابزار تحلیل و چک‌لیست کوتاه تحلیل بدافزار را مرور کن تا تصویر کلی کتاب در ذهنت جمع شود.</p></article>
        <article class="method-card reveal" style="--d:210ms"><span class="method-no">۰۴</span><h3>مسئولانه به کار ببر</h3><p>همه‌چیز اینجا آموزشی و آفلاین است و در آزمایشگاه‌ها هیچ بدافزار واقعی اجرا نمی‌شود. تحلیل نمونهٔ واقعی را فقط در محیط ایزوله، آزمایشگاه مجاز یا با مجوز کتبی انجام بده.</p></article>
      </div>
    </section>

    <!-- CTA -->
    <section class="container cta-band">
      <div class="cta-panel reveal">
        <div>
          <span class="mini-kicker">READY / آماده‌ای؟</span>
          <h2>از فصل صفر شروع کن و مسیر ۲۷ واحدی را باز کن</h2>
          <p>ابتدا فصل صفر را بخوان تا با تعریف‌ها، انواع بدافزار و چهار رویکرد تحلیل آشنا شوی؛ سپس بخش‌های تحلیل پایه، تحلیل ایستای پیشرفته و تحلیل پویای پیشرفته را دنبال کن.</p>
        </div>
        <div class="cta-actions">
          <a class="btn btn-crimson" href="translation/ch00.html">شروع از فصل صفر {icon("arrow", "ico")}</a>
          <a class="btn btn-ghost" href="translation/index.html#toc">فهرست کامل ترجمه</a>
        </div>
      </div>
    </section>
    <script type="application/json" id="translatedUnits">{json.dumps(available_units())}</script>
    """
    desc = ("ترجمهٔ فارسی و راهنمای مطالعهٔ کتاب Practical Malware Analysis: The Hands-On Guide to Dissecting Malicious Software "
            "نوشتهٔ Michael Sikorski و Andrew Honig؛ ۶ بخش، ۲۱ فصل، پیوست‌ها، نمایه، ۶ آزمایشگاه تعاملی و منابع فارسی. "
            "ترجمهٔ غیررسمی با ذکر نام نویسندگان و بر پایهٔ یادداشت استفادهٔ عمومی صفحهٔ ۵ PDF منبع.")
    return shell("", "", desc, body, active="home", body_class="page-home")


# --------------------------------------------------------------------------
# Translation index + sidebar + unit pages
# --------------------------------------------------------------------------
def sidebar_index(root, current=None):
    idx_cls = ' class="current" aria-current="page"' if current == "toc" else ""
    blocks = []
    for p in PARTS:
        links = []
        for uid in p["units"]:
            u = UNIT_BY_U[uid]
            cls = ' class="current" aria-current="page"' if uid == current else ""
            links.append(
                f'<a href="{root}{unit_href(uid)}"{cls}><span class="side-no">{e(unit_no(uid))}</span>'
                f'<span>{e(u["fa"])}</span></a>'
            )
        blocks.append(
            f'<p class="side-label">{e(part_no_label(p))} · {e(p["fa"])}</p>'
            f'<nav class="side-nav">{"".join(links)}</nav>'
        )
    return (
        '<aside class="chapter-side translation-side"><details class="side-details" open>'
        f'<summary><span>فهرست ترجمهٔ کامل</span><span class="side-count">{fa(TOTAL_UNITS)} واحد</span></summary>'
        '<p class="side-label">شروع</p><nav class="side-nav">'
        f'<a href="{root}index.html"{idx_cls}><span class="side-no">§</span><span>یادداشت منبع و فهرست</span></a>'
        '</nav>'
        f'{"".join(blocks)}'
        '<p class="side-label">مسیرهای دیگر</p><nav class="side-nav">'
        f'<a href="{root}../index.html"><span class="side-no">⌂</span><span>خانهٔ کتاب و نقشهٔ راه</span></a>'
        f'<a href="{root}../labs.html"><span class="side-no">⚗</span><span>۶ آزمایشگاه تعاملی</span></a>'
        f'<a href="{root}../resources.html"><span class="side-no">☰</span><span>منابع و واژه‌نامه</span></a>'
        '</nav></details></aside>'
    )


def part_banner(p):
    if p["n"] == 7:
        en_label = "Appendices · Tools, Solutions & Index"
        fa_label = "پیوست‌ها · ابزارها، پاسخ‌ها و نمایه"
        no_small, no_big = "APP", "A–C"
    else:
        en_label = f"Part {p['n']} · {p['en']}"
        fa_label = f"بخش {fa2(p['n'])} · {p['fa']}"
        no_small, no_big = "PART", fa2(p["n"])
    return f"""
    <section class="part-banner reveal" aria-label="آغاز {e(fa_label)}">
      <div class="part-banner-no"><span>{no_small}</span><b>{no_big}</b></div>
      <div class="part-banner-body">
        <p class="part-banner-en" lang="en" dir="ltr">{e(en_label)}</p>
        <h2>{e(fa_label)}</h2>
        <p class="part-banner-desc">{e(p['desc'])}</p>
      </div>
    </section>"""


def credit_box():
    return f"""
    <aside class="credit-box reveal" aria-label="اعتبار و یادداشت منبع">
      <div class="credit-mark">{pma_mark("dna-mark")}</div>
      <div>
        <span class="mini-kicker">CREDIT &amp; SOURCE NOTE / اعتبار و یادداشت منبع</span>
        <h2>ترجمهٔ غیررسمی با ذکر نام نویسندگان</h2>
        <p>نویسندگان کتاب <b lang="en" dir="ltr">{e(BOOK['author_en'])}</b> هستند. صفحهٔ ۵ فایل PDF منبع می‌گوید: «این کتاب برای استفادهٔ عمومی و کاملاً رایگان منتشر شده است. کپی، ترجمه و استفاده از این محتوا در هر وب‌سایت یا بستر دیگری مجاز است، به شرط آنکه نام نویسنده ذکر شود. شما می‌توانید آن را در هر جا کپی یا ترجمه کنید تا زمانی که نام نویسنده را ذکر کنید. این هدیه‌ای برای همهٔ علاقه‌مندان به امنیت سایبری است.» این ترجمه غیررسمی، با کمک ابزارهای ترجمهٔ ماشینی و بدون ویرایش کامل انسانی تهیه شده است؛ ادعای اجازهٔ صریح ترجمه وجود ندارد و حق نشر اثر اصلی، جلد و مطالب آن از آنِ نویسندگان و ناشر است.</p>
        <p class="credit-en" lang="en" dir="ltr">“This book has been published for public use, completely free of charge. Copying, translating, and using this content on any website or platform is permitted, provided that the author's name is credited.”</p>
      </div>
    </aside>"""


def pager_html(root, uid):
    idx = UNIT_ORDER.index(uid)
    if idx > 0:
        pu = UNIT_ORDER[idx - 1]
        pl, pe = unit_label(pu)
        prev = (unit_href(pu, root), pl, pe)
    else:
        prev = (f"{root}index.html", "یادداشت منبع و فهرست", "Front matter & contents")
    if idx < len(UNIT_ORDER) - 1:
        nu = UNIT_ORDER[idx + 1]
        nl, ne = unit_label(nu)
        nxt = (unit_href(nu, root), nl, ne)
    else:
        nxt = (f"{root}../labs.html", "آزمایشگاه‌های تعاملی", "6 offline labs")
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
    lab = LABS.get(u["lab"]) if u["lab"] else None
    if uid == "front":
        label = "پیشگفتار و مقدمه"
    elif uid == "index":
        label = "نمایهٔ موضوعی"
    elif u["kind"] == "appendix":
        label = f'پیوست {u["label"]}: {u["fa"]}'
    else:
        label = f'فصل {fa2(u["n"])}: {u["fa"]}'
    if uid == "index":
        status = "فهرست جست‌وجوپذیر"
    elif lab:
        status = "ترجمه + آزمایشگاه"
    else:
        status = "ترجمهٔ کامل"
    return (
        f'<li class="toc-item"><a href="{unit_href(uid)}" aria-label="{e(label)}">'
        f'<span class="toc-no">{e(unit_no(uid))}</span>'
        f'<span class="toc-body"><span class="toc-title">{e(u["fa"])}</span>'
        f'<span class="toc-en" lang="en" dir="ltr">{e(u["en"])}</span>'
        f'<span class="toc-tag">{e(u["tagline"])}</span></span>'
        f'<span class="toc-status toc-done">{e(status)}</span></a></li>'
    )


def toc_section():
    parts_html = []
    for p in PARTS:
        items = "".join(toc_item(uid) for uid in p["units"])
        if p["n"] == 0:
            no = "شروع"
            en = "Getting started"
        elif p["n"] == 7:
            no = "پیوست"
            en = "Appendices · Tools, solutions & index"
        else:
            no = f'بخش {fa2(p["n"])}'
            en = f'Part {p["n"]} · {p["en"]}'
        parts_html.append(
            f'<section class="toc-part reveal" id="part-{p["n"]}" aria-labelledby="toc-part-{p["n"]}">'
            '<header class="toc-part-head">'
            f'<span class="toc-part-no">{no}</span>'
            f'<div><p class="toc-part-en" lang="en" dir="ltr">{e(en)}</p>'
            f'<h3 id="toc-part-{p["n"]}">{e(p["fa"])}</h3>'
            f'<p class="toc-part-desc">{e(p["desc"])}</p></div>'
            f'</header><ol class="toc-list">{items}</ol></section>'
        )
    return f"""
    <section class="translation-toc" id="toc" aria-labelledby="toc-title">
      <div class="section-head reveal">
        <div>
          <div class="eyebrow"><span class="pulse"></span> CONTENTS / فهرست مطالب</div>
          <h2 id="toc-title">پیش‌گفتار، ۲۱ فصل، سه پیوست و نمایه</h2>
        </div>
        <p>فهرست کامل کتاب به ترتیب متن اصلی. هر ۲۷ واحد به فارسی ترجمه شده‌اند و با کلیک روی هر عنوان مستقیم به همان واحد می‌روی. فصل‌های دارای آزمایشگاه در صفحهٔ آزمایشگاه‌ها تمرین تعاملی دارند و نمایهٔ موضوعی صفحهٔ جست‌وجوی جداگانه دارد.</p>
      </div>
      <div class="toc-parts">{''.join(parts_html)}</div>
    </section>"""


def render_translation_index():
    body = f"""
    <section class="page-hero translation-hero">
      <div class="container trans-hero-grid">
        <div class="trans-hero-copy">
          <div class="eyebrow"><span class="pulse"></span> PERSIAN TRANSLATION · PRACTICAL MALWARE ANALYSIS<span class="eyebrow-more"> · 6 PARTS / 21 CHAPTERS</span></div>
          <h1>تحلیل عملی <span class="grad">بدافزار</span></h1>
          <p class="hero-en" lang="en" dir="ltr">{e(BOOK['title_en'])}</p>
          <p class="hero-sub-en" lang="en" dir="ltr">{e(BOOK['subtitle_en'])} · {e(BOOK['author_en'])}</p>
          <p class="page-hero-lead">ترجمهٔ فارسی کتاب <b>تحلیل عملی بدافزار</b>، از تعریف‌ها و انواع بدافزار و ساخت آزمایشگاه ایزوله تا تحلیل ایستا و پویا، دیس‌اسمبلی x86، IDA Pro، OllyDbg و WinDbg، رفتارشناسی، کدگذاری داده‌ها، امضاهای شبکه‌ای، ضد دیس‌اسمبلی، ضد اشکال‌زدایی، ضد ماشین مجازی، بسته‌گشایی، شل‌کد، C++ و بدافزار ۶۴ بیتی؛ به همراه پیوست‌های ابزارها، پاسخ آزمایشگاه‌ها و نمایهٔ موضوعی. این ترجمه غیررسمی، با ذکر نام نویسندگان و برای مطالعهٔ آموزشی عرضه می‌شود.</p>
          <p class="hero-author">نویسندگان کتاب: <b lang="en" dir="ltr">{e(BOOK['author_en'])}</b> <span>·</span> <span>ترجمهٔ غیررسمی برای مطالعهٔ آموزشی</span></p>
          <div class="hero-cta">
            <a class="btn btn-crimson" href="ch00.html">شروع از فصل صفر {icon("arrow", "ico")}</a>
            <a class="btn btn-ghost" href="#toc">{icon("book", "ico")} فهرست کامل مطالب</a>
            <a class="btn btn-ghost" href="../labs.html">{icon("flask", "ico")} آزمایشگاه‌های تعاملی</a>
          </div>
        </div>
        <div class="trans-hero-art pma-cover" aria-label="جلد کتاب">
          <div class="art-orbit orbit-a" aria-hidden="true"></div>
          <div class="art-orbit orbit-b" aria-hidden="true"></div>
          <div class="cover3d" data-tilt>
            <div class="cover3d-inner">
              <img src="../assets/img/cover.jpg" alt="جلد کتاب Practical Malware Analysis نوشتهٔ Michael Sikorski و Andrew Honig" width="968" height="1280">
              <span class="cover-edge" aria-hidden="true"></span>
            </div>
            <span class="float-tag tag-1">ترجمهٔ کامل فارسی</span>
            <span class="float-tag tag-2">۶ بخش · ۲۱ فصل</span>
          </div>
        </div>
      </div>
    </section>

    <div class="container translation-index-layout">
      {sidebar_index("", current="toc")}
      <div class="translation-index-main">
        <section class="permission-card reveal" id="source-note" aria-labelledby="source-note-title">
          <div class="permission-head">
            <span class="permission-seal">{icon("check", "ico")}</span>
            <div>
              <span class="mini-kicker">SOURCE NOTE / یادداشت منبع و استفادهٔ عمومی</span>
              <h2 id="source-note-title">آنچه صفحهٔ ۵ کتاب منبع می‌گوید</h2>
            </div>
          </div>
          <blockquote lang="en" dir="ltr">“This book has been published for public use, completely free of charge. Copying, translating, and using this content on any website or platform is permitted, provided that the author's name is credited. You are free to copy or translate it anywhere as long as you include the author's name. This is a gift for all cybersecurity enthusiasts.”<cite>— Overlaid notice, PDF page 5</cite></blockquote>
          <p class="permission-fa"><b>ترجمه:</b> «این کتاب برای استفادهٔ عمومی و کاملاً رایگان منتشر شده است. کپی، ترجمه و استفاده از این محتوا در هر وب‌سایت یا بستر دیگری مجاز است، به شرط آنکه نام نویسنده ذکر شود. شما می‌توانید آن را در هر جا کپی یا ترجمه کنید تا زمانی که نام نویسنده را ذکر کنید. این هدیه‌ای برای همهٔ علاقه‌مندان به امنیت سایبری است.»</p>
          <p class="permission-note">این ترجمهٔ فارسی با ذکر نام نویسندگان، <b lang="en" dir="ltr">{e(BOOK['author_en'])}</b>، و بر پایهٔ همین یادداشت منبع، فقط برای مطالعه و آموزش عرضه می‌شود. اینجا ادعا نمی‌کنیم که اجازهٔ صریحی برای ترجمه گرفته شده است؛ حق نشر اثر اصلی، جلد و مطالب آن از آنِ نویسندگان و ناشر (<span lang="en" dir="ltr">{e(BOOK['publisher'])}</span>) است. ترجمه غیررسمی است، با کمک ابزارهای ترجمهٔ ماشینی و ویرایش ساختاری انجام شده و ویرایش کامل انسانی نشده است. پوشش ترجمه شامل پیش‌گفتار و مقدمه، فصل ۰ تا ۲۱، پیوست‌های A تا C (از جمله پاسخ کامل آزمایشگاه‌ها) و نمایهٔ موضوعی است.</p>
        </section>

        <article class="chapter translation-front translation-body" aria-label="دربارهٔ این ترجمه">
          <h2 id="about-translation">دربارهٔ این ترجمه</h2>
          <p>این بخش متن فارسی کتاب <b>Practical Malware Analysis: The Hands-On Guide to Dissecting Malicious Software</b> نوشتهٔ <b>Michael Sikorski</b> و <b>Andrew Honig</b> را در ۲۷ واحد مطالعاتی عرضه می‌کند: پیش‌گفتار و مقدمه، فصل ۰ (مبانی تحلیل بدافزار)، فصل‌های ۱ تا ۲۱، پیوست A (توابع مهم ویندوز)، پیوست B (ابزارهای تحلیل بدافزار)، پیوست C (پاسخ آزمایشگاه‌ها) و نمایهٔ موضوعی.</p>
          <p>واحدها در شش بخش اصلی کتاب گروه‌بندی شده‌اند: تحلیل پایه، تحلیل ایستای پیشرفته، تحلیل پویای پیشرفته، کارکرد بدافزار، مقابله با مهندسی معکوس و موضوعات ویژه؛ به همراه پیش‌درآمد و پیوست‌ها. شکل‌های کتاب (۱۴۶ تصویر استخراج‌شده از PDF منبع) در جای خود آمده‌اند و در انتهای هر صفحهٔ مطالعه، اصطلاح‌های فنی همان بخش با معادل انگلیسی و توضیح کوتاه فارسی آورده شده است.</p>
          <p>ترجمه با کمک ابزارهای ترجمهٔ ماشینی و ویرایش ساختاری انجام شده است؛ بنابراین ممکن است در برخی جمله‌ها لحن ماشینی یا خطای نگارشی دیده شود. نام ابزارها، دستورها، نام APIها و نمونه‌کدها تا حد امکان به شکل اصلی نگه داشته شده‌اند. این ترجمه یک اثر رسمی یا مورد تأیید نویسندگان یا ناشر نیست و هدف آن صرفاً کمک به مطالعهٔ فارسی‌زبانان است. اگر به متن اصلی دسترسی داری، برای ارجاع دقیق به کتاب چاپی یا PDF اصلی مراجعه کن.</p>
        </article>
      </div>
    </div>

    <div class="container">{toc_section()}</div>
    """
    desc = ("ترجمهٔ فارسی کتاب Practical Malware Analysis نوشتهٔ Michael Sikorski و Andrew Honig: "
            "یادداشت منبع، پیش‌گفتار، فصل ۰ تا ۲۱ در شش بخش، پیوست‌های A تا C، نمایهٔ موضوعی و فهرست کامل مطالب.")
    return shell("../", "ترجمهٔ کامل کتاب", desc, body, active="translation",
                 body_class="page-translation page-translation-index")


def example_box(uid):
    ex = EXAMPLES.get(uid)
    if not ex:
        return ""
    tags = "".join(f'<span>{e(t)}</span>' for t in ex.get("tags", []))
    tag_html = f'<div class="tag-row" aria-label="برچسب‌ها">{tags}</div>' if tags else ""
    return f"""
        <aside class="realworld reveal" aria-label="نمونهٔ واقعی">
          <span class="rw-kicker"><i></i> REAL-WORLD EXAMPLE / نمونهٔ واقعی</span>
          <h3>{e(ex['title'])}</h3>
          <p>{e(ex['text'])}</p>
          <p class="rw-takeaway"><b>درس کلیدی:</b> {e(ex['takeaway'])}</p>
          {tag_html}
        </aside>"""


def page_gloss(uid):
    items = []
    for key in UNIT_TERMS.get(uid, []):
        if key not in GLOSSARY:
            continue
        fa_t, en, desc = GLOSSARY[key]
        items.append(
            f'<div class="page-gloss-item"><dt>{e(fa_t)} <code lang="en" dir="ltr">{e(en)}</code></dt>'
            f'<dd>{e(desc)}</dd></div>'
        )
    if not items:
        return ""
    return f"""
        <section class="page-gloss reveal" aria-labelledby="page-gloss-title">
          <div class="page-gloss-head">
            <div>
              <span class="mini-kicker">GLOSSARY / واژه‌نامهٔ همین صفحه</span>
              <h2 id="page-gloss-title">اصطلاح‌های فنی این بخش</h2>
            </div>
            <a href="../resources.html#glossary">واژه‌نامهٔ کامل {fa(len(GLOSSARY))} اصطلاحی ←</a>
          </div>
          <dl class="page-gloss-grid">{''.join(items)}</dl>
          <p class="page-gloss-note">توضیح‌ها خلاصه و آموزشی‌اند؛ معادل انگلیسی برای جست‌وجو و ارجاع به متن اصلی آمده است.</p>
        </section>"""


def render_unit(uid):
    raw = read_md(uid)
    body_html, heads, _title = md2html.md_to_html(raw)
    words = len(raw.split())
    mins = reading_minutes(raw)
    u = UNIT_BY_U[uid]
    lab = LABS.get(u["lab"]) if u["lab"] else None

    if uid == "front":
        crumbs = ('<nav class="crumbs" aria-label="مسیر صفحه">'
                  '<a href="../index.html">خانهٔ کتاب</a><span>/</span>'
                  '<a href="index.html">ترجمهٔ کامل</a><span>/</span>'
                  '<span>پیش‌گفتار و مقدمه</span></nav>')
        kicker = '<span class="pill pill-crimson">ترجمهٔ کامل · پیش‌گفتار و مقدمه</span><span class="pill">پیش‌درآمد</span>'
        en = u["en"]
        banner = ""
        title_tag = "ترجمهٔ پیش‌گفتار و مقدمه"
        desc = ("ترجمهٔ فارسی پیش‌گفتار، سپاس‌گزاری‌ها و مقدمهٔ کتاب Practical Malware Analysis نوشتهٔ "
                "Michael Sikorski و Andrew Honig.")
    elif uid == "index":
        p = PART_BY_N[u["part"]]
        crumbs = ('<nav class="crumbs" aria-label="مسیر صفحه">'
                  '<a href="../index.html">خانهٔ کتاب</a><span>/</span>'
                  '<a href="index.html">ترجمهٔ کامل</a><span>/</span>'
                  f'<a href="index.html#part-{p["n"]}">{e(part_no_label(p))} · {e(p["fa"])}</a><span>/</span>'
                  '<span>نمایهٔ موضوعی</span></nav>')
        kicker = '<span class="pill pill-crimson">ترجمهٔ کامل · نمایهٔ موضوعی</span><span class="pill">جست‌وجوپذیر</span>'
        en = u["en"]
        banner = ""
        title_tag = "نمایهٔ موضوعی"
        desc = ("نمایهٔ موضوعی فارسی کتاب Practical Malware Analysis نوشتهٔ Michael Sikorski و Andrew Honig، "
                "با ارجاع به شمارهٔ صفحات کتاب اصلی و جست‌وجوی درون‌صفحه‌ای.")
    elif u["kind"] == "appendix":
        p = PART_BY_N[u["part"]]
        crumbs = ('<nav class="crumbs" aria-label="مسیر صفحه">'
                  '<a href="../index.html">خانهٔ کتاب</a><span>/</span>'
                  '<a href="index.html">ترجمهٔ کامل</a><span>/</span>'
                  f'<a href="index.html#part-{p["n"]}">{e(part_no_label(p))} · {e(p["fa"])}</a><span>/</span>'
                  f'<span>پیوست {e(u["label"])}</span></nav>')
        kicker = (f'<span class="pill pill-crimson">ترجمهٔ کامل · پیوست {e(u["label"])}</span>'
                  f'<span class="pill">پیوست‌ها</span>')
        en = f'Appendix {u["label"]} · {u["en"]}'
        banner = part_banner(p) if p["units"][0] == uid else ""
        title_tag = f"ترجمهٔ پیوست {u['label']} · {u['fa']}"
        desc = (f"ترجمهٔ فارسی پیوست {u['label']} کتاب Practical Malware Analysis نوشتهٔ Michael Sikorski و Andrew Honig: "
                f"{u['fa']} ({u['en']}).")
    else:
        p = PART_BY_N[u["part"]]
        n = u["n"]
        crumbs = ('<nav class="crumbs" aria-label="مسیر صفحه">'
                  '<a href="../index.html">خانهٔ کتاب</a><span>/</span>'
                  '<a href="index.html">ترجمهٔ کامل</a><span>/</span>'
                  f'<a href="index.html#part-{p["n"]}">{e(part_no_label(p))} · {e(p["fa"])}</a><span>/</span>'
                  f'<span>فصل {fa2(n)}</span></nav>')
        if n == 0:
            kicker = '<span class="pill pill-crimson">ترجمهٔ کامل · فصل ۰</span><span class="pill">پیش‌درآمد</span>'
        else:
            kicker = (f'<span class="pill pill-crimson">ترجمهٔ کامل · فصل {fa2(n)} از ۲۱</span>'
                      f'<span class="pill">بخش {fa(p["n"])} · {e(p["fa"])}</span>')
        en = f'Chapter {n} · {u["en"]}'
        banner = part_banner(p) if p["units"][0] == uid else ""
        title_tag = f"ترجمهٔ فصل {fa2(n)} · {u['fa']}"
        desc = (f"ترجمهٔ کامل فارسی فصل {fa2(n)} کتاب Practical Malware Analysis نوشتهٔ Michael Sikorski و Andrew Honig: "
                f"{u['fa']} ({u['en']}).")

    h1 = u["fa"]
    tagline = u["tagline"]

    actions = (
        f'<button type="button" class="btn btn-ink js-complete" data-complete="{uid}">'
        f'{icon("check", "ico")} علامت‌گذاری به‌عنوان خوانده‌شده</button>'
    )
    if lab:
        actions += (f'<a class="btn btn-ghost" href="../labs.html#{lab["lid"]}">'
                    f'{icon("flask", "ico")} آزمایشگاه مرتبط</a>')
    actions += (f'<span class="read-time">{icon("clock", "ico")} حدود {fa(mins)} دقیقه · '
                f'{fa(f"{words:,}".replace(",", "٬"))} کلمه</span>')

    lab_html = ""
    if lab:
        lab_html = (
            f'<aside class="lab-callout reveal"><div class="lab-callout-icon">{icon("flask", "ico")}</div>'
            f'<div><span class="mini-kicker">LAB / آزمایشگاه تعاملی</span><h2>{e(lab["name"])}</h2>'
            f'<p>{e(lab["desc"])}</p>'
            f'<a class="btn btn-crimson btn-sm" href="../labs.html#{lab["lid"]}">رفتن به آزمایشگاه {icon("arrow", "ico")}</a>'
            f'</div></aside>'
        )

    if uid == "index":
        entry_count = body_html.count("<li>")
        toc_box = ""
        body_block = f"""
        <div class="index-tools reveal">
          <label class="search-box">
            {icon("search", "ico")}
            <input type="search" id="indexSearch" placeholder="جست‌وجو در نمایه… مثلاً Zeus، XOR، OEP، Process Monitor" aria-label="جست‌وجو در نمایه" autocomplete="off">
          </label>
          <span class="search-count" data-index-count>{fa(entry_count)} مدخل</span>
        </div>
        <p class="empty-search" data-index-empty hidden>مدخلی با این عبارت پیدا نشد. عبارت دیگری امتحان کن.</p>
        <div class="translation-body index-body" id="indexBody">
          {body_html}
        </div>"""
    else:
        heads_for_toc = [h for h in heads if h[0] in (2, 3)]
        toc = toc_list(heads_for_toc)
        toc_open = ' open' if len(heads_for_toc) <= 12 else ''
        toc_box = f"""
        <details class="toc-box reveal translation-toc-box"{toc_open}>
          <summary>{icon("book", "ico")} در این {'بخش' if uid in ('front', 'appendix-a', 'appendix-b') else 'فصل'} می‌خوانید</summary>
          {toc}
        </details>""" if toc else ""
        body_block = f'<div class="translation-body">{body_html}</div>'

    index_cls = " page-subject-index" if uid == "index" else ""
    body = f"""
    <div class="container chapter-layout">
      {sidebar_index("", current=uid)}
      <article class="chapter translation-page" data-chapter="{uid}" data-chapter-title="{e(u['fa'])}">
        {crumbs}

        <header class="chapter-head">
          <div class="chapter-kicker">{kicker}</div>
          <p class="chapter-en" lang="en" dir="ltr">{e(en)}</p>
          <h1>{e(h1)}</h1>
          <p class="chapter-tagline">{e(tagline)}</p>
          <div class="chapter-actions">{actions}</div>
          <p class="translation-credit-line">{icon("book", "ico")} ترجمهٔ غیررسمی با ذکر نام نویسندگان · نویسندگان کتاب: <b lang="en" dir="ltr">{e(BOOK['author_en'])}</b> · <a href="index.html#source-note">یادداشت منبع</a></p>
        </header>

        {banner}
        {toc_box}
        {body_block}

        {example_box(uid)}
        {page_gloss(uid)}
        {lab_html}
        {credit_box()}
        {pager_html("", uid)}
      </article>
    </div>
    """
    return shell("../", title_tag, desc, body, active="translation",
                 body_class=f"page-translation{index_cls}")


# --------------------------------------------------------------------------
# Labs page
# --------------------------------------------------------------------------
def lab_widget(lid):
    if lid == "pe":
        return f"""
        <div class="widget" data-widget="lab-pe">
          <h4>کاوشگر نمونهٔ PE — فایل ساختگی sample.exe</h4>
          <p class="widget-hint">{e(LABS['pe']['hint'])}</p>
          <div class="pma-bar" data-pe-bar role="group" aria-label="بخش‌های فایل اجرایی"></div>
          <div class="lab-stat-row" data-pe-stats><span class="lab-stat">در حال بارگذاری…</span></div>
          <div class="lab-row">
            <label>بخش مورد بررسی
              <select data-pe-section>
                <option value=".text">.text — کد اجرایی</option>
                <option value=".rdata">.rdata — داده‌های فقط‌خواندنی</option>
                <option value=".data">.data — داده‌های خواندنی/نوشتنی</option>
                <option value=".rsrc">.rsrc — منابع</option>
              </select>
            </label>
            <label class="switch"><input type="checkbox" data-pe-strings checked><span class="switch-ui" aria-hidden="true"></span><span>نمایش رشته‌های خوانا</span></label>
            <button type="button" class="btn btn-sm btn-crimson" data-pe-scan>اسکن آنتروپی همهٔ بخش‌ها</button>
          </div>
          <div class="lab-out fa" data-pe-out aria-live="polite">در حال بارگذاری کاوشگر…</div>
          <p class="lab-msg">این یک فایل نمونهٔ ساختگی برای تمرین است. در تحلیل واقعی، ابزارهایی مثل PEview یا CFF Explorer همین اطلاعات را از سرآیند PE می‌خوانند؛ آنتروپی نزدیک به ۸ در یک بخش معمولاً یعنی داده فشرده یا رمز شده و نشانهٔ بسته‌بندی است.</p>
        </div>"""
    if lid == "x86":
        return f"""
        <div class="widget" data-widget="lab-x86">
          <h4>ماشین گام‌به‌گام x86 — جمع، مقایسه و پشته</h4>
          <p class="widget-hint">{e(LABS['x86']['hint'])}</p>
          <div class="reg-grid" data-x86-regs></div>
          <div class="lab-row">
            <button type="button" class="btn btn-sm btn-crimson" data-x86-step>گام بعدی</button>
            <button type="button" class="btn btn-sm btn-ghost" data-x86-reset>شروع از نو</button>
            <span class="lab-stat" data-x86-status>EIP: <b>0x00401000</b></span>
          </div>
          <div class="lab-out" data-x86-out aria-live="polite"></div>
          <p class="lab-msg" data-x86-explain></p>
          <div class="lab-out" data-x86-stack aria-label="وضعیت پشته"></div>
          <p class="lab-msg">برنامهٔ نمونه: EAX=۵ و EBX=۳ را جمع می‌کند، نتیجه را با ۸ مقایسه می‌کند، از پرش شرطی می‌گذرد و مقدار را روی پشته می‌گذارد و در ECX برمی‌گرداند. بعد از پایان می‌توانی «شروع از نو» را بزنی.</p>
        </div>"""
    if lid == "encoding":
        return f"""
        <div class="widget" data-widget="lab-encoding">
          <h4>کارگاه رمزگشایی — XOR، ROT و Base64</h4>
          <p class="widget-hint">{e(LABS['encoding']['hint'])}</p>
          <div class="lab-row">
            <label>حالت
              <select data-enc-mode>
                <option value="xor">XOR تک‌بایتی</option>
                <option value="rot">ROT (جابه‌جایی حروف)</option>
                <option value="b64">Base64</option>
              </select>
            </label>
            <label>کلید / مقدار (برای XOR: هگز یا ده‌دهی، برای ROT: تعداد جایگاه)
              <input type="text" data-enc-key value="0x12" dir="ltr" autocomplete="off" spellcheck="false">
            </label>
          </div>
          <div class="lab-row">
            <label>ورودی (برای XOR و ROT: بایت‌های هگز؛ برای Base64: متن کدشده)
              <textarea data-enc-input rows="3" dir="ltr" spellcheck="false">5F 48 42 12 10 12 12 12</textarea>
            </label>
            <button type="button" class="btn btn-sm btn-crimson" data-enc-run>رمزگشایی</button>
          </div>
          <div class="lab-out" data-enc-out aria-live="polite">حالت XOR با کلید 0x12 آماده است؛ «رمزگشایی» را بزن.</div>
          <div class="pma-bytes" data-enc-bytes></div>
          <p class="lab-msg" data-enc-msg></p>
          <p class="lab-msg">Base64 کدگذاری است نه رمزنگاری؛ هر کسی می‌تواند آن را برگرداند. XOR با کلید کوتاه هم رمزنگاری ضعیفی است که با آزمودن کلیدهای تک‌بایتی (۰ تا ۲۵۵) یا حدس از سرآیندهای شناخته‌شده مثل <code>MZ</code> و <code>PK</code> شکسته می‌شود.</p>
        </div>"""
    if lid == "behavior":
        return f"""
        <div class="widget" data-widget="lab-behavior">
          <h4>خط زمانی رفتار — نمونهٔ ساختگی</h4>
          <p class="widget-hint">{e(LABS['behavior']['hint'])}</p>
          <div class="lab-checks" data-beh-filters>
            <label><input type="checkbox" data-beh-cat value="proc" checked> فرآیند</label>
            <label><input type="checkbox" data-beh-cat value="file" checked> فایل</label>
            <label><input type="checkbox" data-beh-cat value="reg" checked> رجیستری</label>
            <label><input type="checkbox" data-beh-cat value="net" checked> شبکه</label>
            <label><input type="checkbox" data-beh-cat value="anti" checked> ضد تحلیل</label>
            <label><input type="checkbox" data-beh-susp> فقط رویدادهای مشکوک</label>
          </div>
          <div class="lab-stat-row" data-beh-stats></div>
          <div class="trace-list" data-beh-list></div>
          <p class="lab-msg">هر ردیف یک رویداد ثبت‌شده در ابزارهای پایش (Process Monitor، Process Explorer، Regshot و Wireshark) را نشان می‌دهد. رویدادهایی با حاشیهٔ قرمز، رفتار مشکوک یا پرخطرند؛ ترکیب چند رویداد ساده، داستان رفتار بدافزار را می‌سازد.</p>
        </div>"""
    if lid == "antidebug":
        return f"""
        <div class="widget" data-widget="lab-antidebug">
          <h4>نمونهٔ ساختگی — پنج بررسی ضد دیباگ</h4>
          <p class="widget-hint">{e(LABS['antidebug']['hint'])}</p>
          <div class="lab-checks" data-ad-checks>
            <label><input type="checkbox" data-ad-check value="peb" checked> PEB.BeingDebugged</label>
            <label><input type="checkbox" data-ad-check value="window" checked> جست‌وجوی پنجرهٔ دیباگر</label>
            <label><input type="checkbox" data-ad-check value="ntglobal" checked> NtGlobalFlag</label>
            <label><input type="checkbox" data-ad-check value="int3" checked> تلهٔ Int 3 / SEH</label>
            <label><input type="checkbox" data-ad-check value="rdtsc" checked> زمان‌سنجی RDTSC</label>
          </div>
          <div class="lab-row">
            <label class="switch"><input type="checkbox" data-ad-bypass><span class="switch-ui" aria-hidden="true"></span><span>دور زدن بررسی‌ها (پچ شرط‌ها)</span></label>
            <button type="button" class="btn btn-sm btn-crimson" data-ad-run>اجرای نمونه</button>
          </div>
          <div class="lab-out fa" data-ad-out aria-live="polite">بررسی‌های دلخواه را روشن یا خاموش کن و «اجرای نمونه» را بزن.</div>
          <div class="lab-stat-row" data-ad-list></div>
          <p class="lab-msg">این شبیه‌سازی فرض می‌کند نمونه زیر یک دیباگر (مثلاً OllyDbg) اجرا می‌شود؛ پس هر بررسیِ فعال، دیباگر را تشخیص می‌دهد. با خاموش‌کردن همهٔ بررسی‌ها یا فعال‌کردن «دور زدن»، نمونه به اجرای عادی ادامه می‌دهد. در عمل، تحلیل‌گر با پچ‌کردن شرط‌ها، پنهان‌کردن دیباگر یا استفاده از نقطهٔ توقف سخت‌افزاری این بررسی‌ها را خنثی می‌کند.</p>
        </div>"""
    if lid == "shellcode":
        return f"""
        <div class="widget" data-widget="lab-shellcode">
          <h4>دیکودر و تحلیلگر الگوی شل‌کد</h4>
          <p class="widget-hint">{e(LABS['shellcode']['hint'])}</p>
          <div class="lab-row">
            <label>بایت‌های شل‌کد (هگز)
              <textarea data-sc-input rows="3" dir="ltr" spellcheck="false">82 82 82 82 FA 12 12 12 12 49 23 D2 42 7A 3C 76 7E 7E 7A 3C 77 6A 77 ED C2 D1</textarea>
            </label>
            <label>کلید XOR
              <input type="text" data-sc-key value="0x12" dir="ltr" autocomplete="off" spellcheck="false">
            </label>
            <button type="button" class="btn btn-sm btn-crimson" data-sc-run>دیکود و تحلیل</button>
          </div>
          <div class="lab-out" data-sc-out aria-live="polite">ورودی پیش‌فرض با کلید 0x12 رمز شده است؛ «دیکود و تحلیل» را بزن.</div>
          <div class="pma-bytes" data-sc-bytes></div>
          <div class="lab-stat-row" data-sc-stats></div>
          <div class="trace-list" data-sc-patterns></div>
          <p class="lab-msg">الگوهای علامت‌گذاری‌شده فقط برای آموزش تحلیل ایستا هستند: NOP sled معمولاً جای فرود اجرا را بزرگ می‌کند، <code>call/pop</code> آدرس فعلی را برای دسترسی به داده‌ها به دست می‌آورد (GetPC)، و <code>call eax</code> یا <code>call ebx</code> محمولهٔ بعدی را فراخوانی می‌کند. هیچ‌کدام از این بایت‌ها اینجا اجرا نمی‌شوند.</p>
        </div>"""
    return ""


def render_labs():
    lab_blocks = []
    for lid in LAB_ORDER:
        L = LABS[lid]
        u = UNIT_BY_U[L["unit"]]
        ch_label = f'فصل {fa2(u["n"])} · {u["fa"]}'
        lab_blocks.append(f"""
        <section class="lab-panel reveal" id="{L['lid']}" data-lab-panel="{lid}">
          <header class="lab-panel-head">
            <div class="lab-panel-title">
              <span class="lab-index">آزمایشگاه {fa2(L['n'])}</span>
              <h2>{e(L['name'])}</h2>
              <p>{e(L['desc'])}</p>
            </div>
            <div class="lab-panel-side">
              <a class="chip-link" href="translation/{unit_href(L['unit'])}">{e(ch_label)}</a>
              <button type="button" class="btn btn-sm btn-ink js-lab-done" data-lab-done="{L['lid']}">{icon("check", "ico")} این آزمایشگاه را انجام دادم</button>
            </div>
          </header>
          <div class="lab-widget">{lab_widget(lid)}</div>
          <footer class="lab-panel-foot"><span class="mini-kicker">چه چیزی یاد می‌گیریم؟</span><p>{e(L['learn'])}</p></footer>
        </section>""")
    chips = "".join(
        f'<a class="lab-chip" href="#{LABS[lid]["lid"]}"><span>{fa2(LABS[lid]["n"])}</span>{e(LABS[lid]["name"])}</a>'
        for lid in LAB_ORDER
    )
    body = f"""
    <section class="page-hero">
      <div class="container">
        <div class="eyebrow"><span class="pulse"></span> LABS / ۶ آزمایشگاه تعاملی</div>
        <h1>آزمایشگاه‌های <span class="grad">تحلیل بدافزار</span></h1>
        <p class="page-hero-lead">این شش آزمایشگاه مفاهیم کلیدی فصل‌های ۱، ۴، ۱۱، ۱۳، ۱۶ و ۱۹ را به‌صورت دیداری و تعاملی تمرین می‌دهند: کاوش سرآیند PE و رشته‌ها، اجرای گام‌به‌گام دستورهای x86، رمزگشایی XOR/ROT/Base64، تحلیل خط زمانی رفتار، آزمون‌های ضد اشکال‌زدایی و دیکود و تحلیل الگوی شل‌کد. همه‌چیز کاملاً در مرورگر و آفلاین اجرا می‌شود؛ هیچ فایل یا کد مخربی اجرا نمی‌شود و هیچ درخواست شبکه‌ای فرستاده نمی‌شود. برای یادگیری بهتر، ابتدا فصل مرتبط را بخوان، پیش‌بینی خودت را بنویس و بعد آزمایش کن.</p>
        <nav class="lab-nav" aria-label="فهرست آزمایشگاه‌ها">{chips}</nav>
      </div>
    </section>
    <div class="container labs-stack">
      {''.join(lab_blocks)}
      <aside class="safety-card reveal" style="margin-top:6px">
        <span class="mini-kicker">SAFE BY DESIGN / امن به‌صورت طراحی</span>
        <h2>شبیه‌سازی آموزشی، بدون هیچ بدافزار واقعی</h2>
        <p>همهٔ بایت‌ها، رویدادها، بخش‌های PE و پاسخ‌های این آزمایشگاه‌ها ساختگی و فقط برای درک مفهوم‌اند. تحلیل بدافزار واقعی همیشه باید در محیط ایزوله و آزمایشگاهی (ماشین مجازی با شبکهٔ جدا، عکس لحظه‌ای پاک و بدون اتصال به شبکهٔ تولید) انجام شود و قوانین و مجوزهای محل کار یا تحصیل رعایت گردد. هرگز نمونهٔ واقعی را روی رایانهٔ شخصی یا شبکهٔ سازمانی اجرا نکن.</p>
      </aside>
    </div>
    """
    desc = ("شش آزمایشگاه تعاملی و آفلاین برای درک مفاهیم تحلیل عملی بدافزار: کاوشگر PE، ماشین گام‌به‌گام x86، "
            "رمزگشایی XOR/ROT/Base64، خط زمانی رفتار، آزمون‌های ضد دیباگ و تحلیلگر شل‌کد.")
    return shell("", "آزمایشگاه‌های تعاملی", desc, body, active="labs", body_class="page-labs")


# --------------------------------------------------------------------------
# Resources page
# --------------------------------------------------------------------------
def render_resources():
    rows = []
    for uid in UNIT_ORDER:
        u = UNIT_BY_U[uid]
        p = PART_BY_N[u["part"]]
        if uid == "front":
            part_txt = "پیش‌درآمد · شروع"
        elif u["kind"] in ("appendix", "index"):
            part_txt = "پیوست‌ها و نمایه"
        elif p["n"] == 0:
            part_txt = "پیش‌درآمد"
        else:
            part_txt = f'بخش {fa(p["n"])} · {e(p["fa"])}'
        if u.get("lab"):
            L = LABS[u["lab"]]
            lab_txt = f'<a class="chip-mini" href="labs.html#{L["lid"]}">{e(L["name"])}</a>'
        else:
            lab_txt = '<span class="muted">—</span>'
        rows.append(
            f'<tr><td><b>{e(unit_no(uid))}</b></td>'
            f'<td><a href="translation/{unit_href(uid)}">{e(u["fa"])}</a>'
            f'<small lang="en" dir="ltr">{e(u["en"])}</small></td>'
            f'<td>{part_txt}</td><td>{lab_txt}</td></tr>'
        )
    gloss = "".join(
        f'<article class="gloss-item" data-term="{e((fa_t + " " + en + " " + desc + " " + key).lower())}">'
        f'<div class="gloss-head"><h3>{e(fa_t)}</h3><code lang="en" dir="ltr">{e(en)}</code></div>'
        f'<p>{e(desc)}</p></article>'
        for key, (fa_t, en, desc) in GLOSSARY.items()
    )
    body = f"""
    <section class="page-hero">
      <div class="container">
        <div class="eyebrow"><span class="pulse"></span> RESOURCES / منابع و واژه‌نامه</div>
        <h1>منابع و <span class="grad">واژه‌نامه</span> کتاب</h1>
        <p class="page-hero-lead">اینجا اطلس ۲۷ واحد کتاب، واژه‌نامهٔ {fa(len(GLOSSARY))} اصطلاح کلیدی، چک‌لیست کوتاه تحلیل بدافزار، جعبه‌ابزار فصل‌ها و یادداشت منبع و ترجمه را یک‌جا داری. این بخش مکمل ترجمه است و به‌صورت مستقل و فارسی نوشته شده است.</p>
        <div class="hero-cta">
          <a class="btn btn-crimson" href="translation/index.html">{icon("book", "ico")} ترجمهٔ کامل کتاب</a>
          <a class="btn btn-ghost" href="#glossary">واژه‌نامه</a>
          <a class="btn btn-ghost" href="#atlas">اطلس ۲۷ واحد</a>
          <a class="btn btn-ghost" href="#toolbox">جعبه‌ابزار</a>
          <a class="btn btn-ghost" href="labs.html">{icon("flask", "ico")} آزمایشگاه‌ها</a>
        </div>
      </div>
    </section>

    <div class="container resources-stack">
      <section id="atlas" aria-labelledby="atlas-title">
        <div class="section-head reveal">
          <div><div class="eyebrow"><span class="pulse"></span> UNIT ATLAS</div><h2 id="atlas-title">اطلس واحدهای کتاب</h2></div>
          <p>فهرست پیش‌گفتار، فصل ۰ تا ۲۱، پیوست‌های A تا C و نمایهٔ موضوعی به ترتیب کتاب، همراه با بخش موضوعی و آزمایشگاه مرتبط.</p>
        </div>
        <div class="table-card reveal"><div class="table-wrap"><table class="atlas-table">
          <thead><tr><th>#</th><th>واحد</th><th>بخش</th><th>آزمایشگاه مرتبط</th></tr></thead><tbody>{''.join(rows)}</tbody>
        </table></div></div>
      </section>

      <section id="glossary" aria-labelledby="gloss-title">
        <div class="section-head reveal">
          <div><div class="eyebrow"><span class="pulse"></span> GLOSSARY / {fa(len(GLOSSARY))} اصطلاح</div><h2 id="gloss-title">واژه‌نامهٔ مفاهیم</h2></div>
          <p>اصطلاح‌های پرتکرار کتاب با معادل انگلیسی و توضیح کوتاه فارسی؛ برای جست‌وجو، فارسی یا انگلیسی تایپ کن. در انتهای هر صفحهٔ مطالعه هم چند اصطلاح مرتبط با همان بخش آمده است.</p>
        </div>
        <label class="search-box glossary-search reveal">{icon("search", "ico")}
          <input type="search" id="glossarySearch" placeholder="جست‌وجو در واژه‌نامه… مثلاً XOR، IAT، PEB" aria-label="جست‌وجو در واژه‌نامه" autocomplete="off">
        </label>
        <p class="search-count" data-glossary-count>{fa(len(GLOSSARY))} اصطلاح</p>
        <div class="gloss-grid" data-glossary>{gloss}</div>
        <p class="empty-search" data-glossary-empty hidden>اصطلاحی با این عبارت پیدا نشد.</p>
      </section>

      <section id="checklist" aria-labelledby="checklist-title">
        <div class="section-head reveal">
          <div><div class="eyebrow"><span class="pulse"></span> QUICK REFERENCE / چک‌لیست تحلیل بدافزار</div><h2 id="checklist-title">چک‌لیست کوتاه کار تحلیلگر</h2></div>
          <p>این چک‌لیست خلاصه‌ای اصیل و آموزشی از مسیر کلی فصل‌های کتاب است؛ نه فهرست جامع و نه جایگزین متن فصل‌ها.</p>
        </div>
        <div class="method-grid">
          <article class="method-card reveal"><span class="method-no">۰۱</span><h3>ایزوله‌سازی اول</h3><p>پیش از هر کاری، ماشین مجازی و شبکهٔ آزمایشگاهی جدا بساز و از وضعیت پاک عکس لحظه‌ای (Snapshot) بگیر. (فصل ۲)</p></article>
          <article class="method-card reveal" style="--d:60ms"><span class="method-no">۰۲</span><h3>شناسایی و ردپای اولیه</h3><p>هش فایل را بگیر، با آنتی‌ویروس و موتورهای چندگانه بررسی کن و رشته‌ها و سرآیند PE را ببین. (فصل ۱)</p></article>
          <article class="method-card reveal" style="--d:120ms"><span class="method-no">۰۳</span><h3>تحلیل پویای کنترل‌شده</h3><p>فایل را در محیط ایزوله اجرا کن و با Process Monitor، Process Explorer، Regshot و Wireshark فایل، رجیستری، فرآیند و شبکه را ثبت کن. (فصل ۳)</p></article>
          <article class="method-card reveal" style="--d:180ms"><span class="method-no">۰۴</span><h3>خواندن اسمبلی و الگوها</h3><p>با IDA Pro دیس‌اسمبل کن، ساختارهای C مثل حلقه و شرط و آرایه را بشناس و APIهای ویندوز را دنبال کن. (فصل‌های ۴ تا ۷)</p></article>
          <article class="method-card reveal"><span class="method-no">۰۵</span><h3>اشکال‌زدایی</h3><p>برای دیدن اجرای واقعی از OllyDbg (سطح کاربر) و WinDbg (هسته و درایورها) استفاده کن؛ نقاط توقف و استثناها را بشناس. (فصل‌های ۸ تا ۱۰)</p></article>
          <article class="method-card reveal" style="--d:60ms"><span class="method-no">۰۶</span><h3>نقشهٔ رفتار</h3><p>ماندگاری، دسترسی از راه دور، تزریق کد، هوک‌کردن API، کدگذاری داده‌ها و ارتباط C2 را در نمونه پیدا کن. (فصل‌های ۱۱ تا ۱۴)</p></article>
          <article class="method-card reveal" style="--d:120ms"><span class="method-no">۰۷</span><h3>شکستن ضد تحلیل‌ها</h3><p>ضد دیس‌اسمبلی، ضد اشکال‌زدایی و ضد ماشین مجازی را شناسایی و خنثی کن و پکر را بسته‌گشایی کن. (فصل‌های ۱۵ تا ۱۸)</p></article>
          <article class="method-card reveal" style="--d:180ms"><span class="method-no">۰۸</span><h3>موضوعات ویژه</h3><p>شل‌کد را دیکود و تحلیل کن، کد C++ را با vtable و RTTI بشناس و تفاوت‌های بدافزار ۶۴ بیتی را در نظر بگیر. (فصل‌های ۱۹ تا ۲۱)</p></article>
          <article class="method-card reveal"><span class="method-no">۰۹</span><h3>امضا و مستندسازی</h3><p>از رفتار و رشته‌ها، امضای میزبان و شبکه بساز؛ یافته‌ها را با شواهد و گام‌های بازتولیدپذیر مستند کن. (فصل‌های ۱۱ و ۱۴)</p></article>
          <article class="method-card reveal" style="--d:60ms"><span class="method-no">۱۰</span><h3>ایمنی و اخلاق</h3><p>هر نمونه فقط در محیط ایزوله و مجاز تحلیل می‌شود؛ یافته‌ها را محرمانه نگه دار و قوانین افشای هماهنگ را رعایت کن.</p></article>
        </div>
      </section>

      <section id="toolbox" aria-labelledby="toolbox-title">
        <div class="section-head reveal">
          <div><div class="eyebrow"><span class="pulse"></span> TOOLBOX / جعبه‌ابزار</div><h2 id="toolbox-title">ابزارهای پرکاربرد فصل‌ها</h2></div>
          <p>چکیده‌ای از ابزارهایی که در متن کتاب و پیوست B معرفی شده‌اند. برای توضیح کامل هر ابزار به <a href="translation/appendix-b.html">پیوست B</a> مراجعه کن.</p>
        </div>
        <div class="resource-grid">
          <article class="resource-card reveal">
            <span class="mini-kicker">BASIC STATIC / ایستای پایه</span>
            <h2>نگاه اول به فایل</h2>
            <ul>
              <li><code>PEview</code> / <code>CFF Explorer</code> — دیدن سرآیند، بخش‌ها و جدول واردات PE</li>
              <li><code>Dependency Walker</code> — فهرست DLLها و توابع واردشده</li>
              <li><code>Strings</code> / <code>BinText</code> — استخراج رشته‌های خوانا</li>
              <li><code>Resource Hacker</code> — بررسی منابع فایل اجرایی</li>
              <li><code>PEiD</code> — تشخیص پکر و امضای ابزارها</li>
              <li><code>MD5deep</code> / <code>HashMyFiles</code> — محاسبهٔ هش فایل</li>
              <li><code>VirusTotal</code> — بررسی چندموتوری آنلاین؛ نمونهٔ محرمانه را آپلود نکن</li>
            </ul>
          </article>
          <article class="resource-card reveal" style="--d:70ms">
            <span class="mini-kicker">ADVANCED STATIC / ایستای پیشرفته</span>
            <h2>دیس‌اسمبلی و مهندسی معکوس</h2>
            <ul>
              <li><code>IDA Pro</code> — دیس‌اسمبلر تعاملی، گراف جریان کنترل و اسکریپت‌نویسی IDC</li>
              <li><code>010 Editor</code> — ویرایشگر هگز و قالب‌های ساختار فایل</li>
              <li><code>UPX</code> — بسته‌بندی و بسته‌گشایی فایل‌های بسته‌بندی‌شده با UPX</li>
              <li><code>Resource Hacker</code> — استخراج و بررسی منابع</li>
              <li><code>Dependency Walker</code> — تحلیل واردات و صادرات</li>
            </ul>
          </article>
          <article class="resource-card reveal" style="--d:140ms">
            <span class="mini-kicker">DYNAMIC / پویا و دیباگ</span>
            <h2>پایش و اشکال‌زدایی</h2>
            <ul>
              <li><code>VMware</code> / <code>VirtualBox</code> — ماشین مجازی ایزوله با عکس لحظه‌ای</li>
              <li><code>Process Monitor</code> — ثبت فایل، رجیستری، فرآیند و شبکه</li>
              <li><code>Process Explorer</code> — درخت فرآیند، DLLها، دسته‌ها و رشته‌ها</li>
              <li><code>Regshot</code> — مقایسهٔ عکس رجیستری و فایل‌سیستم</li>
              <li><code>OllyDbg</code> — دیباگر ۳۲ بیتی سطح کاربر</li>
              <li><code>WinDbg</code> — دیباگر هسته و سطح کاربر ویندوز</li>
            </ul>
          </article>
          <article class="resource-card reveal" style="--d:210ms">
            <span class="mini-kicker">NETWORK / شبکه و امضا</span>
            <h2>ترافیک و پاسخ ساختگی</h2>
            <ul>
              <li><code>Wireshark</code> — تحلیل بسته‌های شبکه و پرونده‌های PCAP</li>
              <li><code>INetSim</code> — شبیه‌ساز سرویس‌های اینترنتی در لینوکس</li>
              <li><code>ApateDNS</code> — سرور DNS ساختگی و ثبت دامنه‌های درخواستی</li>
              <li><code>Snort</code> — سیستم تشخیص نفوذ مبتنی بر امضا</li>
              <li><code>NetCat</code> — ارسال و دریافت دستی داده روی شبکه</li>
            </ul>
          </article>
        </div>
      </section>

      <section class="copyright-card reveal" aria-labelledby="copy-title">
        <div class="mini-kicker">SOURCE &amp; TRANSLATION NOTE / یادداشت منبع و ترجمه</div>
        <h2 id="copy-title">یادداشت منبع، حق نشر و روش ساخت</h2>
        <p><b>کتاب منبع:</b> <span lang="en" dir="ltr">Practical Malware Analysis: The Hands-On Guide to Dissecting Malicious Software</span> نوشتهٔ <span lang="en" dir="ltr">Michael Sikorski</span> و <span lang="en" dir="ltr">Andrew Honig</span>، انتشارات <span lang="en" dir="ltr">No Starch Press</span> (۲۰۱۲). صفحهٔ ۵ فایل PDF منبع (یادداشت روی جلد) می‌گوید: «This book has been published for public use, completely free of charge. Copying, translating, and using this content on any website or platform is permitted, provided that the author's name is credited. You are free to copy or translate it anywhere as long as you include the author's name. This is a gift for all cybersecurity enthusiasts.» («این کتاب برای استفادهٔ عمومی و کاملاً رایگان منتشر شده است. کپی، ترجمه و استفاده از این محتوا در هر وب‌سایت یا بستر دیگری مجاز است، به شرط آنکه نام نویسنده ذکر شود...»).</p>
        <p><b>وضعیت ترجمه:</b> این ترجمهٔ فارسی غیررسمی است، با کمک ابزارهای ترجمهٔ ماشینی و ویرایش ساختاری تهیه شده و ویرایش کامل انسانی نشده است؛ ادعای رسمی‌بودن یا اجازهٔ صریح ترجمه از نویسندگان یا ناشر را ندارد. حق نشر اثر اصلی، جلد و مطالب آن از آنِ نویسندگان و ناشر است. پوشش ترجمه شامل پیش‌گفتار و مقدمه، فصل ۰ تا ۲۱، پیوست‌های A تا C (از جمله پاسخ آزمایشگاه‌ها) و نمایهٔ موضوعی است.</p>
        <p><b>ساختار سایت:</b> صفحهٔ خانه، فهرست ترجمه، ۲۷ صفحهٔ مطالعه (پیش‌گفتار، فصل ۰ تا ۲۱، سه پیوست و نمایهٔ موضوعی)، شش آزمایشگاه تعاملی آفلاین، واژه‌نامهٔ {fa(len(GLOSSARY))} اصطلاحی و همین صفحهٔ منابع، همگی با HTML، CSS و جاوااسکریپت خالص و بدون هیچ CDN یا درخواست شبکه‌ای ساخته شده‌اند. جلد کتاب از فایل تصویری ارائه‌شده توسط کاربر نمایش داده می‌شود و صرفاً برای شناسایی کتاب در کتابخانه است. ۱۴۶ شکل از PDF منبع استخراج و در جای خود قرار داده شده‌اند. قلم‌ها (Oswald، Libre Baskerville، JetBrains Mono و Vazirmatn) به‌صورت محلی در سایت ذخیره شده‌اند.</p>
        <p>آزمایشگاه‌ها شبیه‌سازی آفلاین و ساختگی‌اند؛ هیچ کد یا بدافزار واقعی در آن‌ها اجرا نمی‌شود و هیچ درخواست شبکه‌ای وجود ندارد. پیشرفت مطالعه در حافظهٔ محلی مرورگر خودت ذخیره می‌شود و هیچ داده‌ای جایی ارسال نمی‌شود.</p>
        <p class="copyright-note">یادآوری اخلاقی: دانش این کتاب فقط برای تحلیل دفاعی، پاسخ به حادثه، پژوهش و یادگیری در محیط‌های ایزوله و مجاز است. اجرا یا تکثیر بدافزار واقعی بیرون از آزمایشگاه مجاز می‌تواند غیرقانونی و خطرناک باشد؛ هرگونه استفادهٔ غیرمجاز علیه سامانه‌هایی که مالک آن‌ها نیستی یا مجوز کتبی نداری، غیرقانونی و غیراخلاقی است.</p>
      </section>
    </div>
    """
    desc = ("منابع، اطلس ۲۷ واحد، واژه‌نامهٔ فارسی، چک‌لیست تحلیل بدافزار، جعبه‌ابزار و یادداشت منبع و ترجمهٔ کتاب "
            "Practical Malware Analysis نوشتهٔ Michael Sikorski و Andrew Honig.")
    return shell("", "منابع و واژه‌نامه", desc, body, active="resources", body_class="page-resources")


# --------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------
def copy_assets():
    (OUT / "assets" / "css").mkdir(parents=True, exist_ok=True)
    (OUT / "assets" / "js").mkdir(parents=True, exist_ok=True)
    (OUT / "assets" / "fonts").mkdir(parents=True, exist_ok=True)
    (OUT / "assets" / "img" / "figures").mkdir(parents=True, exist_ok=True)
    (OUT / "assets" / "img").mkdir(parents=True, exist_ok=True)
    TRANS_OUT.mkdir(parents=True, exist_ok=True)
    css = ((SRC / "css" / "base.css").read_text(encoding="utf-8") + "\n\n"
           + (SRC / "css" / "extra.css").read_text(encoding="utf-8"))
    (OUT / "assets" / "css" / "style.css").write_text(css, encoding="utf-8")
    shutil.copy2(SRC / "js" / "app.js", OUT / "assets" / "js" / "app.js")
    for f in (SRC / "assets" / "fonts").glob("*.woff2"):
        shutil.copy2(f, OUT / "assets" / "fonts" / f.name)
    shutil.copy2(SRC / "assets" / "img" / "favicon.svg", OUT / "assets" / "img" / "favicon.svg")
    shutil.copy2(SRC / "assets" / "img" / "cover.jpg", OUT / "assets" / "img" / "cover.jpg")
    for ext in ("*.png", "*.jpg", "*.jpeg", "*.gif", "*.webp", "*.svg"):
        for f in (SRC / "assets" / "img" / "figures").glob(ext):
            shutil.copy2(f, OUT / "assets" / "img" / "figures" / f.name)


def build():
    avail = available_units()
    copy_assets()
    for old in TRANS_OUT.glob("*.html"):
        old.unlink()

    pages = []
    pages.append((OUT / "index.html", render_home()))
    pages.append((TRANS_OUT / "index.html", render_translation_index()))
    for uid in avail:
        pages.append((TRANS_OUT / f"{'subject-index' if uid == 'index' else uid}.html", render_unit(uid)))
    pages.append((OUT / "labs.html", render_labs()))
    pages.append((OUT / "resources.html", render_resources()))
    for path, content in pages:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    missing = [u for u in UNIT_ORDER if u not in avail]
    print(f"Built {len(pages)} pages in {OUT.relative_to(ROOT)}.")
    print(f"Translated units: {len(avail)}/{len(UNIT_ORDER)}; missing: {', '.join(missing) if missing else '—'}")


if __name__ == "__main__":
    build()
