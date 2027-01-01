#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static site builder for the Persian companion to
'Red Team Engineering: The Art of Building Offensive Tools and Infrastructure'
by Casey Erdmann.

Reads the Persian Markdown translation units from _src_rte/translation/*.md
and writes a fully offline, RTL book site under
books/red-team-engineering/.
"""
import html
import json
import random
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import md2html  # noqa: E402
from rte_meta import (  # noqa: E402
    BOOK, PARTS, UNITS, UNIT_BY_U, PART_BY_N, UNIT_ORDER, LABS, LAB_ORDER,
    GLOSSARY, UNIT_TERMS, EXAMPLES,
)

ROOT = HERE.parent
SRC = ROOT / "_src_rte"
OUT = ROOT / "books" / BOOK["slug"]
TRANS_SRC = SRC / "translation"
TRANS_OUT = OUT / "translation"
TOTAL_UNITS = len(UNIT_ORDER)
TOTAL_CHAPTERS = 12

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


def rte_mark(cls="rte-mark"):
    return (f'<svg class="{cls}" viewBox="0 0 32 32" fill="none" aria-hidden="true">'
            '<path d="M16 3.5 5.8 7.6v6.9c0 6 4.6 10.6 10.2 12.8 5.6-2.2 10.2-6.8 10.2-12.8V7.6z" '
            'stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>'
            '<path d="m12 11.5 4.5 4.5-4.5 4.5M17 20.5h3.5" stroke="currentColor" '
            'stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>'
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
    u = UNIT_BY_U[uid]
    if uid == "front":
        return "§"
    if uid == "index":
        return "ن"
    if uid == "resources":
        return "م"
    return fa2(u["n"])


def unit_href(uid, root=""):
    name = "subject-index.html" if uid == "index" else f"{uid}.html"
    return root + name


def unit_label(uid):
    u = UNIT_BY_U[uid]
    if uid == "front":
        return "پیشگفتار و مقدمه", "Front matter & introduction"
    if uid == "index":
        return "نمایهٔ موضوعی", "Subject index"
    if uid == "resources":
        return "منابع", "Resources"
    return f"فصل {fa(u['n'])} · {u['fa']}", f"Chapter {u['n']} · {u['en']}"


def part_no_label(p):
    if p["n"] == 0:
        return "پیش‌درآمد"
    if p["n"] == 4:
        return "منابع"
    return f"بخش {fa2(p['n'])}"


def toc_list(heads):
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
  <meta name="theme-color" content="#6b201b">
  <meta property="og:title" content="{e(full_title)}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:type" content="website">
  <link rel="icon" href="{root}assets/img/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{root}assets/css/style.css">
  <script>document.documentElement.classList.add("js");try{{var t=localStorage.getItem("rte-theme");if(t==="dark"||t==="light")document.documentElement.dataset.theme=t;}}catch(err){{}}</script>
</head>
<body class="{body_class}">
  <a class="skip-link" href="#main">پرش به محتوای اصلی</a>
  <div class="paper-bg" aria-hidden="true"></div>
  <div class="read-progress" aria-hidden="true"><i id="readBar"></i></div>

  <header class="site-head" id="siteHead">
    <div class="container head-inner">
      <a class="brand" href="{root}index.html" aria-label="{e(BOOK['title_fa'])} — خانهٔ کتاب">
        <span class="brand-mark">{rte_mark("rte-mark")}</span>
        <span class="brand-text">
          <b>{e(BOOK['title_fa'])}</b>
          <small lang="en" dir="ltr">RED TEAM ENGINEERING · FA</small>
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
          <span class="brand-mark">{rte_mark("rte-mark")}</span>
          <span class="brand-text"><b>{e(BOOK['title_fa'])}</b><small lang="en" dir="ltr">TRANSLATION &amp; STUDY GUIDE</small></span>
        </a>
        <p>ترجمهٔ فارسی و راهنمای مطالعهٔ کتاب <span lang="en" dir="ltr">Red Team Engineering: The Art of Building Offensive Tools and Infrastructure</span> نوشتهٔ <span lang="en" dir="ltr">Casey Erdmann</span>. این ترجمه با کمک ترجمهٔ ماشینی و بدون ویرایش کامل انسانی تهیه شده و حق نشر اثر اصلی از آنِ نویسنده و ناشر است. آزمایشگاه‌ها شبیه‌سازی آفلاین و ساختگی‌اند و هیچ زیرساخت یا هدف واقعی در آن‌ها وجود ندارد.</p>
      </div>
      <div class="foot-col">
        <h3>مسیرهای کتاب</h3>
        <a href="{root}index.html">خانهٔ کتاب</a>
        <a href="{root}translation/index.html">ترجمهٔ کامل کتاب</a>
        <a href="{root}index.html#roadmap">نقشهٔ راه سه بخش + پیش‌درآمد</a>
        <a href="{root}labs.html">۸ آزمایشگاه تعاملی</a>
        <a href="{root}resources.html">منابع و واژه‌نامه</a>
      </div>
      <div class="foot-col">
        <h3>یادآوری</h3>
        <p class="foot-note">نویسندهٔ کتاب <span lang="en" dir="ltr">Casey Erdmann</span> است. آنچه در این سایت می‌خوانی ترجمهٔ فارسی با کمک ابزارهای ترجمهٔ ماشینی تهیه شده است. همهٔ ابزارها و تکنیک‌های کتاب فقط در ارزیابی‌های مجاز، آزمایشگاه‌های ایزوله و با هماهنگی کتبی و قانونی به کار می‌روند. آزمایشگاه‌های این سایت ساختگی و آفلاین‌اند.</p>
        <a class="foot-lib" href="{lib}">{icon("book", "ico")} کتابخانهٔ gray-deer</a>
      </div>
    </div>
    <div class="container foot-bottom">
      <span>© ۲۰۲۶ gray-deer · ترجمهٔ فارسی برای مطالعهٔ آموزشی · یادگیری مسئولانه</span>
      <span class="foot-signal"><i></i> OFFLINE · SYNTHETIC LABS ONLY</span>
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
    glyph_kids = "<i></i><i></i><i></i>"
    if uid == "ch03":
        glyph_kids = "<i>01</i><i>10</i><i>11</i>"
    return (
        f'<a class="ch-card reveal" href="translation/{unit_href(uid)}" '
        f'data-chapter="{uid}" data-search="{e(search)}" data-has-lab="{1 if lab else 0}" style="--d:{delay}ms">'
        f'<span class="ch-no">{e(unit_no(uid))}<span class="ch-glyph" aria-hidden="true">{glyph_kids}</span></span>'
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

    # neural-network frame with an animated cyberattack path
    _rng = random.Random(20270102)
    _N = {
        'a0': (92, 78, 5), 'a1': (52, 128, 3.5), 'a2': (132, 52, 3.5), 'a3': (58, 196, 4),
        'a4': (140, 128, 3), 'a5': (28, 86, 2.8), 'a6': (110, 166, 3.2),
        'f0': (68, 318, 5), 'f1': (38, 268, 3.5), 'f2': (112, 282, 3.2), 'f3': (42, 390, 4),
        'f4': (126, 382, 3.5), 'f5': (64, 448, 3), 'f6': (18, 338, 2.8),
        'b0': (170, 520, 3), 'b1': (235, 552, 3.5), 'b2': (300, 532, 3), 'b3': (355, 562, 3.2),
        'b4': (410, 532, 3),
        'l0': (478, 470, 5), 'l1': (534, 424, 3.5), 'l2': (565, 492, 4), 'l3': (506, 524, 3.5),
        'l4': (440, 500, 3), 'l5': (576, 556, 2.8), 'l6': (486, 420, 3),
        't0': (518, 88, 5), 't1': (562, 142, 4), 't2': (500, 162, 3.5), 't3': (548, 46, 3),
        't4': (470, 64, 3.2), 't5': (580, 86, 2.8), 't6': (512, 208, 3),
        'r0': (580, 300, 3.5), 'r1': (576, 238, 3), 'r2': (544, 258, 3),
        'p0': (24, 232, 3), 'p1': (40, 254, 3),
    }
    _E = [
        ('a0','a1'),('a0','a2'),('a0','a3'),('a1','a3'),('a1','a5'),('a2','a4'),('a3','a6'),
        ('a4','a6'),('a0','a6'),('a2','a5'),('a3','f1'),('a6','f2'),('a4','f2'),('a1','f1'),
        ('f1','f2'),('f1','f3'),('f2','f4'),('f3','f4'),('f3','f5'),('f4','f5'),('f1','f6'),
        ('f2','f6'),('f0','f1'),('f0','f2'),('f0','f3'),('f0','f4'),('f3','b0'),('f4','b0'),
        ('f5','b0'),('b0','b1'),('b1','b2'),('b2','b3'),('b3','b4'),('b4','l0'),('b3','l0'),
        ('b3','l3'),('b4','l4'),('l0','l1'),('l0','l2'),('l0','l4'),('l0','l6'),('l1','l2'),
        ('l1','l6'),('l2','l3'),('l3','l4'),('l2','l5'),('l3','l5'),('l4','l6'),('l1','r0'),
        ('l2','r0'),('l1','r2'),('r0','r1'),('r0','r2'),('r1','r2'),('r1','r2'),('r0','t1'),
        ('r1','t6'),('t6','t1'),('t6','t2'),('t1','t0'),('t0','t2'),('t0','t4'),('t0','t3'),
        ('t4','t2'),('t3','t5'),('t2','t5'),('t1','t5'),('p0','p1'),('f1','p0'),('p0','a1'),
        ('p1','f1'),('p1','a3'),('f2','r2'),('b1','l4'),('a2','t4'),('b2','l3'),
    ]
    _edges = []
    for k, (u, v) in enumerate(_E):
        x1, y1, _ = _N[u]
        x2, y2, _ = _N[v]
        cls = "net-edge hot" if k % 4 == 0 else "net-edge"
        delay = round(-_rng.uniform(0, 8), 2)
        _edges.append(f'<path class="{cls}" d="M{x1} {y1} L{x2} {y2}" style="--ed:{delay}s"/>')
    _nodes_svg = []
    for k, (name, (x, y, r)) in enumerate(_N.items()):
        cls = f"net-node c{k % 3 + 1}"
        delay = round(-_rng.uniform(0, 5), 2)
        _nodes_svg.append(f'<circle class="{cls}" cx="{x}" cy="{y}" r="{r}" style="--sd:{delay}s"/>')
    _path_pts = ['a0','a3','f1','f0','f3','f5','b0','b1','b2','b3','b4','l0','l1','r0','r1','t6','t2','t0','t3']
    _pd = "M" + " L".join(f"{_N[n][0]} {_N[n][1]}" for n in _path_pts)
    _stages = [
        ('a0', 'ACCESS', 0.0, 92, 44),
        ('f0', 'FIREWALL', -6.6, 68, 366),
        ('l0', 'LATERAL', -3.2, 478, 584),
        ('t0', 'C2', -0.6, 520, 38),
    ]
    _stages_svg = []
    for name, label, sd, lx, ly in _stages:
        x, y, _ = _N[name]
        _stages_svg.append(
            f'<circle class="net-stage" cx="{x}" cy="{y}" r="9" style="--sd:{sd}s"/>'
            f'<text class="net-label" x="{lx}" y="{ly}" text-anchor="middle" style="--sd:{sd}s">{label}</text>'
        )
    neural_svg = (
        '<svg class="rte-neural-svg" viewBox="0 0 600 600" fill="none" preserveAspectRatio="xMidYMid meet">'
        f'<g class="net-edges">{"".join(_edges)}</g>'
        f'<g class="net-nodes">{"".join(_nodes_svg)}</g>'
        f'<g class="net-attack">'
        f'<path class="net-path" d="{_pd}"/>'
        f'<path class="net-packet" d="{_pd}" pathLength="520"/>'
        f'<path class="net-fw" d="M68 300 l14 5 v12 c0 10 -7 16 -14 19 c-7 -3 -14 -9 -14 -19 v-12 z"/>'
        f'{"".join(_stages_svg)}</g>'
        '</svg>'
    )

    body = f"""
    <!-- HERO -->
    <section class="hero">
      <div class="container hero-grid">
        <div class="hero-copy">
          <div class="eyebrow"><span class="pulse"></span> PERSIAN TRANSLATION + STUDY GUIDE<span class="eyebrow-more"> · 3 PARTS / 12 CHAPTERS / 8 LABS</span></div>
          <h1>مهندسی <span class="grad">تیم سرخ</span></h1>
          <p class="hero-en" lang="en" dir="ltr">{e(BOOK['title_en'])}</p>
          <p class="hero-sub-en" lang="en" dir="ltr">{e(BOOK['subtitle_en'])}</p>
          <p class="hero-lead">ترجمهٔ فارسی کتاب کیسی اردمن دربارهٔ هنر ساخت ابزارها و زیرساخت‌های تهاجمی؛ از بهره‌برداری از برنامه‌های وب، صفحات فیشینگ، حملات احراز هویت و بدافزار سفارشی با Go تا Terraform، Serverless، تونل معکوس VPN، Salt Project، Metasploit، Dropbox، تغییردهنده‌های C2 و C2 چندنفره. در کنار ترجمهٔ کامل، هشت آزمایشگاه تعاملی آفلاین، نمونه‌های واقعی و واژه‌نامهٔ فارسی در دسترس است.</p>
          <p class="hero-author">نویسندهٔ کتاب: <b lang="en" dir="ltr">{e(BOOK['author_en'])}</b> <span>·</span> <span>ترجمهٔ فارسی برای مطالعهٔ آموزشی + آزمایشگاه‌های آفلاین</span></p>
          <div class="hero-cta">
            <a class="btn btn-crimson" href="translation/ch00.html">شروع ترجمه از فصل صفر {icon("arrow", "ico")}</a>
            <a class="btn btn-ink js-continue" href="translation/ch00.html" hidden>ادامهٔ مطالعه</a>
            <a class="btn btn-ghost" href="translation/index.html">{icon("book", "ico")} دربارهٔ ترجمه و فهرست کامل</a>
            <a class="btn btn-ghost" href="labs.html">{icon("flask", "ico")} آزمایشگاه‌های تعاملی</a>
          </div>
          <dl class="hero-stats">
            <div><dt>PARTS</dt><dd><b>۳</b><span>بخش اصلی</span></dd></div>
            <div><dt>CHAPTERS</dt><dd><b>۱۲</b><span>فصل</span></dd></div>
            <div><dt>LABS</dt><dd><b>۸</b><span>آزمایشگاه</span></dd></div>
            <div><dt>UNITS</dt><dd><b>۱۵</b><span>واحد مطالعه</span></dd></div>
          </dl>
        </div>

        <div class="hero-art" aria-label="جلد کتاب مهندسی تیم سرخ">
          <div class="rte-scene">
            <div class="rte-neural" aria-hidden="true">{neural_svg}</div>
            <div class="cover3d" data-tilt>
              <div class="cover3d-inner">
                <img src="assets/img/cover.jpg" alt="جلد کتاب Red Team Engineering نوشتهٔ Casey Erdmann" width="681" height="910">
                <span class="cover-edge" aria-hidden="true"></span>
              </div>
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
          <p class="progress-num"><b data-progress-count>۰</b><span>از ۱۵ واحد</span></p>
        </div>
        <div class="progress-track" role="progressbar" aria-label="پیشرفت مطالعه" aria-valuemin="0" aria-valuemax="15" aria-valuenow="0" data-progress-track><i data-progress-bar></i></div>
        <p class="progress-hint" data-progress-hint>هنوز واحدی را علامت نزده‌ای؛ از فصل صفر شروع کن و هر بخش را که تمام کردی علامت بزن.</p>
      </div>
      <aside class="safety-card reveal" style="--d:80ms">
        <span class="mini-kicker">LEARNING NOTE / یادداشت ترجمه</span>
        <h2>ترجمهٔ فارسی با ذکر نام نویسنده</h2>
        <p>این ترجمه با ذکر نام <b lang="en" dir="ltr">Casey Erdmann</b> و برای مطالعهٔ آموزشی تهیه شده است؛ با کمک ابزارهای ماشینی انجام شده، ویرایش کامل انسانی نشده و حق نشر اثر اصلی از آنِ نویسنده و ناشر است. آزمایشگاه‌ها شبیه‌سازی آفلاین و ساختگی‌اند و هیچ زیرساخت واقعی در آن‌ها اجرا نمی‌شود.</p>
      </aside>
    </section>

    <!-- ROADMAP -->
    <section class="roadmap" id="roadmap">
      <div class="container">
        <div class="section-head reveal">
          <div>
            <div class="eyebrow"><span class="pulse"></span> ROADMAP / نقشهٔ راه</div>
            <h2>سه بخش، ۱۲ فصل، پیش‌درآمد، منابع و نمایه</h2>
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
          <span class="search-count" data-search-count>۱۵ واحد</span>
        </div>
        <p class="empty-search" data-empty-search hidden>واحدی با این مشخصات پیدا نشد. عبارت دیگری امتحان کن یا پالایش را روی «همه» بگذار.</p>

        <div class="parts rte-parts" data-parts>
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
        <article class="method-card reveal" style="--d:70ms"><span class="method-no">۰۲</span><h3>آزمایشگاه را تمرین کن</h3><p>هشت آزمایشگاه آفلاین، بازرسی فرم فیشینگ، شبیه‌سازی Brute-Force و Password Spraying، رمزنگاری فایل و پیام C2، برنامه‌ریزی IaC، اتصال Bind و Reverse، تونل معکوس VPN، همگرایی Salt State و مسیریاب تغییردهندهٔ C2 را بی‌خطر و دیداری تمرین می‌دهند.</p></article>
        <article class="method-card reveal" style="--d:140ms"><span class="method-no">۰۳</span><h3>واژه‌نامه و منابع را ببین</h3><p>در صفحهٔ منابع، واژه‌نامهٔ فارسی، اطلس ۱۵ واحد، جعبه‌ابزار مهندسی تیم سرخ و چک‌لیست کوتاه عملیات را مرور کن تا تصویر کلی کتاب در ذهنت جمع شود.</p></article>
        <article class="method-card reveal" style="--d:210ms"><span class="method-no">۰۴</span><h3>مسئولانه به کار ببر</h3><p>همه‌چیز اینجا آموزشی و آفلاین است و در آزمایشگاه‌ها هیچ زیرساخت یا هدف واقعی وجود ندارد. هر ابزار یا تکنیک کتاب را فقط در ارزیابی مجاز با قواعد درگیری، دامنهٔ مشخص و مجوز کتبی به کار ببر.</p></article>
      </div>
    </section>

    <!-- CTA -->
    <section class="container cta-band">
      <div class="cta-panel reveal">
        <div>
          <span class="mini-kicker">READY / آماده‌ای؟</span>
          <h2>از فصل صفر شروع کن و مسیر ۱۵ واحدی را باز کن</h2>
          <p>ابتدا فصل صفر را بخوان تا تفاوت تیم سرخ، تست نفوذ و ابزار امنیت تهاجمی را بشناسی؛ سپس بخش توسعهٔ امنیت تهاجمی، مهندسی امنیت تهاجمی و سناریوهای دنیای واقعی را دنبال کن.</p>
        </div>
        <div class="cta-actions">
          <a class="btn btn-crimson" href="translation/ch00.html">شروع از فصل صفر {icon("arrow", "ico")}</a>
          <a class="btn btn-ghost" href="translation/index.html#toc">فهرست کامل ترجمه</a>
        </div>
      </div>
    </section>
    <script type="application/json" id="translatedUnits">{json.dumps(available_units())}</script>
    """
    desc = ("ترجمهٔ فارسی و راهنمای مطالعهٔ کتاب Red Team Engineering: The Art of Building Offensive Tools and Infrastructure "
            "نوشتهٔ Casey Erdmann؛ سه بخش، ۱۲ فصل، پیش‌گفتار و مقدمه، منابع، نمایه، ۸ آزمایشگاه تعاملی و واژه‌نامهٔ فارسی. "
            "ترجمهٔ فارسی با ذکر نام نویسنده.")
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
        f'<a href="{root}index.html"{idx_cls}><span class="side-no">§</span><span>دربارهٔ ترجمه و فهرست</span></a>'
        '</nav>'
        f'{"".join(blocks)}'
        '<p class="side-label">مسیرهای دیگر</p><nav class="side-nav">'
        f'<a href="{root}../index.html"><span class="side-no">⌂</span><span>خانهٔ کتاب و نقشهٔ راه</span></a>'
        f'<a href="{root}../labs.html"><span class="side-no">⚗</span><span>۸ آزمایشگاه تعاملی</span></a>'
        f'<a href="{root}../resources.html"><span class="side-no">☰</span><span>منابع و واژه‌نامه</span></a>'
        '</nav></details></aside>'
    )


# --------------------------------------------------------------------------
# Per-chapter blueprint animation strips (one relevant animation per unit)
# --------------------------------------------------------------------------
CH_ANIM_CHILDREN = {
    "front": '<i class="ca-page"></i><i class="ca-ink k1"></i><i class="ca-ink k2"></i><i class="ca-ink k3"></i>',
    "ch00": ('<i class="ca-gear g1"></i><i class="ca-gear g2"></i><i class="ca-wrench"></i>'
             '<i class="ca-nut"></i><i class="ca-nut n2"></i>'),
    "ch01": '<i class="ca-win"></i><i class="ca-form"></i><i class="ca-hook"></i><i class="ca-cur"></i>',
    "ch02": ('<i class="ca-lock"></i><i class="ca-key"></i><i class="ca-pin p1"></i>'
             '<i class="ca-pin p2"></i><i class="ca-pin p3"></i>'),
    "ch03": ('<i class="ca-byte b1">0x7f</i><i class="ca-byte b2">4c45</i><i class="ca-byte b3">4602</i>'
             '<i class="ca-byte b4">0001</i><i class="ca-compile"></i>'),
    "ch04": ('<i class="ca-mast"></i><i class="ca-jib"></i><i class="ca-cable"></i>'
             '<i class="ca-brick r1"></i><i class="ca-brick r2"></i><i class="ca-brick r3"></i>'),
    "ch05": ('<i class="ca-layer l1"></i><i class="ca-layer l2"></i><i class="ca-layer l3"></i>'
             '<i class="ca-layer l4"></i><i class="ca-layer l5"></i><i class="ca-packet"></i>'),
    "ch06": ('<i class="ca-tunnel"></i><i class="ca-node n1"></i><i class="ca-node n2"></i>'
             '<i class="ca-flow f1"></i><i class="ca-flow f2"></i><i class="ca-flow f3"></i>'),
    "ch07": ('<i class="ca-gear g1"></i><i class="ca-gear g2"></i><i class="ca-check"></i>'
             '<i class="ca-minion"></i><i class="ca-minion m2"></i>'),
    "ch08": ('<i class="ca-target"></i><i class="ca-bolt"></i><i class="ca-spark"></i>'
             '<i class="ca-spark s2"></i>'),
    "ch09": '<i class="ca-rope"></i><i class="ca-beacon"></i><i class="ca-pad"></i><i class="ca-cell"></i>',
    "ch10": ('<i class="ca-env"></i><i class="ca-rnode rn1"></i><i class="ca-rnode rn2"></i>'
             '<i class="ca-hop h1"></i><i class="ca-hop h2"></i>'),
    "ch11": ('<i class="ca-ring"></i><i class="ca-hub"></i><i class="ca-orbit">'
             '<i class="ca-op o1"></i><i class="ca-op o2"></i><i class="ca-op o3"></i></i>'),
    "resources": ('<i class="ca-spine s1"></i><i class="ca-spine s2"></i><i class="ca-spine s3"></i>'
                  '<i class="ca-spine s4"></i><i class="ca-scan"></i>'),
    "index": ('<i class="ca-cell c1"></i><i class="ca-cell c2"></i><i class="ca-cell c3"></i>'
              '<i class="ca-cell c4"></i><i class="ca-cell c5"></i><i class="ca-cell c6"></i>'
              '<i class="ca-lens"></i>'),
}
CH_ANIM_LABEL = {
    "front": "FRONT MATTER · PAGE FLIP", "ch00": "CH.00 · TRADECRAFT",
    "ch01": "CH.01 · WEB EXPLOITS", "ch02": "CH.02 · AUTH ATTACKS",
    "ch03": "CH.03 · MALWARE DEV", "ch04": "CH.04 · IaC DEPLOY",
    "ch05": "CH.05 · NETWORK / C2", "ch06": "CH.06 · REVERSE TUNNEL",
    "ch07": "CH.07 · SALT STATES", "ch08": "CH.08 · METASPLOIT",
    "ch09": "CH.09 · DROPBOX", "ch10": "CH.10 · REDIRECTORS",
    "ch11": "CH.11 · MULTIPLAYER", "resources": "RESOURCES · ATLAS",
    "index": "INDEX · SEARCH",
}
LABS_ANIM = ('<div class="ch-anim ch-anim--labs" data-ca="LABS · OFFLINE" aria-hidden="true">'
             '<i class="ca-scope"></i><i class="ca-blip"></i><i class="ca-eq e1"></i>'
             '<i class="ca-eq e2"></i><i class="ca-eq e3"></i><i class="ca-eq e4"></i></div>')
RESOURCES_ANIM = ('<div class="ch-anim ch-anim--resources" data-ca="RESOURCES · SCAN" aria-hidden="true">'
                  + CH_ANIM_CHILDREN["resources"] + '</div>')


def chapter_anim(uid):
    kids = CH_ANIM_CHILDREN.get(uid)
    if not kids:
        return ""
    return (f'<div class="ch-anim ch-anim--{uid}" data-ca="{CH_ANIM_LABEL[uid]}" '
            f'aria-hidden="true">{kids}</div>')


def part_banner(p):
    if p["n"] == 0:
        en_label = "Getting Started · Toolcraft & Introduction"
        fa_label = "پیش‌درآمد · شروع کار"
        no_small, no_big = "INTRO", "۰"
    elif p["n"] == 4:
        en_label = "Resources & Subject Index"
        fa_label = "منابع و نمایهٔ موضوعی"
        no_small, no_big = "REF", "م–ن"
    else:
        en_label = f"Part {p['n']} · {p['en']}"
        fa_label = f"بخش {fa2(p['n'])} · {p['fa']}"
        no_small, no_big = "PART", fa2(p["n"])
    PB_CHILDREN = {
        0: '<i class="pb-g1"></i><i class="pb-g2"></i><i class="pb-g3"></i>',
        1: '<i class="pb-b pb-b1"></i><i class="pb-b pb-b2"></i><i class="pb-b pb-b3"></i>',
        2: '<i class="pb-mast"></i><i class="pb-jib"></i><i class="pb-cable"></i>',
        3: '<i class="pb-hub"></i><i class="pb-r"></i><i class="pb-r r2"></i>',
        4: ('<i class="pb-sp pb-sp1"></i><i class="pb-sp pb-sp2"></i><i class="pb-sp pb-sp3"></i>'
            '<i class="pb-scan"></i>'),
    }
    return f"""
    <section class="part-banner reveal" data-part="{p['n']}" aria-label="آغاز {e(fa_label)}">
      <div class="part-banner-no"><span>{no_small}</span><b>{no_big}</b></div>
      <div class="part-banner-body">
        <p class="part-banner-en" lang="en" dir="ltr">{e(en_label)}</p>
        <h2>{e(fa_label)}</h2>
        <p class="part-banner-desc">{e(p['desc'])}</p>
      </div>
      <span class="pb-anim" data-part="{p['n']}" aria-hidden="true">{PB_CHILDREN[p['n']]}</span>
    </section>"""


def credit_box():
    return f"""
    <aside class="credit-box reveal" aria-label="اعتبار ترجمه">
      <div class="credit-mark">{rte_mark("rte-mark")}</div>
      <div>
        <span class="mini-kicker">CREDIT / اعتبار ترجمه</span>
        <h2>ترجمهٔ فارسی با ذکر نام نویسنده</h2>
        <p>نویسندهٔ کتاب <b lang="en" dir="ltr">{e(BOOK['author_en'])}</b> است. این ترجمه با کمک ابزارهای ترجمهٔ ماشینی و بدون ویرایش کامل انسانی تهیه شده است؛ حق نشر اثر اصلی، جلد و مطالب آن از آنِ نویسنده و ناشر است.</p>
      </div>
    </aside>"""


def pager_html(root, uid):
    idx = UNIT_ORDER.index(uid)
    if idx > 0:
        pu = UNIT_ORDER[idx - 1]
        pl, pe = unit_label(pu)
        prev = (unit_href(pu, root), pl, pe)
    else:
        prev = (f"{root}index.html", "دربارهٔ ترجمه و فهرست", "Front matter & contents")
    if idx < len(UNIT_ORDER) - 1:
        nu = UNIT_ORDER[idx + 1]
        nl, ne = unit_label(nu)
        nxt = (unit_href(nu, root), nl, ne)
    else:
        nxt = (f"{root}../labs.html", "آزمایشگاه‌های تعاملی", "8 offline labs")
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
    elif uid == "resources":
        label = "منابع"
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
            no = "پیش‌درآمد"
            en = "Getting started · Toolcraft & introduction"
        elif p["n"] == 4:
            no = "منابع"
            en = "Resources · Subject index"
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
          <h2 id="toc-title">پیش‌گفتار، ۱۲ فصل، منابع و نمایه</h2>
        </div>
        <p>فهرست کامل کتاب به ترتیب متن اصلی. هر ۱۵ واحد به فارسی ترجمه شده‌اند و با کلیک روی هر عنوان مستقیم به همان واحد می‌روی. فصل‌های دارای آزمایشگاه در صفحهٔ آزمایشگاه‌ها تمرین تعاملی دارند و نمایهٔ موضوعی صفحهٔ جست‌وجوی جداگانه دارد.</p>
      </div>
      <div class="toc-parts">{''.join(parts_html)}</div>
    </section>"""


def render_translation_index():
    body = f"""
    <section class="page-hero translation-hero">
      <div class="container trans-hero-grid">
        <div class="trans-hero-copy">
          <div class="eyebrow"><span class="pulse"></span> PERSIAN TRANSLATION · RED TEAM ENGINEERING<span class="eyebrow-more"> · 3 PARTS / 12 CHAPTERS</span></div>
          <h1>مهندسی <span class="grad">تیم سرخ</span></h1>
          <p class="hero-en" lang="en" dir="ltr">{e(BOOK['title_en'])}</p>
          <p class="hero-sub-en" lang="en" dir="ltr">{e(BOOK['subtitle_en'])} · {e(BOOK['author_en'])}</p>
          <p class="page-hero-lead">ترجمهٔ فارسی کتاب <b>مهندسی تیم سرخ</b>، از تفاوت تیم سرخ با تست نفوذ و ابزار امنیت تهاجمی تا ساخت صفحات فیشینگ، حملات احراز هویت، توسعهٔ بدافزار سفارشی با Go، زیرساخت به‌عنوان کد با Terraform و Serverless، مبانی شبکه و C2، تونل معکوس VPN، مدیریت زیرساخت با Salt Project و سناریوهای عملیاتی با Metasploit، Empire، Gophish، تغییردهنده‌های C2 و C2 چندنفره؛ به همراه منابع و نمایهٔ موضوعی. این ترجمه با ذکر نام نویسنده و برای مطالعهٔ آموزشی تهیه شده است.</p>
          <p class="hero-author">نویسندهٔ کتاب: <b lang="en" dir="ltr">{e(BOOK['author_en'])}</b> <span>·</span> <span>ترجمهٔ فارسی برای مطالعهٔ آموزشی</span></p>
          <div class="hero-cta">
            <a class="btn btn-crimson" href="ch00.html">شروع از فصل صفر {icon("arrow", "ico")}</a>
            <a class="btn btn-ghost" href="#toc">{icon("book", "ico")} فهرست کامل مطالب</a>
            <a class="btn btn-ghost" href="../labs.html">{icon("flask", "ico")} آزمایشگاه‌های تعاملی</a>
          </div>
        </div>
        <div class="trans-hero-art rte-cover" aria-label="جلد کتاب">
          <div class="rte-floor rte-floor--sm" aria-hidden="true"></div>
          <div class="rte-crane" aria-hidden="true">
            <i class="rc-mast"></i><i class="rc-jib"></i><i class="rc-cable"><i class="rc-load"></i></i>
          </div>
          <span class="rte-spark s-1" aria-hidden="true"></span>
          <span class="rte-spark s-2" aria-hidden="true"></span>
          <span class="rte-spark s-3" aria-hidden="true"></span>
          <div class="cover3d" data-tilt>
            <div class="cover3d-inner">
              <img src="../assets/img/cover.jpg" alt="جلد کتاب Red Team Engineering نوشتهٔ Casey Erdmann" width="681" height="910">
              <span class="cover-edge" aria-hidden="true"></span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <div class="container translation-index-layout">
      {sidebar_index("", current="toc")}
      <div class="translation-index-main">
        <article class="chapter translation-front translation-body" aria-label="دربارهٔ این ترجمه">
          <h2 id="about-translation">دربارهٔ این ترجمه</h2>
          <p>این بخش متن فارسی کتاب <b>Red Team Engineering: The Art of Building Offensive Tools and Infrastructure</b> نوشتهٔ <b>Casey Erdmann</b> را در ۱۵ واحد مطالعاتی عرضه می‌کند: پیش‌گفتار و مقدمه، فصل ۰ (ابزارهای حرفهٔ تهاجمی)، فصل‌های ۱ تا ۱۱ در سه بخش، منابع و نمایهٔ موضوعی.</p>
          <p>واحدها در سه بخش اصلی کتاب گروه‌بندی شده‌اند: توسعهٔ امنیت تهاجمی (فصل‌های ۱ تا ۳)، مهندسی امنیت تهاجمی (فصل‌های ۴ تا ۷) و امنیت تهاجمی در دنیای واقعی (فصل‌های ۸ تا ۱۱)؛ به همراه پیش‌درآمد و بخش منابع و نمایه. شکل‌های کتاب (۸۷ تصویر استخراج‌شده از PDF منبع) در جای خود آمده‌اند و در انتهای هر صفحهٔ مطالعه، اصطلاح‌های فنی همان بخش با معادل انگلیسی و توضیح کوتاه فارسی آورده شده است.</p>
          <p>ترجمه با کمک ابزارهای ترجمهٔ ماشینی و ویرایش ساختاری انجام شده است؛ بنابراین ممکن است در برخی جمله‌ها لحن ماشینی یا خطای نگارشی دیده شود. نام ابزارها، دستورها، نام APIها و نمونه‌کدها تا حد امکان به شکل اصلی نگه داشته شده‌اند. هدف این ترجمه صرفاً کمک به مطالعهٔ فارسی‌زبانان است. اگر به متن اصلی دسترسی داری، برای ارجاع دقیق به کتاب چاپی یا PDF اصلی مراجعه کن.</p>
        </article>
      </div>
    </div>

    <div class="container">{toc_section()}</div>
    """
    desc = ("ترجمهٔ فارسی کتاب Red Team Engineering نوشتهٔ Casey Erdmann: "
            "پیش‌گفتار، فصل ۰ تا ۱۱ در سه بخش، منابع، نمایهٔ موضوعی و فهرست کامل مطالب.")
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
        desc = ("ترجمهٔ فارسی پیش‌گفتار، سپاس‌گزاری‌ها و مقدمهٔ کتاب Red Team Engineering نوشتهٔ Casey Erdmann.")
    elif uid == "resources":
        p = PART_BY_N[u["part"]]
        crumbs = ('<nav class="crumbs" aria-label="مسیر صفحه">'
                  '<a href="../index.html">خانهٔ کتاب</a><span>/</span>'
                  '<a href="index.html">ترجمهٔ کامل</a><span>/</span>'
                  f'<a href="index.html#part-{p["n"]}">{e(part_no_label(p))} · {e(p["fa"])}</a><span>/</span>'
                  '<span>منابع</span></nav>')
        kicker = '<span class="pill pill-crimson">ترجمهٔ کامل · منابع</span><span class="pill">منابع و نمایه</span>'
        en = u["en"]
        banner = part_banner(p) if p["units"][0] == uid else ""
        title_tag = "ترجمهٔ منابع کتاب"
        desc = "ترجمهٔ فارسی بخش منابع کتاب Red Team Engineering نوشتهٔ Casey Erdmann: وب‌سایت‌ها، مخازن و کتاب‌های پیشنهادی."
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
        desc = ("نمایهٔ موضوعی فارسی کتاب Red Team Engineering نوشتهٔ Casey Erdmann، "
                "با ارجاع به شمارهٔ صفحات کتاب اصلی و جست‌وجوی درون‌صفحه‌ای.")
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
            kicker = (f'<span class="pill pill-crimson">ترجمهٔ کامل · فصل {fa2(n)} از ۱۱</span>'
                      f'<span class="pill">بخش {fa(p["n"])} · {e(p["fa"])}</span>')
        en = f'Chapter {n} · {u["en"]}'
        banner = part_banner(p) if p["units"][0] == uid else ""
        title_tag = f"ترجمهٔ فصل {fa2(n)} · {u['fa']}"
        desc = (f"ترجمهٔ کامل فارسی فصل {fa2(n)} کتاب Red Team Engineering نوشتهٔ Casey Erdmann: "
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
            <input type="search" id="indexSearch" placeholder="جست‌وجو در نمایه… مثلاً Terraform، Salt، Gophish، C2" aria-label="جست‌وجو در نمایه" autocomplete="off">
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
          <summary>{icon("book", "ico")} در این {'بخش' if uid in ('front', 'resources') else 'فصل'} می‌خوانید</summary>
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
          {chapter_anim(uid)}
          <div class="chapter-actions">{actions}</div>
          <p class="translation-credit-line">{icon("book", "ico")} ترجمهٔ فارسی با ذکر نام نویسنده · نویسندهٔ کتاب: <b lang="en" dir="ltr">{e(BOOK['author_en'])}</b> · <a href="index.html">دربارهٔ ترجمه</a></p>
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
    if lid == "phish":
        return f"""
        <div class="widget" data-widget="lab-phish">
          <h4>کارگاه فرم ورود و ثبت اعتبار — همه‌چیز ساختگی</h4>
          <p class="widget-hint">{e(LABS['phish']['hint'])}</p>
          <div class="lab-row">
            <label>متد فرم
              <select data-ph-method>
                <option value="GET">GET</option>
                <option value="POST" selected>POST</option>
              </select>
            </label>
            <label>آدرس مقصد ارسال
              <input type="text" data-ph-action value="/login.php" dir="ltr" autocomplete="off" spellcheck="false">
            </label>
            <label>نام فیلد نام کاربری
              <input type="text" data-ph-user value="username" dir="ltr" autocomplete="off" spellcheck="false">
            </label>
            <label>نام فیلد گذرواژه
              <input type="text" data-ph-pass value="password" dir="ltr" autocomplete="off" spellcheck="false">
            </label>
          </div>
          <div class="lab-row">
            <label class="switch"><input type="checkbox" data-ph-send checked><span class="switch-ui" aria-hidden="true"></span><span>ارسال درخواست به سرور</span></label>
          </div>
          <div class="lab-row">
            <button type="button" class="btn btn-sm btn-crimson" data-ph-run>ساخت و ثبت درخواست</button>
          </div>
          <div class="lab-out fa" data-ph-out aria-live="polite">مقادیر را تغییر بده و «ساخت و ثبت درخواست» را بزن.</div>
          <div class="lab-out" data-ph-http aria-live="polite"></div>
          <p class="lab-msg">یک صفحهٔ فیشینگ ساده فقط HTML است؛ اما همین چند خط نشان می‌دهد که مرورگر چگونه دادهٔ فرم را کدگذاری و به آدرس مقصد می‌فرستد. در صفحه‌های واقعی، مقصد ارسال فرم و دامنهٔ آن مهم‌ترین چیزی است که کاربر باید بررسی کند. این آزمایشگاه هیچ درخواست شبکه‌ای نمی‌فرستد.</p>
        </div>"""
    if lid == "auth":
        return f"""
        <div class="widget" data-widget="lab-auth">
          <h4>شبیه‌ساز Brute-Force و Password Spraying</h4>
          <p class="widget-hint">{e(LABS['auth']['hint'])}</p>
          <div class="lab-row">
            <label>حالت حمله
              <select data-au-mode>
                <option value="brute">Brute-Force — تمرکز روی یک حساب</option>
                <option value="spray" selected>Password Spraying — یک رمز روی چند حساب</option>
              </select>
            </label>
            <label>تعداد حساب‌ها
              <input type="number" data-au-accounts value="6" min="1" max="12" dir="ltr">
            </label>
            <label>آستانهٔ قفل حساب
              <select data-au-lock>
                <option value="5" selected>۵ تلاش ناموفق</option>
                <option value="3">۳ تلاش ناموفق</option>
                <option value="0">بدون قفل حساب</option>
              </select>
            </label>
          </div>
          <div class="lab-row">
            <button type="button" class="btn btn-sm btn-crimson" data-au-run>اجرای شبیه‌سازی</button>
          </div>
          <div class="lab-out fa" data-au-out aria-live="polite">حالت و تعداد حساب‌ها را انتخاب کن و «اجرای شبیه‌سازی» را بزن؛ هیچ ورودی واقعی آزمایش نمی‌شود.</div>
          <div class="lab-stat-row" data-au-stats></div>
          <div class="trace-list" data-au-list></div>
          <p class="lab-msg">Brute-Force روی یک حساب چند رمز را امتحان می‌کند و سریع به آستانهٔ قفل می‌خورد؛ Password Spraying یک رمز رایج را روی چند حساب امتحان می‌کند تا از قفل حساب فرار کند. داده‌های این شبیه‌ساز ساختگی‌اند.</p>
        </div>"""
    if lid == "crypto":
        return f"""
        <div class="widget" data-widget="lab-crypto">
          <h4>کارگاه رمزنگاری فایل و پیام C2 — شبیه‌سازی آموزشی</h4>
          <p class="widget-hint">{e(LABS['crypto']['hint'])}</p>
          <div class="lab-row">
            <label>کلید
              <input type="text" data-cr-key value="rte-demo-key" dir="ltr" autocomplete="off" spellcheck="false">
            </label>
            <label>Nonce
              <input type="text" data-cr-nonce value="nonce-1404" dir="ltr" autocomplete="off" spellcheck="false">
            </label>
          </div>
          <div class="lab-row">
            <label>متن فایل ساختگی
              <textarea data-cr-input rows="2" dir="ltr" spellcheck="false">quarterly-report: synthetic data only</textarea>
            </label>
          </div>
          <div class="lab-row">
            <button type="button" class="btn btn-sm btn-crimson" data-cr-enc>رمزگذاری</button>
            <button type="button" class="btn btn-sm btn-ghost" data-cr-dec>رمزگشایی</button>
          </div>
          <div class="lab-out" data-cr-out aria-live="polite">خروجی Base64 اینجا نمایش داده می‌شود.</div>
          <div class="lab-out fa" data-cr-msg aria-live="polite"></div>
          <div class="lab-row">
            <label>پیام Beacon ساختگی (Base64)
              <input type="text" data-cr-beacon value="eyJjbWQiOiJ3aG9hbWkiLCJpZCI6InJ0ZS1kZW1vIn0=" dir="ltr" autocomplete="off" spellcheck="false">
            </label>
            <button type="button" class="btn btn-sm btn-ghost" data-cr-bdec>رمزگشایی Beacon</button>
          </div>
          <div class="lab-out" data-cr-bout aria-live="polite">برای دیدن دستور داخل پیام Beacon، «رمزگشایی Beacon» را بزن.</div>
          <p class="lab-msg">این ابزار یک شبیه‌سازی آموزشی با جریان کلیدی ساده است، نه پیاده‌سازی واقعی AES-GCM. هدف آن نشان‌دادن نقش کلید و Nonce و تفاوت رمزنگاری با Base64 است: Base64 فقط نمایش است و رمزنگاری محسوب نمی‌شود.</p>
        </div>"""
    if lid == "iac":
        return f"""
        <div class="widget" data-widget="lab-iac">
          <h4>برنامه‌ریز Terraform و گروه امنیتی AWS — پیکربندی ساختگی</h4>
          <p class="widget-hint">{e(LABS['iac']['hint'])}</p>
          <div class="lab-row">
            <label>منابع این پروژه
              <select data-iac-resource>
                <option value="ec2" selected>EC2 + Security Group</option>
                <option value="lambda">Lambda + API Gateway</option>
                <option value="both">هر دو</option>
              </select>
            </label>
            <label>محدودهٔ ورودی مجاز (CIDR)
              <select data-iac-cidr>
                <option value="0.0.0.0/0" selected>0.0.0.0/0 — همهٔ اینترنت</option>
                <option value="10.10.0.0/16">10.10.0.0/16 — شبکهٔ داخلی</option>
                <option value="203.0.113.10/32">203.0.113.10/32 — یک IP مشخص</option>
              </select>
            </label>
          </div>
          <div class="lab-checks" data-iac-ports>
            <label><input type="checkbox" data-iac-port value="22" checked> 22 — SSH</label>
            <label><input type="checkbox" data-iac-port value="80"> 80 — HTTP</label>
            <label><input type="checkbox" data-iac-port value="443" checked> 443 — HTTPS / C2</label>
            <label><input type="checkbox" data-iac-port value="3389"> 3389 — RDP</label>
            <label><input type="checkbox" data-iac-port value="1194"> 1194 — OpenVPN</label>
          </div>
          <div class="lab-row">
            <button type="button" class="btn btn-sm btn-crimson" data-iac-run>اجرای terraform plan</button>
          </div>
          <div class="lab-out fa" data-iac-out aria-live="polite">پورت‌ها و CIDR را انتخاب کن و «اجرای terraform plan» را بزن.</div>
          <div class="trace-list" data-iac-list></div>
          <p class="lab-msg">در کد واقعی، Terraform ابتدا وضعیت فعلی و پیکربندی را مقایسه می‌کند و سپس برنامهٔ ساخت، تغییر یا حذف منابع را نشان می‌دهد. بازگذاشتن 22، 3389 یا 5900 روی 0.0.0.0/0 در ارزیابی‌های واقعی یکی از شایع‌ترین خطاهای پیکربندی است.</p>
        </div>"""
    if lid == "c2flow":
        return f"""
        <div class="widget" data-widget="lab-c2flow">
          <h4>شبیه‌ساز اتصال Bind و Reverse C2</h4>
          <p class="widget-hint">{e(LABS['c2flow']['hint'])}</p>
          <div class="lab-row">
            <label>نوع اتصال
              <select data-c2-mode>
                <option value="bind">Bind Shell — هدف گوش می‌دهد</option>
                <option value="reverse" selected>Reverse Shell — هدف تماس می‌گیرد</option>
              </select>
            </label>
            <label class="switch"><input type="checkbox" data-c2-inbound><span class="switch-ui" aria-hidden="true"></span><span>فایروال ورودی هدف بسته است</span></label>
            <label class="switch"><input type="checkbox" data-c2-outbound checked><span class="switch-ui" aria-hidden="true"></span><span>خروجی 443 به اینترنت باز است</span></label>
          </div>
          <div class="lab-row">
            <button type="button" class="btn btn-sm btn-crimson" data-c2-run>آزمایش اتصال</button>
          </div>
          <div class="lab-out fa" data-c2-out aria-live="polite">حالت را انتخاب کن و «آزمایش اتصال» را بزن.</div>
          <div class="trace-list" data-c2-steps></div>
          <p class="lab-msg">در Bind، مهاجم باید به پورتی که روی هدف باز شده وصل شود؛ NAT و فایروال ورودی معمولاً این مسیر را می‌بندند. در Reverse، هدف به سمت سرور C2 اتصال خروجی برقرار می‌کند، بنابراین فایروال ورودی مانع نیست و فقط سیاست خروجی مهم است.</p>
        </div>"""
    if lid == "vpn":
        return f"""
        <div class="widget" data-widget="lab-vpn">
          <h4>طراح تونل معکوس VPN و پیوت</h4>
          <p class="widget-hint">{e(LABS['vpn']['hint'])}</p>
          <div class="lab-row">
            <label>محل دستگاه Dropbox
              <select data-vpn-drop>
                <option value="internal" selected>شبکهٔ داخلی مشتری</option>
                <option value="dmz">DMZ</option>
                <option value="external">اینترنت بیرونی</option>
              </select>
            </label>
            <label>سرور VPN
              <select data-vpn-server>
                <option value="vpn" selected>vpn-gateway (EC2)</option>
                <option value="c2">c2-server (EC2)</option>
                <option value="none">بدون سرور VPN</option>
              </select>
            </label>
            <label class="switch"><input type="checkbox" data-vpn-egress checked><span class="switch-ui" aria-hidden="true"></span><span>خروجی 1194 باز است</span></label>
          </div>
          <div class="lab-row">
            <button type="button" class="btn btn-sm btn-crimson" data-vpn-run>آزمایش مسیر</button>
          </div>
          <div class="lab-out fa" data-vpn-out aria-live="polite">ترکیب‌ها را انتخاب کن و «آزمایش مسیر» را بزن.</div>
          <div class="trace-list" data-vpn-steps></div>
          <p class="lab-msg">تونل معکوس VPN یعنی کلاینت داخل شبکه به سرور بیرونی وصل می‌شود. سپس اپراتور از طریق آدرس تونل به شبکهٔ داخلی می‌رسد. دستگاه باید داخل شبکه یا DMZ باشد و خروجی لازم برای پورت VPN (معمولاً UDP 1194) باز باشد.</p>
        </div>"""
    if lid == "salt":
        return f"""
        <div class="widget" data-widget="lab-salt">
          <h4>همگرایی حالت Salt Project</h4>
          <p class="widget-hint">{e(LABS['salt']['hint'])}</p>
          <div class="lab-row">
            <label>Salt State
              <select data-salt-state>
                <option value="pkg">install_pkg — نصب بستهٔ agent</option>
                <option value="service">service_up — روشن‌بودن سرویس</option>
                <option value="config">config_file — فایل پیکربندی</option>
              </select>
            </label>
            <div class="lab-field">Minionهای هدف
              <span class="lab-checks" data-salt-minions>
                <label><input type="checkbox" data-salt-minion value="web1" checked> web1</label>
                <label><input type="checkbox" data-salt-minion value="db1" checked> db1</label>
                <label><input type="checkbox" data-salt-minion value="dropbox" checked> dropbox</label>
              </span>
            </div>
          </div>
          <div class="lab-row">
            <label class="switch"><input type="checkbox" data-salt-drift><span class="switch-ui" aria-hidden="true"></span><span>شبیه‌سازی انحراف پیکربندی</span></label>
            <button type="button" class="btn btn-sm btn-crimson" data-salt-run>اعمال حالت</button>
            <button type="button" class="btn btn-sm btn-ghost" data-salt-reset>بازنشانی</button>
          </div>
          <div class="lab-out" data-salt-yaml>pkg.installed:
  - name: rte-agent

rte-agent.service:
  service.running:
    - enable: True</div>
          <div class="lab-out fa" data-salt-out aria-live="polite">یک State و Minionها را انتخاب کن، سپس «اعمال حالت» را بزن.</div>
          <div class="trace-list" data-salt-list></div>
          <p class="lab-msg">یک Salt State وضعیت مطلوب را توصیف می‌کند. اگر سیستم قبلاً در آن وضعیت باشد، اجرای دوباره باید تغییری ایجاد نکند (idempotent). گزینهٔ «انحراف پیکربندی» نشان می‌دهد State چگونه می‌تواند وضعیت drifted را به حالت مطلوب برگرداند.</p>
        </div>"""
    if lid == "redirector":
        return f"""
        <div class="widget" data-widget="lab-redirector">
          <h4>مسیریاب تغییردهندهٔ C2 و فیلتر کاربر</h4>
          <p class="widget-hint">{e(LABS['redirector']['hint'])}</p>
          <div class="lab-row">
            <label>مسیر درخواست
              <select data-rd-path>
                <option value="/login" selected>/login</option>
                <option value="/api/beacon">/api/beacon</option>
                <option value="/admin">/admin</option>
              </select>
            </label>
            <label>User-Agent
              <select data-rd-ua>
                <option value="browser" selected>مرورگر معمولی Chrome</option>
                <option value="beacon">Implant Beacon (Go-http-client)</option>
                <option value="curl">ابزار خط فرمان curl</option>
              </select>
            </label>
            <label>توکن
              <input type="text" data-rd-token value="rte-demo-token" dir="ltr" autocomplete="off" spellcheck="false">
            </label>
          </div>
          <div class="lab-row">
            <label class="switch"><input type="checkbox" data-rd-rule><span class="switch-ui" aria-hidden="true"></span><span>فقط مسیر /login مجاز است (بقیه مسدود)</span></label>
            <button type="button" class="btn btn-sm btn-crimson" data-rd-run>ارسال درخواست ساختگی</button>
          </div>
          <div class="lab-out fa" data-rd-out aria-live="polite">مسیر، User-Agent و توکن را انتخاب کن و «ارسال درخواست» را بزن.</div>
          <div class="trace-list" data-rd-steps></div>
          <p class="lab-msg">تغییردهندهٔ C2 یک لایهٔ میانی است: درخواست‌های Beacon را به سرور اصلی می‌فرستد، بازدیدکنندگان نامناسب (مثل مرورگر یا ابزار تحلیل) را به صفحهٔ طعمه هدایت می‌کند و بقیه را مسدود می‌کند. به همین دلیل آدرس عمومی همیشه مقصد نهایی نیست.</p>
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
        <div class="eyebrow"><span class="pulse"></span> LABS / ۸ آزمایشگاه تعاملی</div>
        <h1>آزمایشگاه‌های <span class="grad">مهندسی تیم سرخ</span></h1>
        <p class="page-hero-lead">این هشت آزمایشگاه مفاهیم کلیدی فصل‌های ۱، ۲، ۳، ۴، ۵، ۶، ۷ و ۱۰ را به‌صورت دیداری و تعاملی تمرین می‌دهند: بازرسی فرم فیشینگ، شبیه‌سازی Brute-Force و Password Spraying، رمزنگاری فایل و پیام C2، برنامه‌ریزی IaC با Terraform، اتصال Bind و Reverse، تونل معکوس VPN، همگرایی Salt State و مسیریاب تغییردهندهٔ C2. همه‌چیز کاملاً در مرورگر و آفلاین اجرا می‌شود؛ هیچ کد مخربی اجرا نمی‌شود، هیچ زیرساختی ساخته نمی‌شود و هیچ درخواست شبکه‌ای فرستاده نمی‌شود. برای یادگیری بهتر، ابتدا فصل مرتبط را بخوان، پیش‌بینی خودت را بنویس و بعد آزمایش کن.</p>
        {LABS_ANIM}
        <nav class="lab-nav" aria-label="فهرست آزمایشگاه‌ها">{chips}</nav>
      </div>
    </section>
    <div class="container labs-stack">
      {''.join(lab_blocks)}
      <aside class="safety-card reveal" style="margin-top:6px">
        <span class="mini-kicker">SAFE BY DESIGN / امن به‌صورت طراحی</span>
        <h2>شبیه‌سازی آموزشی، بدون هیچ زیرساخت واقعی</h2>
        <p>همهٔ پورت‌ها، آدرس‌ها، حساب‌ها، پیام‌ها و پاسخ‌های این آزمایشگاه‌ها ساختگی و فقط برای درک مفهوم‌اند. تکنیک‌های این کتاب باید فقط در ارزیابی‌های مجاز، با قواعد درگیری مشخص و مجوز کتبی مالک سیستم به کار روند. هرگز سرور، کمپین فیشینگ، تونل یا Implant واقعی را علیه سامانه‌هایی که مالک آن‌ها نیستی یا مجوز نداری اجرا نکن.</p>
      </aside>
    </div>
    """
    desc = ("هشت آزمایشگاه تعاملی و آفلاین برای درک مفاهیم مهندسی تیم سرخ: فرم فیشینگ، Brute-Force و Spraying، "
            "رمزنگاری و پیام C2، Terraform و امنیت شبکه، Bind و Reverse، تونل معکوس VPN، Salt State و تغییردهندهٔ C2.")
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
        elif u["kind"] in ("resources", "index"):
            part_txt = "منابع و نمایه"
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
        <p class="page-hero-lead">اینجا اطلس ۱۵ واحد کتاب، واژه‌نامهٔ {fa(len(GLOSSARY))} اصطلاح کلیدی، چک‌لیست کوتاه عملیات تیم سرخ، جعبه‌ابزار فصل‌ها و یادداشت روش ترجمه را یک‌جا داری. این بخش مکمل ترجمه است و به‌صورت مستقل و فارسی نوشته شده است.</p>
        {RESOURCES_ANIM}
        <div class="hero-cta">
          <a class="btn btn-crimson" href="translation/index.html">{icon("book", "ico")} ترجمهٔ کامل کتاب</a>
          <a class="btn btn-ghost" href="#glossary">واژه‌نامه</a>
          <a class="btn btn-ghost" href="#atlas">اطلس ۱۵ واحد</a>
          <a class="btn btn-ghost" href="#toolbox">جعبه‌ابزار</a>
          <a class="btn btn-ghost" href="labs.html">{icon("flask", "ico")} آزمایشگاه‌ها</a>
        </div>
      </div>
    </section>

    <div class="container resources-stack">
      <section id="atlas" aria-labelledby="atlas-title">
        <div class="section-head reveal">
          <div><div class="eyebrow"><span class="pulse"></span> UNIT ATLAS</div><h2 id="atlas-title">اطلس واحدهای کتاب</h2></div>
          <p>فهرست پیش‌گفتار، فصل ۰ تا ۱۱ در سه بخش، منابع و نمایهٔ موضوعی به ترتیب کتاب، همراه با بخش موضوعی و آزمایشگاه مرتبط.</p>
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
          <input type="search" id="glossarySearch" placeholder="جست‌وجو در واژه‌نامه… مثلاً C2، Terraform، Salt، Gophish" aria-label="جست‌وجو در واژه‌نامه" autocomplete="off">
        </label>
        <p class="search-count" data-glossary-count>{fa(len(GLOSSARY))} اصطلاح</p>
        <div class="gloss-grid" data-glossary>{gloss}</div>
        <p class="empty-search" data-glossary-empty hidden>اصطلاحی با این عبارت پیدا نشد.</p>
      </section>

      <section id="checklist" aria-labelledby="checklist-title">
        <div class="section-head reveal">
          <div><div class="eyebrow"><span class="pulse"></span> QUICK REFERENCE / چک‌لیست مهندسی تیم سرخ</div><h2 id="checklist-title">چک‌لیست کوتاه اپراتور</h2></div>
          <p>این چک‌لیست خلاصه‌ای اصیل و آموزشی از مسیر کلی فصل‌های کتاب است؛ نه فهرست جامع و نه جایگزین متن فصل‌ها.</p>
        </div>
        <div class="method-grid">
          <article class="method-card reveal"><span class="method-no">۰۱</span><h3>قواعد درگیری و مجوز</h3><p>دامنه، زمان‌بندی، اهداف ممنوع، روش‌های مجاز و راه ارتباط اضطراری را پیش از هر فعالیتی مکتوب کن. (مقدمه و فصل ۰)</p></article>
          <article class="method-card reveal" style="--d:60ms"><span class="method-no">۰۲</span><h3>ابزار را مثل نرم‌افزار بساز</h3><p>ابزار تهاجمی هم نرم‌افزار است: کتابخانه‌های استاندارد، مدیریت خطا، خوانایی و تست را جدی بگیر و کد را در مخزن نگه دار. (فصل ۰ و ۳)</p></article>
          <article class="method-card reveal" style="--d:120ms"><span class="method-no">۰۳</span><h3>صفحات و سرویس‌های سفارشی</h3><p>برای فیشینگ مجاز، مسیر ارسال فرم، اعتبارسنجی سمت سرور، ذخیره‌سازی امن و پاک‌سازی ورودی را در محیط آزمایشگاهی بررسی کن. (فصل ۱)</p></article>
          <article class="method-card reveal" style="--d:180ms"><span class="method-no">۰۴</span><h3>حمله‌های احراز هویت</h3><p>تفاوت Brute-Force و Password Spraying را بشناس، محدودیت نرخ و قفل حساب را در طراحی تست لحاظ کن و فقط حساب‌های مجاز را هدف بگیر. (فصل ۲)</p></article>
          <article class="method-card reveal"><span class="method-no">۰۵</span><h3>زیرساخت به‌عنوان کد</h3><p>سرور C2، قواعد شبکه و تغییردهنده‌ها را با Terraform و Serverless تکرارپذیر بساز؛ پورت‌های مدیریتی را به شبکهٔ محدود مقید کن. (فصل ۴)</p></article>
          <article class="method-card reveal" style="--d:60ms"><span class="method-no">۰۶</span><h3>جریان شبکه و C2</h3><p>جهت اتصال، NAT، فایروال ورودی و خروجی را در نظر بگیر؛ Reverse Shell را انتخاب کن و پورت‌های خروجی را با قواعد درگیری هماهنگ کن. (فصل ۵)</p></article>
          <article class="method-card reveal" style="--d:120ms"><span class="method-no">۰۷</span><h3>تونل معکوس و مدیریت</h3><p>تونل VPN معکوس، Dropbox و Salt State را به‌عنوان ابزار دسترسی و پایداری بشناس و امن‌سازی Master و کلیدها را فراموش نکن. (فصل‌های ۶ و ۷)</p></article>
          <article class="method-card reveal" style="--d:180ms"><span class="method-no">۰۸</span><h3>سناریوی دنیای واقعی</h3><p>زنجیرهٔ «دسترسی، ماندگاری، اقدام روی هدف» را با Metasploit، Empire و Impacket تمرین کن؛ هر گام را مستند و قابل بازتولید نگه دار. (فصل‌های ۸ و ۹)</p></article>
          <article class="method-card reveal"><span class="method-no">۰۹</span><h3>فیشینگ و تغییردهنده</h3><p>کمپین Gophish را با تغییردهندهٔ Serverless و فیلتر User-Agent و مسیر ترکیب کن و رفتار بازدیدکنندگان را ثبت و تحلیل کن. (فصل ۱۰)</p></article>
          <article class="method-card reveal" style="--d:60ms"><span class="method-no">۱۰</span><h3>عملیات چندنفره و اخلاق</h3><p>دسترسی اپراتورها به teamserver یا Sliver را با کمترین امتیاز مدیریت کن، لاگ بگیر و یافته‌ها را محرمانه و هماهنگ افشا کن. (فصل ۱۱)</p></article>
        </div>
      </section>

      <section id="toolbox" aria-labelledby="toolbox-title">
        <div class="section-head reveal">
          <div><div class="eyebrow"><span class="pulse"></span> TOOLBOX / جعبه‌ابزار</div><h2 id="toolbox-title">ابزارهای پرکاربرد فصل‌ها</h2></div>
          <p>چکیده‌ای از ابزارهایی که در متن کتاب و بخش <a href="translation/resources.html">منابع</a> معرفی شده‌اند.</p>
        </div>
        <div class="resource-grid">
          <article class="resource-card reveal">
            <span class="mini-kicker">WEB &amp; PHISHING / وب و فیشینگ</span>
            <h2>ساخت صفحه و کمپین</h2>
            <ul>
              <li><code>Bootstrap</code> / <code>jQuery</code> — صفحهٔ فرود واکنش‌گرا و تعامل JavaScript</li>
              <li><code>PHP</code> / <code>MySQL</code> — دریافت، پردازش و ذخیره‌سازی اعتبار نمونهٔ آموزشی</li>
              <li><code>wget</code> / <code>goclone</code> — کلون‌کردن صفحه‌های عمومی برای تمرین</li>
              <li><code>EAPHammer</code> — آزمایشگاه Captive Portal و اتصال بی‌سیم مجاز</li>
              <li><code>Gophish</code> — قالب ایمیل، صفحهٔ فرود و مدیریت کمپین فیشینگ</li>
            </ul>
          </article>
          <article class="resource-card reveal" style="--d:70ms">
            <span class="mini-kicker">DEVELOPMENT / توسعهٔ ابزار</span>
            <h2>Go، Python و C2</h2>
            <ul>
              <li><code>Go</code> — کامپایل متقاطع، همزمانی و ساخت Implantهای C2</li>
              <li><code>Python</code> — اسکریپت‌نویسی و پردازش داده</li>
              <li><code>TREVORspray</code> — نمونهٔ متن‌باز پاشش رمز عبور</li>
              <li><code>Sliver C2</code> — چارچوب C2 چندنفره و چندسکویی</li>
              <li><code>Visual Studio Code</code> — ویرایشگر کد و توسعهٔ پروژه‌ها</li>
            </ul>
          </article>
          <article class="resource-card reveal" style="--d:140ms">
            <span class="mini-kicker">INFRASTRUCTURE / زیرساخت</span>
            <h2>ابر و خودکارسازی</h2>
            <ul>
              <li><code>AWS CLI</code> / <code>EC2</code> — مدیریت و اجرای ماشین‌های مجازی ابری</li>
              <li><code>Terraform</code> — ساخت تکرارپذیر سرور، شبکه و قواعد فایروال</li>
              <li><code>Serverless Framework</code> — استقرار API و تغییردهنده روی Lambda</li>
              <li><code>Vagrant</code> — ساخت ماشین‌های مجازی توسعه و شبیه‌سازی Dropbox</li>
              <li><code>PiVPN</code> / <code>OpenVPN</code> — تونل VPN معکوس</li>
              <li><code>Salt Project</code> — مدیریت حالت مطلوب و پیکربندی میزبان‌ها</li>
            </ul>
          </article>
          <article class="resource-card reveal" style="--d:210ms">
            <span class="mini-kicker">OPERATIONS / عملیات و پس از بهره‌برداری</span>
            <h2>Metasploit، Empire و Mimikatz</h2>
            <ul>
              <li><code>Metasploit</code> / <code>Meterpreter</code> — بهره‌برداری، Session و پس از بهره‌برداری</li>
              <li><code>Empire</code> — Listener، Stager و ماژول‌های ماندگاری</li>
              <li><code>Impacket</code> — ابزارهای پروتکل‌های ویندوز و جابه‌جایی داخلی</li>
              <li><code>Mimikatz</code> — استخراج اعتبار در محیط آزمایشگاهی مجاز</li>
              <li><code>Cobalt Strike</code> / <code>Armitage</code> — کار تیمی روی C2 مشترک</li>
            </ul>
          </article>
        </div>
      </section>

      <section class="copyright-card reveal" aria-labelledby="copy-title">
        <div class="mini-kicker">SOURCE &amp; TRANSLATION NOTE / یادداشت منابع و ترجمه</div>
        <h2 id="copy-title">یادداشت منابع، حق نشر و روش ساخت</h2>
        <p><b>کتاب منبع:</b> <span lang="en" dir="ltr">Red Team Engineering: The Art of Building Offensive Tools and Infrastructure</span> نوشتهٔ <span lang="en" dir="ltr">Casey Erdmann</span>، انتشارات <span lang="en" dir="ltr">No Starch Press</span> (۲۰۲۶) است.</p>
        <p><b>وضعیت ترجمه:</b> این ترجمهٔ فارسی با کمک ابزارهای ترجمهٔ ماشینی و ویرایش ساختاری تهیه شده و ویرایش کامل انسانی نشده است. حق نشر اثر اصلی، جلد و مطالب آن از آنِ نویسنده و ناشر است. پوشش ترجمه شامل پیش‌گفتار و مقدمه، فصل ۰ تا ۱۱ در سه بخش، منابع و نمایهٔ موضوعی است.</p>
        <p><b>ساختار سایت:</b> صفحهٔ خانه، فهرست ترجمه، ۱۵ صفحهٔ مطالعه (پیش‌گفتار، فصل ۰ تا ۱۱، منابع و نمایهٔ موضوعی)، هشت آزمایشگاه تعاملی آفلاین، واژه‌نامهٔ {fa(len(GLOSSARY))} اصطلاحی و همین صفحهٔ منابع، همگی با HTML، CSS و جاوااسکریپت خالص و بدون هیچ CDN یا درخواست شبکه‌ای ساخته شده‌اند. جلد کتاب از فایل تصویری ارائه‌شده توسط کاربر نمایش داده می‌شود و صرفاً برای شناسایی کتاب در کتابخانه است. ۸۷ شکل از PDF منبع استخراج و در جای خود قرار داده شده‌اند. قلم‌ها (Oswald، Libre Baskerville، JetBrains Mono و Vazirmatn) به‌صورت محلی در سایت ذخیره شده‌اند.</p>
        <p>آزمایشگاه‌ها شبیه‌سازی آفلاین و ساختگی‌اند؛ هیچ زیرساخت، سرور، کمپین یا کد مخربی در آن‌ها اجرا نمی‌شود و هیچ درخواست شبکه‌ای وجود ندارد. پیشرفت مطالعه در حافظهٔ محلی مرورگر خودت ذخیره می‌شود و هیچ داده‌ای جایی ارسال نمی‌شود.</p>
        <p class="copyright-note">یادآوری اخلاقی: دانش این کتاب فقط برای ارزیابی امنیتی مجاز، آموزش در محیط‌های ایزوله، پژوهش و دفاع است. اجرای هر ابزار یا تکنیک علیه سامانه‌هایی که مالک آن‌ها نیستی یا مجوز کتبی و قانونی نداری غیرقانونی و غیراخلاقی است؛ همیشه قواعد درگیری و قوانین محل خود را رعایت کن.</p>
      </section>
    </div>
    """
    desc = ("منابع، اطلس ۱۵ واحد، واژه‌نامهٔ فارسی، چک‌لیست مهندسی تیم سرخ، جعبه‌ابزار و یادداشت روش ترجمهٔ کتاب "
            "Red Team Engineering نوشتهٔ Casey Erdmann.")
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
