#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Builder for the full Persian translation section of
'The Art of Exploit Development, 2nd Edition'.

Reads Markdown translations from _src_dev/translation/*.md and writes static
RTL pages under books/art-of-exploit-dev/translation/:

    index.html                 front matter, permission notice, full TOC
    01.html … 34.html          chapters (when the translation is complete)
    appendix-a.html … e.html   appendices (when complete)

The author, Ayukotsu Tenryoku Kazama, explicitly permits copying and
translating the book with attribution (page 2 of the PDF), which is why the
translation is published with his name credited on every page.
"""
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import build_dev as B  # noqa: E402
import md2html  # noqa: E402
import translation_meta as M  # noqa: E402

CHAPTERS = B.CHAPTERS
APPENDICES = B.APPENDICES
PARTS = B.PARTS
CH_BY_N = B.CH_BY_N
PART_BY_N = B.PART_BY_N
LABS = B.LABS
OUT = B.OUT / "translation"

# Ordered list of all translation units after the front matter.
UNIT_ORDER = [f"{n:02d}" for n in range(1, 35)] + [f"appendix-{a['letter'].lower()}" for a in APPENDICES]
APP_BY_LETTER = {a["letter"]: a for a in APPENDICES}


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def read_md(unit):
    return M.unit_path(unit).read_text(encoding="utf-8")


def reading_minutes(text):
    words = len(text.split())
    return max(1, round(words / 170))


def unit_label(unit):
    if unit.startswith("appendix-"):
        a = APP_BY_LETTER[unit.split("-")[1].upper()]
        return f"پیوست {a['letter']} · {a['fa']}", f"Appendix {a['letter']} · {a['en']}"
    c = CH_BY_N[int(unit)]
    return f"فصل {B.fa2(c['n'])} · {c['fa']}", f"Chapter {c['n']} · {c['en']}"


def toc_list(heads):
    """Build nested TOC markup from md2html headings [(level, id, text)]."""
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
            parts.append(f'<li><a href="#{hid}">{B.e(text)}</a>')
            in_h2 = True
        elif level == 3:
            if not in_h2:
                continue
            if not sub_open:
                parts.append('<ul class="toc-sub">')
                sub_open = True
            parts.append(f'<li><a href="#{hid}">{B.e(text)}</a></li>')
    if sub_open:
        parts.append("</ul></li>")
    elif in_h2:
        parts.append("</li>")
    return '<ol class="toc-box-list">' + "".join(parts) + "</ol>"


def sidebar_index(root, current=None):
    """Sidebar for translation pages: all parts + appendices with status."""
    avail = M.available()
    blocks = []
    for p in PARTS:
        links = []
        for c in CHAPTERS:
            if c["part"] != p["n"]:
                continue
            n = c["n"]
            unit = f"{n:02d}"
            if unit in avail:
                href = f"{root}{unit}.html"
                cls = ' class="current" aria-current="page"' if unit == current else ""
                tail = ""
            else:
                href = f"{root}../chapters/{unit}.html"
                cls = ' class="soon-link"'
                tail = '<span class="side-soon">راهنما</span>'
            links.append(f'<a href="{href}"{cls}><span class="side-no">{B.fa2(n)}</span><span>{B.e(c["fa"])}</span>{tail}</a>')
        blocks.append(f'<p class="side-label">بخش {B.fa2(p["n"])} · {B.e(p["fa"])}</p><nav class="side-nav">{"".join(links)}</nav>')
    app_links = []
    for a in APPENDICES:
        unit = f"appendix-{a['letter'].lower()}"
        if unit in avail:
            href = f"{root}{unit}.html"
            cls = ' class="current" aria-current="page"' if unit == current else ""
            tail = ""
        else:
            href = f"{root}../appendix-{a['letter'].lower()}.html"
            cls = ' class="soon-link"'
            tail = '<span class="side-soon">راهنما</span>'
        app_links.append(f'<a href="{href}"{cls}><span class="side-no">{a["letter"]}</span><span>{B.e(a["fa"])}</span>{tail}</a>')
    return (f'<aside class="chapter-side translation-side"><details class="side-details" open>'
            f'<summary><span>فهرست ترجمهٔ کامل</span><span class="side-count">۳۴ فصل · ۵ پیوست</span></summary>'
            f'<p class="side-label">پیشگفتار و فهرست</p><nav class="side-nav">'
            f'<a href="{root}index.html"{" class=\"current\" aria-current=\"page\"" if current == "index" else ""}><span class="side-no">§</span><span>مقدمه و مجوز ترجمه</span></a>'
            f'<a href="{root}index.html#toc"><span class="side-no">☰</span><span>فهرست مطالب کتاب</span></a></nav>'
            f'{"".join(blocks)}'
            f'<p class="side-label">ضمائم</p><nav class="side-nav">{"".join(app_links)}</nav>'
            f'<p class="side-label">مسیرهای دیگر</p><nav class="side-nav">'
            f'<a href="{root}../index.html"><span class="side-no">⌂</span><span>خانهٔ کتاب و راهنمای مطالعه</span></a>'
            f'<a href="{root}../labs.html"><span class="side-no">⚗</span><span>۷ آزمایشگاه تعاملی</span></a>'
            f'</nav></details></aside>')


def part_banner(p):
    return f"""
    <section class="part-banner reveal" aria-label="آغاز بخش {B.fa2(p['n'])}">
      <div class="part-banner-no"><span>PART</span><b>{B.fa2(p['n'])}</b></div>
      <div class="part-banner-body">
        <p class="part-banner-en" lang="en" dir="ltr">Part {p['n']} · {B.e(p['en'])}</p>
        <h2>بخش {B.fa2(p['n'])} · {B.e(p['fa'])}</h2>
        <p class="part-banner-desc">{B.e(M.DIVIDER_FA[p['n']])}</p>
      </div>
    </section>"""


def credit_box():
    return f"""
    <aside class="credit-box reveal" aria-label="اعتبار و مجوز ترجمه">
      <div class="credit-mark">{B.dna_svg("dna-mark")}</div>
      <div>
        <span class="mini-kicker">CREDIT &amp; PERMISSION / اعتبار و مجوز</span>
        <h2>ترجمهٔ فارسی با ذکر نام نویسنده</h2>
        <p>نویسندهٔ کتاب، <b lang="en" dir="ltr">{M.AUTHOR}</b>، در صفحهٔ دوم کتاب به‌صراحت کپی، ترجمه و استفاده از محتوا در هر وب‌سایت را «به شرط ذکر نام نویسنده» مجاز اعلام کرده و آن را «هدیه‌ای برای همهٔ علاقه‌مندان امنیت سایبری» خوانده است. این ترجمه بر پایهٔ همان اجازه منتشر می‌شود و حق نشر اثر اصلی از آنِ نویسنده است.</p>
        <p class="credit-en" lang="en" dir="ltr">“{B.e(M.PERMISSION_EN)}”</p>
      </div>
    </aside>"""


def source_note(unit):
    note = M.SOURCE_NOTES.get(unit)
    if not note:
        return ""
    return (f'<aside class="source-note reveal" role="note"><span class="source-note-tag">یادداشت منبع</span>'
            f'<p>{B.e(note)}</p></aside>')


def pager_html(root, unit, avail):
    idx = UNIT_ORDER.index(unit)
    # previous / next among available translation units (linear translated path)
    prevs = [u for u in UNIT_ORDER[:idx] if u in avail]
    nexts = [u for u in UNIT_ORDER[idx + 1:] if u in avail]
    if prevs:
        pu = prevs[-1]
        pl, pe = unit_label(pu)
        prev = (f"{root}{pu}.html", pl, pe)
    else:
        prev = (f"{root}index.html", "پیشگفتار، مجوز و فهرست", "Front matter & contents")
    if nexts:
        nu = nexts[0]
        nl, ne = unit_label(nu)
        nxt = (f"{root}{nu}.html", nl, ne)
    else:
        nxt = (f"{root}../index.html", "خانهٔ کتاب", "Book home")
    return (f'<nav class="pager reveal" aria-label="بخش قبلی و بعدی ترجمه">'
            f'<a class="pager-link pager-prev" href="{prev[0]}"><span class="pager-dir">{B.icon("back", "ico")} قبلی</span><b>{B.e(prev[1])}</b><small lang="en" dir="ltr">{B.e(prev[2])}</small></a>'
            f'<a class="pager-link pager-next" href="{nxt[0]}"><span class="pager-dir">بعدی {B.icon("arrow", "ico")}</span><b>{B.e(nxt[1])}</b><small lang="en" dir="ltr">{B.e(nxt[2])}</small></a>'
            f'</nav>')


# --------------------------------------------------------------------------
# Chapter / appendix translation pages
# --------------------------------------------------------------------------
def render_unit(unit, avail):
    raw = read_md(unit)
    body_html, heads, _title = md2html.md_to_html(raw)
    mins = reading_minutes(raw)
    words = len(raw.split())
    toc = toc_list([h for h in heads if h[0] in (2, 3)])
    is_app = unit.startswith("appendix-")

    if is_app:
        a = APP_BY_LETTER[unit.split("-")[1].upper()]
        label, label_en = unit_label(unit)
        crumbs = (f'<nav class="crumbs" aria-label="مسیر صفحه">'
                  f'<a href="../index.html">خانهٔ کتاب</a><span>/</span>'
                  f'<a href="index.html">ترجمهٔ کامل</a><span>/</span>'
                  f'<a href="index.html#appendices">ضمائم</a><span>/</span><span>پیوست {a["letter"]}</span></nav>')
        kicker = f'<span class="pill pill-crimson">ترجمهٔ کامل · پیوست {a["letter"]} از E</span><span class="pill">ضمائم کتاب</span>'
        en = f'Appendix {a["letter"]} · {a["en"]}'
        h1 = a["fa"]
        tagline = a.get("lead", "")
        actions = (f'<button type="button" class="btn btn-ink js-complete" data-complete="app-{a["letter"]}">{B.icon("check", "ico")} علامت‌گذاری به‌عنوان خوانده‌شده</button>'
                   f'<a class="btn btn-ghost" href="../appendix-{a["letter"].lower()}.html">{B.icon("book", "ico")} راهنمای مطالعهٔ پیوست</a>')
        article_attrs = f'class="chapter translation-page" data-appendix="{a["letter"]}" data-chapter-title="{B.e(a["fa"])}"'
        lab_html = ""
        banner = ""
        title_tag = f"ترجمهٔ پیوست {a['letter']} · {a['fa']}"
        desc = f"ترجمهٔ کامل فارسی پیوست {a['letter']} کتاب The Art of Exploit Development, 2nd Edition نوشتهٔ {M.AUTHOR}: {a['fa']}."
    else:
        c = CH_BY_N[int(unit)]
        p = PART_BY_N[c["part"]]
        label, label_en = unit_label(unit)
        crumbs = (f'<nav class="crumbs" aria-label="مسیر صفحه">'
                  f'<a href="../index.html">خانهٔ کتاب</a><span>/</span>'
                  f'<a href="index.html">ترجمهٔ کامل</a><span>/</span>'
                  f'<a href="index.html#part-{p["n"]}">بخش {B.fa(p["n"])} · {B.e(p["fa"])}</a><span>/</span>'
                  f'<span>فصل {B.fa2(c["n"])}</span></nav>')
        kicker = (f'<span class="pill pill-crimson">ترجمهٔ کامل · فصل {B.fa2(c["n"])} از ۳۴</span>'
                  f'<span class="pill">بخش {B.fa(p["n"])} · {B.e(p["fa"])}</span>')
        en = f'Chapter {c["n"]} · {c["en"]}'
        h1 = c["fa"]
        tagline = c["tagline"]
        lab = LABS.get(c["lab"])
        actions = (f'<button type="button" class="btn btn-ink js-complete" data-complete="{c["n"]}">{B.icon("check", "ico")} علامت‌گذاری به‌عنوان خوانده‌شده</button>'
                   f'<a class="btn btn-ghost" href="../chapters/{c["n"]:02d}.html">{B.icon("book", "ico")} راهنمای مطالعهٔ فصل</a>')
        if lab:
            actions += f'<a class="btn btn-ghost" href="../labs.html#lab-{c["lab"]}">{B.icon("flask", "ico")} آزمایشگاه مرتبط</a>'
        article_attrs = f'class="chapter translation-page" data-chapter="{c["n"]}" data-chapter-title="{B.e(c["fa"])}"'
        banner = part_banner(p) if M.PART_CHAPTERS[p["n"]][0] == c["n"] else ""
        lab_html = ""
        if lab:
            lab_html = (f'<aside class="lab-callout reveal"><div class="lab-callout-icon">{B.icon("flask", "ico")}</div>'
                        f'<div><span class="mini-kicker">LAB / آزمایشگاه تعاملی</span><h2>{B.e(lab["name"])}</h2>'
                        f'<p>{B.e(lab["desc"])}</p>'
                        f'<a class="btn btn-crimson btn-sm" href="../labs.html#lab-{c["lab"]}">رفتن به آزمایشگاه {B.icon("arrow", "ico")}</a></div></aside>')
        title_tag = f"ترجمهٔ فصل {B.fa2(c['n'])} · {c['fa']}"
        desc = f"ترجمهٔ کامل فارسی فصل {B.fa2(c['n'])} کتاب The Art of Exploit Development, 2nd Edition نوشتهٔ {M.AUTHOR}: {c['fa']} ({c['en']})."

    body = f"""
    <div class="container chapter-layout">
      {sidebar_index("", current=unit)}
      <article {article_attrs}>
        {crumbs}

        <header class="chapter-head">
          <div class="chapter-kicker">{kicker}</div>
          <p class="chapter-en" lang="en" dir="ltr">{B.e(en)}</p>
          <h1>{B.e(h1)}</h1>
          <p class="chapter-tagline">{B.e(tagline)}</p>
          <div class="chapter-actions">{actions}
            <span class="read-time">{B.icon("clock", "ico")} حدود {B.fa(mins)} دقیقه · {B.fa(f'{words:,}'.replace(',', '٬'))} کلمه</span>
          </div>
          <p class="translation-credit-line">{B.icon("book", "ico")} ترجمهٔ فارسی با اجازهٔ صریح نویسنده · نویسندهٔ کتاب: <b lang="en" dir="ltr">{M.AUTHOR}</b> · <a href="index.html#permission">مجوز ترجمه</a></p>
        </header>

        {banner}
        {source_note(unit)}

        <details class="toc-box reveal translation-toc-box"{' open' if len(heads) <= 8 else ''}>
          <summary>{B.icon("book", "ico")} در این {'پیوست' if is_app else 'فصل'} می‌خوانید</summary>
          {toc}
        </details>

        <div class="translation-body">
          {body_html}
        </div>

        {lab_html}
        {credit_box()}
        {pager_html("", unit, avail)}
      </article>
    </div>
    """
    return B.shell("../", title_tag, desc, body, active="translation", body_class="page-translation")


# --------------------------------------------------------------------------
# Front matter / translation index
# --------------------------------------------------------------------------
def toc_section(avail):
    parts_html = []
    for p in PARTS:
        items = []
        for n in M.PART_CHAPTERS[p["n"]]:
            c = CH_BY_N[n]
            unit = f"{n:02d}"
            if unit in avail:
                href = f"{unit}.html"
                status = '<span class="toc-status toc-done">مطالعهٔ ترجمه</span>'
                cls = "toc-item"
                extra = ""
            else:
                href = f"../chapters/{unit}.html"
                status = '<span class="toc-status toc-soon">راهنمای مطالعه · ترجمه به‌زودی</span>'
                cls = "toc-item toc-pending"
                extra = " (راهنما)"
            items.append(
                f'<li class="{cls}"><a href="{href}" aria-label="فصل {B.fa2(n)}: {B.e(c["fa"])}{extra}">'
                f'<span class="toc-no">{B.fa2(n)}</span>'
                f'<span class="toc-body"><span class="toc-title">{B.e(c["fa"])}</span>'
                f'<span class="toc-en" lang="en" dir="ltr">{B.e(c["en"])}</span>'
                f'<span class="toc-tag">{B.e(c["tagline"])}</span></span>{status}</a></li>')
        parts_html.append(
            f'<section class="toc-part reveal" id="part-{p["n"]}" aria-labelledby="toc-part-{p["n"]}">'
            f'<header class="toc-part-head">'
            f'<span class="toc-part-no">بخش {B.fa2(p["n"])}</span>'
            f'<div><p class="toc-part-en" lang="en" dir="ltr">Part {p["n"]} · {B.e(p["en"])}</p>'
            f'<h3 id="toc-part-{p["n"]}">{B.e(p["fa"])}</h3>'
            f'<p class="toc-part-desc">{B.e(M.DIVIDER_FA[p["n"]])}</p></div>'
            f'</header><ol class="toc-list">{"".join(items)}</ol></section>')
    apps = []
    for a in APPENDICES:
        unit = f"appendix-{a['letter'].lower()}"
        if unit in avail:
            href = f"{unit}.html"
            status = '<span class="toc-status toc-done">مطالعهٔ ترجمه</span>'
            cls = "app-card"
        else:
            href = f"../appendix-{a['letter'].lower()}.html"
            status = '<span class="toc-status toc-soon">راهنمای مطالعه · ترجمه به‌زودی</span>'
            cls = "app-card toc-pending"
        apps.append(
            f'<a class="{cls}" href="{href}"><span class="app-letter">{a["letter"]}</span>'
            f'<span class="app-body"><span class="app-title">{B.e(a["fa"])}</span>'
            f'<span class="app-en" lang="en" dir="ltr">Appendix {a["letter"]} · {B.e(a["en"])}</span>'
            f'<span class="app-desc">{B.e(a["lead"])}</span></span>{status}</a>')
    return f"""
    <section class="translation-toc" id="toc" aria-labelledby="toc-title">
      <div class="section-head reveal">
        <div>
          <div class="eyebrow"><span class="pulse"></span> CONTENTS / فهرست مطالب</div>
          <h2 id="toc-title">۷ بخش، ۳۴ فصل، ۵ پیوست</h2>
        </div>
        <p>فهرست کامل کتاب به ترتیب متن اصلی. فصل‌هایی که ترجمهٔ آن‌ها آماده است با نشان «مطالعهٔ ترجمه» مستقیم به متن فارسی باز می‌شوند؛ برای فصل‌های در حال ترجمه، فعلاً راهنمای مطالعهٔ فارسی در دسترس است.</p>
      </div>
      <div class="toc-parts">{"".join(parts_html)}</div>
      <section class="toc-apps" id="appendices" aria-labelledby="toc-apps-title">
        <header class="section-head reveal">
          <div>
            <div class="eyebrow"><span class="pulse"></span> APPENDICES A–E / ضمائم</div>
            <h2 id="toc-apps-title">پنج پیوست کتاب</h2>
          </div>
          <p>آزمایشگاه همراه، مرجع ابزارها، مرجع سریع x86-64 و AArch64، اخلاق و افشای مسئولانه، و منابع مطالعهٔ بیشتر.</p>
        </header>
        <div class="toc-app-grid">{''.join(apps)}</div>
      </section>
    </section>"""


def render_front(avail):
    raw = read_md("front")
    body_html, heads, _title = md2html.md_to_html(raw)
    # remove the first H2 pair (permission text repeated from the hero card)
    meta_html = "".join(
        f'<p class="trans-meta-item"><span class="mini-kicker">{B.e(k)}</span><b>{B.e(v)}</b></p>'
        for k, v in [("AUTHOR / نویسنده", M.AUTHOR),
                     ("EDITION / ویرایش", "ویرایش دوم · ۲۰۲۶"),
                     ("PAGES / حجم", "۷۰۵ صفحه در PDF اصلی"),
                     ("PARTS / ساختار", "۷ بخش · ۳۴ فصل · ۵ پیوست")])
    body = f"""
    <section class="page-hero translation-hero">
      <div class="container trans-hero-grid">
        <div class="trans-hero-copy">
          <div class="eyebrow"><span class="pulse"></span> PERSIAN TRANSLATION · 2ND EDITION<span class="eyebrow-more"> · 7 PARTS / 34 CHAPTERS</span></div>
          <h1>هنر توسعهٔ <span class="grad">اکسپلویت</span></h1>
          <p class="hero-en" lang="en" dir="ltr">{B.e(M.BOOK_EN)} — {B.e(M.EDITION_EN)}</p>
          <p class="hero-sub-en" lang="en" dir="ltr">{B.e(M.SUBTITLE_EN)}</p>
          <p class="page-hero-lead">ترجمهٔ کامل فارسی کتاب <b>هنر توسعهٔ اکسپلویت</b>، از خرابی حافظه تا فرار از جعبهٔ شنی، مرورگر و هسته. این ترجمه به پاس اجازهٔ صریح نویسنده برای کپی و ترجمه با ذکر نام او منتشر می‌شود؛ در کنار آن، راهنمای مطالعهٔ اصیل، هفت آزمایشگاه تعاملی و منابع فارسی نیز در دسترس است.</p>
          <p class="hero-author">نویسندهٔ کتاب: <b lang="en" dir="ltr">{B.e(M.AUTHOR)}</b> <span>·</span> <span>ترجمهٔ فارسی با ذکر نام نویسنده</span></p>
          <div class="hero-cta">
            <a class="btn btn-crimson" href="01.html">شروع ترجمه از فصل ۰۱ {B.icon("arrow", "ico")}</a>
            <a class="btn btn-ghost" href="#toc">{B.icon("book", "ico")} فهرست کامل مطالب</a>
            <a class="btn btn-ghost" href="../chapters/01.html">راهنمای مطالعه</a>
          </div>
        </div>
        <div class="trans-hero-art" aria-label="جلد کتاب">
          <div class="art-orbit orbit-a" aria-hidden="true"></div>
          <div class="art-orbit orbit-b" aria-hidden="true"></div>
          <div class="cover3d" data-tilt>
            <div class="cover3d-inner">
              <img src="../assets/img/book-cover.jpg" alt="جلد کتاب The Art of Exploit Development, 2nd Edition نوشتهٔ Ayukotsu Tenryoku Kazama" width="749" height="1123">
              <span class="cover-edge" aria-hidden="true"></span>
            </div>
            <span class="float-tag tag-1">ترجمهٔ کامل فارسی</span>
            <span class="float-tag tag-2">با اجازهٔ نویسنده</span>
          </div>
        </div>
      </div>
    </section>

    <div class="container translation-index-layout">
      {sidebar_index("", current="index")}
      <div class="translation-index-main">
        <section class="permission-card reveal" id="permission" aria-labelledby="permission-title">
          <div class="permission-head">
            <span class="permission-seal">{B.icon("check", "ico")}</span>
            <div>
              <span class="mini-kicker">AUTHOR'S PERMISSION / اجازهٔ صریح نویسنده</span>
              <h2 id="permission-title">این ترجمه با اجازهٔ خودِ نویسنده منتشر می‌شود</h2>
            </div>
          </div>
          <blockquote lang="en" dir="ltr">“{B.e(M.PERMISSION_EN)}”<cite>— {M.AUTHOR}, page 2 of the book</cite></blockquote>
          <p class="permission-fa"><b>ترجمه:</b> {B.e(M.PERMISSION_FA)}</p>
          <p class="permission-note">صفحهٔ دوم کتاب به‌روشنی کپی، ترجمه و استفاده در هر وب‌سایت یا بستر دیگر را «به شرط ذکر نام نویسنده» مجاز می‌داند. بر همین پایه، متن کامل کتاب با ذکر نام <b lang="en" dir="ltr">{M.AUTHOR}</b> به فارسی برگردانده شده و در این بخش از کتابخانه منتشر می‌شود. حق نشر اثر اصلی همچنان از آنِ نویسنده است.</p>
        </section>

        <article class="chapter translation-front translation-body" aria-label="پیشگفتار، حق نشر و مقدمهٔ کتاب">
          {body_html}
          <aside class="credit-box reveal" aria-label="اعتبار و مجوز ترجمه">
            <div class="credit-mark">{B.dna_svg("dna-mark")}</div>
            <div>
              <span class="mini-kicker">CREDIT &amp; PERMISSION / اعتبار و مجوز</span>
              <h2>ترجمهٔ فارسی با ذکر نام نویسنده</h2>
              <p>نویسندهٔ کتاب، <b lang="en" dir="ltr">{M.AUTHOR}</b>، کپی، ترجمه و استفاده از این محتوا در هر وب‌سایت یا بستر دیگر را به شرط ذکر نام نویسنده مجاز اعلام کرده است. این ترجمه و وب‌سایت بر پایهٔ همان اجازه منتشر می‌شوند. حق نشر کتاب اصلی، جلد و مطالب آن متعلق به نویسنده است.</p>
              <p class="credit-en" lang="en" dir="ltr">“{B.e(M.PERMISSION_EN)}”</p>
            </div>
          </aside>
        </article>
      </div>
    </div>

    <div class="container">{toc_section(avail)}</div>
    """
    return B.shell("../", "ترجمهٔ کامل کتاب", "ترجمهٔ کامل فارسی کتاب The Art of Exploit Development, 2nd Edition نوشتهٔ Ayukotsu Tenryoku Kazama، با اجازهٔ صریح نویسنده و ذکر نام او: پیشگفتار، حق نشر، مقدمه و فهرست کامل ۷ بخش، ۳۴ فصل و ۵ پیوست.", body, active="translation", body_class="page-translation page-translation-index")


# --------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------
def build():
    avail = M.available()
    OUT.mkdir(parents=True, exist_ok=True)
    # clean stale generated translation pages
    for old in OUT.glob("*.html"):
        old.unlink()

    pages = []
    pages.append((OUT / "index.html", render_front(avail)))
    for unit in UNIT_ORDER:
        if unit in avail:
            pages.append((OUT / f"{unit}.html", render_unit(unit, avail)))
    for path, content in pages:
        path.write_text(content, encoding="utf-8")
    missing = [u for u in UNIT_ORDER if u not in avail]
    print(f"Built {len(pages)} translation pages in {OUT.relative_to(B.ROOT)}.")
    print(f"Translated units: {len(avail)}/{len(UNIT_ORDER) + 1} (incl. front matter). Pending: {', '.join(missing)}")


if __name__ == "__main__":
    build()
