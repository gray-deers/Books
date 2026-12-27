#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static site builder for the Persian companion to 'The Art of Exploit Development'.

Outputs a fully offline, RTL book site under books/art-of-exploit-dev/.
All prose, diagrams and lab logic are original study-companion material.
"""
import html
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import dev_core as C  # noqa: E402
import translation_meta as TM  # noqa: E402

ROOT = HERE.parent
SRC = ROOT / "_src_dev"
OUT = ROOT / "books" / C.BOOK["slug"]

BOOK = C.BOOK
PARTS = C.PARTS
CHAPTERS = C.CHAPTERS
APPENDICES = C.APPENDICES
GLOSSARY = C.GLOSSARY
CH_BY_N = {c["n"]: c for c in CHAPTERS}
PART_BY_N = {p["n"]: p for p in PARTS}

LABS = {
    "chain": dict(n=1, name="سازندهٔ زنجیره", chapter=1,
                  desc="مرحله‌های زنجیرهٔ اکسپلویت را به ترتیب درست بچین و ببین هر primitive چطور حلقهٔ بعدی را ممکن می‌کند.",
                  learn="ترتیب وابستهٔ حلقه‌ها در یک زنجیرهٔ قابل‌اتکا."),
    "stack": dict(n=2, name="شبیه‌ساز قاب پشته", chapter=5,
                  desc="طول ورودی را تغییر بده و ببین کدام بخش از قاب پشته (بافر، قناری، RBP، آدرس بازگشت) بازنویسی می‌شود.",
                  learn="نقش offset و قناری پشته در تشخیص سرریز."),
    "mitigation": dict(n=3, name="ماتریس دفاع‌ها", chapter=13,
                       desc="دفاع‌های مختلف را روشن و خاموش کن و اثرشان را روی مرحله‌های مختلف یک زنجیرهٔ حمله ببین.",
                       learn="اینکه هر دفاع کدام مرحله را سخت یا مسدود می‌کند."),
    "jit": dict(n=4, name="نمایشگر JIT", chapter=21,
                desc="چهار مرحلهٔ شکل‌گیری یک سردرگمی نوع در JIT را گام‌به‌گام ببین و بفهم addrof چگونه ساخته می‌شود.",
                learn="قرارداد گمانه‌زنی و تبدیل یک اشاره‌گر به عدد."),
    "fuzz": dict(n=5, name="فازینگ پوشش‌محور", chapter=29,
                 desc="چرخهٔ جهش، اجرا، اندازه‌گیری پوشش و نگه‌داشتن ورودی‌های جالب را با یک هدف شبیه‌سازی‌شده اجرا کن.",
                 learn="نقش بازخورد پوشش در هدایت فازر."),
    "symbolic": dict(n=6, name="درخت مسیر نمادین", chapter=32,
                     desc="قیدهای مسیر را کم و زیاد کن و ببین solver چگونه ورودی‌ای می‌سازد که از همهٔ شرط‌ها عبور کند.",
                     learn="تبدیل مسیر برنامه به قیدهای منطقی و نقش SMT solver."),
    "patch": dict(n=7, name="مقایسهٔ وصله", chapter=33,
                  desc="دو نسخهٔ پیش و پس از وصله را مقایسه کن، تغییر امنیتی را پیدا کن و محرک باگ را حدس بزن.",
                  learn="استنباط محرک باگ از یک بررسی مرزی کوچک."),
}
LAB_ORDER = ["chain", "stack", "mitigation", "jit", "fuzz", "symbolic", "patch"]

FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def fa(n):
    return str(n).translate(FA_DIGITS)


def fa2(n):
    return ("۰" + fa(n))[-2:]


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
        "chip": '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
    }
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            f'{paths.get(name, "")}</svg>')


def dna_svg(cls="dna-mark"):
    return (f'<svg class="{cls}" viewBox="0 0 32 32" fill="none" aria-hidden="true">'
            '<path d="M10 4c0 6 12 8 12 14s-12 8-12 10M22 4c0 6-12 8-12 14s12 8 12 10" '
            'stroke="currentColor" stroke-width="2.1" stroke-linecap="round"/>'
            '<path d="M11.5 7.5h9M11 24.5h10M15.5 13h1M15.5 19h1" stroke="currentColor" '
            'stroke-width="2" stroke-linecap="round" opacity=".72"/></svg>')


# --------------------------------------------------------------------------
# Inline SVG diagrams (original, generated from chapter data)
# --------------------------------------------------------------------------
SVG_DEFS = (
    '<defs>'
    '<marker id="ar" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
    '<path d="M0 1.2 9 5 0 8.8z" fill="#b3122b"/></marker>'
    '<marker id="ar-ink" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
    '<path d="M0 1.2 9 5 0 8.8z" fill="#171412"/></marker>'
    '<linearGradient id="g-crimson" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0" stop-color="#c1122f"/><stop offset="1" stop-color="#7d0d20"/></linearGradient>'
    '</defs>'
)


def wrap_lines(text, max_chars, max_lines=2):
    words = str(text).split()
    lines, cur = [], ""
    for w in words:
        cand = (cur + " " + w).strip()
        if len(cand) <= max_chars or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip() + "…"
    return lines


def svg_label(cx, cy, lines, fill="#171412", size=13.5, weight=700):
    lh = size + 4
    start = cy - (len(lines) - 1) * lh / 2 + size * 0.35
    out = []
    for i, ln in enumerate(lines):
        out.append(f'<text x="{cx:.1f}" y="{start + i * lh:.1f}" text-anchor="middle" '
                   f'font-size="{size}" font-weight="{weight}" fill="{fill}">{e(ln)}</text>')
    return "".join(out)


def svg_node(x, y, w, h, lines, fill="#fffdf8", stroke="#2a211c", color="#171412",
             badge=None, idx=0, rx=12, dashed=False, sw=1.6):
    dash = ' stroke-dasharray="6 5"' if dashed else ""
    parts = [
        f'<g class="d-node" style="--i:{idx}">',
        f'<rect x="{x + 4:.1f}" y="{y + 5:.1f}" width="{w:.1f}" height="{h}" rx="{rx}" fill="#e7d6c7" opacity=".75"/>',
        f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{dash}/>',
    ]
    if badge is not None:
        parts.append(f'<circle cx="{x + w - 17:.1f}" cy="{y + 15:.1f}" r="10.5" fill="rgba(255,255,255,.16)" stroke="{color}" stroke-opacity=".35"/>')
        parts.append(f'<text x="{x + w - 17:.1f}" y="{y + 19:.1f}" text-anchor="middle" font-size="10.5" font-weight="800" fill="{color}">{e(badge)}</text>')
    parts.append(svg_label(x + w / 2, y + h / 2 + (2 if badge is None else 4), lines, fill=color))
    parts.append("</g>")
    return "".join(parts)


def diagram_chain(items, title):
    n = len(items)
    W, pad, gap, y, bh = 920, 12, 24, 44, 74
    bw = (W - 2 * pad - (n - 1) * gap) / n
    out = [f'<svg viewBox="0 0 {W} 164" role="img" aria-label="{e(title)}" xmlns="http://www.w3.org/2000/svg">', SVG_DEFS]
    for i, it in enumerate(items):
        x = W - pad - bw - i * (bw + gap)
        if i == 0:
            fill, stroke, color = "#b3122b", "#7d0d20", "#fffaf4"
        elif i == n - 1:
            fill, stroke, color = "#171412", "#171412", "#fffaf4"
        else:
            fill, stroke, color = "#fffdf8", "#3a2c25", "#171412"
        lines = wrap_lines(it, 17 if n >= 5 else 21, 2)
        out.append(svg_node(x, y, bw, bh, lines, fill=fill, stroke=stroke, color=color, badge=fa(i + 1), idx=i))
        if i < n - 1:
            x0 = x - 4
            x1 = x - gap + 6
            out.append(f'<path class="d-edge" d="M{x0:.1f} {y + bh / 2} H{x1:.1f}" stroke="#b3122b" stroke-width="2.2" fill="none" marker-end="url(#ar)"/>')
    out.append("</svg>")
    return "".join(out)


def diagram_pipeline(items, title):
    n = len(items)
    W, pad, gap, y, bh = 920, 12, 30, 40, 78
    bw = (W - 2 * pad - (n - 1) * gap) / n
    out = [f'<svg viewBox="0 0 {W} 164" role="img" aria-label="{e(title)}" xmlns="http://www.w3.org/2000/svg">', SVG_DEFS]
    for i, it in enumerate(items):
        x = W - pad - bw - i * (bw + gap)
        fill = ["#b3122b", "#fffdf8", "#fffdf8", "#f3e6da", "#171412"][min(i, 4)] if n >= 5 else ["#b3122b", "#fffdf8", "#f3e6da", "#171412"][min(i, 3)]
        color = "#fffaf4" if fill in ("#b3122b", "#171412") else "#171412"
        stroke = "#7d0d20" if fill == "#b3122b" else ("#171412" if fill == "#171412" else "#3a2c25")
        lines = wrap_lines(it, 18 if n >= 5 else 22, 2)
        # small top tab to distinguish pipeline from plain chain
        out.append(f'<g class="d-node" style="--i:{i}">')
        out.append(f'<rect x="{x + 4:.1f}" y="{y + 6:.1f}" width="{bw:.1f}" height="{bh}" rx="10" fill="#e7d6c7" opacity=".75"/>')
        out.append(f'<rect x="{x:.1f}" y="{y}" width="{bw:.1f}" height="{bh}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>')
        out.append(f'<rect x="{x + bw / 2 - 22:.1f}" y="{y - 9}" width="44" height="18" rx="9" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>')
        out.append(f'<text x="{x + bw / 2:.1f}" y="{y + 4.2}" text-anchor="middle" font-size="10.5" font-weight="800" fill="{color}">{e(fa(i + 1))}</text>')
        out.append(svg_label(x + bw / 2, y + bh / 2 + 6, lines, fill=color))
        out.append("</g>")
        if i < n - 1:
            x0 = x - 5
            x1 = x - gap + 7
            out.append(f'<path class="d-edge" d="M{x0:.1f} {y + bh / 2} H{x1:.1f}" stroke="#171412" stroke-width="2" stroke-dasharray="1 0" fill="none" marker-end="url(#ar-ink)"/>')
    out.append("</svg>")
    return "".join(out)


def diagram_layers(items, title):
    n = len(items)
    W, H = 920, 24 + n * 52
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{e(title)}" xmlns="http://www.w3.org/2000/svg">', SVG_DEFS]
    fills = ["#f1e4d6", "#e3c3b8", "#cf8b8f", "#b13a4d", "#7d0d20", "#171412"]
    for i, it in enumerate(items):
        y = 12 + (n - 1 - i) * 52
        bw = 812 - i * 30
        x = (W - bw) / 2
        fill = fills[min(len(fills) - 1, round(i * (len(fills) - 1) / max(1, n - 1)))] if n > 1 else fills[2]
        color = "#fffaf4" if fill in ("#b13a4d", "#7d0d20", "#171412") else "#171412"
        out.append(f'<g class="d-node" style="--i:{n - 1 - i}">')
        out.append(f'<rect x="{x + 4:.1f}" y="{y + 5}" width="{bw:.1f}" height="42" rx="11" fill="#e7d6c7" opacity=".75"/>')
        out.append(f'<rect x="{x:.1f}" y="{y}" width="{bw:.1f}" height="42" rx="11" fill="{fill}" stroke="#3a2c25" stroke-width="1.3" stroke-opacity=".7"/>')
        out.append(f'<circle cx="{x + bw - 22:.1f}" cy="{y + 21}" r="11" fill="rgba(255,255,255,.18)" stroke="{color}" stroke-opacity=".35"/>')
        out.append(f'<text x="{x + bw - 22:.1f}" y="{y + 25}" text-anchor="middle" font-size="10.5" font-weight="800" fill="{color}">{e(fa(i + 1))}</text>')
        lines = wrap_lines(it, 44, 1)
        out.append(svg_label(x + bw / 2 - 10, y + 22, lines, fill=color, size=14))
        out.append("</g>")
    out.append("</svg>")
    return "".join(out)


def diagram_compare(payload, title):
    left, right = payload["left"], payload["right"]
    rows = max(len(left[1]), len(right[1]))
    W, H = 920, 78 + rows * 44 + 14
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{e(title)}" xmlns="http://www.w3.org/2000/svg">', SVG_DEFS]
    for k, (side, x, accent) in enumerate([(left, 20, "#b3122b"), (right, 470, "#171412")]):
        name, bullets = side
        out.append(f'<g class="d-node" style="--i:{k}">')
        out.append(f'<rect x="{x + 5}" y="13" width="430" height="{H - 26}" rx="16" fill="#e7d6c7" opacity=".75"/>')
        out.append(f'<rect x="{x}" y="8" width="430" height="{H - 26}" rx="16" fill="#fffdf8" stroke="#3a2c25" stroke-width="1.5"/>')
        out.append(f'<path d="M{x + 16} 8h398a16 16 0 0 1 16 16v30H{x}v-30a16 16 0 0 1 16-16Z" fill="{accent}"/>')
        out.append(f'<text x="{x + 404}" y="39" text-anchor="end" font-size="15" font-weight="800" fill="#fffaf4">{e(name)}</text>')
        for j, b in enumerate(bullets):
            yy = 84 + j * 44
            out.append(f'<circle cx="{x + 400}" cy="{yy - 5}" r="4.5" fill="{accent}"/>')
            lines = wrap_lines(b, 46, 1)
            out.append(f'<text x="{x + 386}" y="{yy}" text-anchor="end" font-size="13.2" font-weight="600" fill="#2a211c">{e(lines[0])}</text>')
        out.append("</g>")
    out.append("</svg>")
    return "".join(out)


def diagram_cycle(items, title):
    n = len(items)
    W, H = 920, 256
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{e(title)}" xmlns="http://www.w3.org/2000/svg">', SVG_DEFS]
    if n == 4:
        pos = [(640, 46), (280, 46), (280, 190), (640, 190)]
    else:
        import math
        pos = [(460 + 310 * math.cos(-math.pi / 2 + i * 2 * math.pi / n),
                122 + 86 * math.sin(-math.pi / 2 + i * 2 * math.pi / n)) for i in range(n)]
    bw, bh = 250, 58
    for i, it in enumerate(items):
        cx, cy = pos[i]
        x, y = cx - bw / 2, cy - bh / 2
        fill = "#b3122b" if i == 0 else ("#171412" if i == n - 1 else "#fffdf8")
        color = "#fffaf4" if fill in ("#b3122b", "#171412") else "#171412"
        stroke = "#7d0d20" if i == 0 else ("#171412" if i == n - 1 else "#3a2c25")
        lines = wrap_lines(it, 26, 2)
        out.append(svg_node(x, y, bw, bh, lines, fill=fill, stroke=stroke, color=color, badge=fa(i + 1), idx=i))
    if n == 4:
        edges = [
            "M640 20 H300", "M150 58 V176", "M280 232 H620", "M770 190 V64",
        ]
        for d in edges:
            out.append(f'<path class="d-edge" d="{d}" stroke="#b3122b" stroke-width="2.4" fill="none" marker-end="url(#ar)" opacity=".9"/>')
    out.append("</svg>")
    return "".join(out)


def diagram_tree(items, title):
    n = len(items)
    W = 920
    step = 66
    H = 20 + n * step
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{e(title)}" xmlns="http://www.w3.org/2000/svg">', SVG_DEFS]
    main_x, main_w = 500, 350
    side_x, side_w = 130, 250
    for i, it in enumerate(items):
        y = 14 + i * step
        is_root = i == 0
        is_leaf = i == n - 1
        if is_leaf:
            fill, color, stroke = "#b3122b", "#fffaf4", "#7d0d20"
        elif is_root:
            fill, color, stroke = "#171412", "#fffaf4", "#171412"
        else:
            fill, color, stroke = "#fffdf8", "#171412", "#3a2c25"
        lines = wrap_lines(it, 38, 1)
        out.append(svg_node(main_x, y, main_w, 44, lines, fill=fill, stroke=stroke, color=color, badge=fa(i + 1) if not is_leaf else "✓", idx=i))
        if 0 < i < n - 1:
            # alternative (unsatisfied) branch
            out.append(f'<g class="d-node" style="--i:{i}">')
            out.append(f'<rect x="{side_x + 4}" y="{y + 5}" width="{side_w}" height="44" rx="11" fill="#e7d6c7" opacity=".6"/>')
            out.append(f'<rect x="{side_x}" y="{y}" width="{side_w}" height="44" rx="11" fill="#f4ece2" stroke="#9c887a" stroke-width="1.4" stroke-dasharray="6 5"/>')
            out.append(f'<text x="{side_x + side_w / 2}" y="{y + 27}" text-anchor="middle" font-size="13" font-weight="600" fill="#6d5b50">شاخهٔ جایگزین (قید نقض شد)</text>')
            out.append("</g>")
            out.append(f'<path class="d-edge" d="M{main_x - 4} {y + 22} H{side_x + side_w + 6}" stroke="#9c887a" stroke-width="1.8" stroke-dasharray="5 4" fill="none" marker-end="url(#ar-ink)" opacity=".65"/>')
        if i < n - 1:
            out.append(f'<path class="d-edge" d="M{main_x + main_w / 2} {y + 46} V{y + step - 4}" stroke="#b3122b" stroke-width="2.2" fill="none" marker-end="url(#ar)"/>')
    out.append("</svg>")
    return "".join(out)


def diagram_svg(kind, payload, title):
    if kind == "chain":
        return diagram_chain(payload, title)
    if kind == "pipeline":
        return diagram_pipeline(payload, title)
    if kind == "layers":
        return diagram_layers(payload, title)
    if kind == "compare":
        return diagram_compare(payload, title)
    if kind == "cycle":
        return diagram_cycle(payload, title)
    if kind == "tree":
        return diagram_tree(payload, title)
    return ""


def diagram_block(diagram):
    kind, title, payload = diagram
    return (f'<figure class="diagram-card reveal">'
            f'<div class="diagram-head"><span class="diagram-kind">{icon("chip", "ico")} نمودار مفهومی</span>'
            f'<figcaption>{e(title)}</figcaption></div>'
            f'<div class="diagram-scroll">{diagram_svg(kind, payload, title)}</div>'
            f'</figure>')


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
           + nav_link("resources", root + "resources.html", "منابع و ضمائم"))
    full_title = f"{title} — {BOOK['title_fa']}" if title else BOOK["title_fa"]
    return f"""<!DOCTYPE html>
<html lang="fa" dir="rtl" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(full_title)}</title>
  <meta name="description" content="{e(desc)}">
  <meta name="author" content="gray-deer">
  <meta name="theme-color" content="#f4eee4">
  <meta property="og:title" content="{e(full_title)}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:type" content="website">
  <link rel="icon" href="{root}assets/img/favicon.svg" type="image/svg+xml">
  <link rel="preload" href="{root}assets/fonts/Vazirmatn.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{root}assets/css/style.css">
  <script>document.documentElement.classList.add("js");try{{var t=localStorage.getItem("dev-theme");if(t==="dark"||t==="light")document.documentElement.dataset.theme=t;}}catch(err){{}}</script>
</head>
<body class="{body_class}">
  <a class="skip-link" href="#main">پرش به محتوای اصلی</a>
  <div class="paper-bg" aria-hidden="true"></div>
  <div class="read-progress" aria-hidden="true"><i id="readBar"></i></div>

  <header class="site-head" id="siteHead">
    <div class="container head-inner">
      <a class="brand" href="{root}index.html" aria-label="{e(BOOK['title_fa'])} — خانهٔ کتاب">
        <span class="brand-mark">{dna_svg("dna-mark")}</span>
        <span class="brand-text">
          <b>{e(BOOK['title_fa'])}</b>
          <small lang="en" dir="ltr">EXPLOIT DEV · TRANSLATION &amp; GUIDE</small>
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
          <span class="brand-mark">{dna_svg("dna-mark")}</span>
          <span class="brand-text"><b>{e(BOOK['title_fa'])}</b><small lang="en" dir="ltr">TRANSLATION &amp; STUDY GUIDE</small></span>
        </a>
        <p>ترجمهٔ کامل فارسی و راهنمای مطالعهٔ کتاب <span lang="en" dir="ltr">The Art of Exploit Development, 2nd Edition</span> نوشتهٔ <span lang="en" dir="ltr">Ayukotsu Tenryoku Kazama</span>. ترجمه به پاس اجازهٔ صریح نویسنده برای کپی و ترجمه با ذکر نام او منتشر می‌شود. راهنما، نمودارها و آزمایشگاه‌ها اصیل، آفلاین و صرفاً آموزشی‌اند.</p>
      </div>
      <div class="foot-col">
        <h3>مسیرهای کتاب</h3>
        <a href="{root}index.html">خانهٔ کتاب</a>
        <a href="{root}translation/index.html">ترجمهٔ کامل کتاب</a>
        <a href="{root}index.html#roadmap">نقشهٔ راه ۷ بخش</a>
        <a href="{root}labs.html">۷ آزمایشگاه تعاملی</a>
        <a href="{root}resources.html">منابع، واژه‌نامه و ضمائم</a>
      </div>
      <div class="foot-col">
        <h3>یادآوری</h3>
        <p class="foot-note">ترجمهٔ کامل فارسی با ذکر نام نویسندهٔ کتاب، <span lang="en" dir="ltr">Ayukotsu Tenryoku Kazama</span>، و بر پایهٔ اجازهٔ صریح او در صفحهٔ دوم کتاب منتشر می‌شود؛ حق نشر اثر اصلی از آنِ نویسنده است. آزمایشگاه‌ها شبیه‌سازی سمت مرورگر و بدون هیچ هدف واقعی‌اند.</p>
        <a class="foot-lib" href="{lib}">{icon("book", "ico")} کتابخانهٔ gray-deer</a>
      </div>
    </div>
    <div class="container foot-bottom">
      <span>© ۲۰۲۶ gray-deer · ترجمهٔ فارسی با اجازهٔ نویسنده · یادگیری مسئولانه</span>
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
def helix_html():
    out = ['<div class="helix" aria-hidden="true">']
    rungs = 9
    for i in range(rungs):
        y = i * 46
        ang = i * 40
        color = "#b3122b" if i % 2 == 0 else "#171412"
        color2 = "#171412" if i % 2 == 0 else "#b3122b"
        out.append(f'<span class="rung" style="--y:{y}px;--a:{ang}deg;--c1:{color};--c2:{color2}"></span>')
        out.append(f'<span class="bead b1" style="--y:{y}px;--a:{ang}deg;--c:{color}"></span>')
        out.append(f'<span class="bead b2" style="--y:{y}px;--a:{ang}deg;--c:{color2}"></span>')
    out.append('</div>')
    return "".join(out)


def render_home():
    avail = TM.available()
    part_html = []
    for p in PARTS:
        chs = [c for c in CHAPTERS if c["part"] == p["n"]]
        cards = []
        for c in chs:
            lab = LABS.get(c["lab"])
            lab_badge = f'<span class="ch-lab">{icon("flask", "ico")} آزمایشگاه</span>' if lab else ""
            unit = f"{c['n']:02d}"
            translated = unit in avail
            href = f"translation/{unit}.html" if translated else f"chapters/{unit}.html"
            trans_badge = ('<span class="ch-trans">ترجمهٔ کامل</span>' if translated
                           else '<span class="ch-trans ch-trans-soon">راهنمای مطالعه</span>')
            search = " ".join([c["fa"], c["en"], c["tagline"], " ".join(c["concepts"]), p["fa"], p["en"]]).lower()
            cards.append(
                f'<a class="ch-card reveal" href="{href}" '
                f'data-chapter="{c["n"]}" data-search="{e(search)}" data-has-lab="{1 if lab else 0}" style="--d:{len(cards) * 40}ms">'
                f'<span class="ch-no">{fa2(c["n"])}</span>' 
                f'<div class="ch-body"><h3>{e(c["fa"])}</h3>'
                f'<p class="ch-en" lang="en" dir="ltr">{e(c["en"])}</p>'
                f'<p class="ch-tag">{e(c["tagline"])}</p></div>'
                f'<div class="ch-meta">{trans_badge}{lab_badge}<span class="ch-state">خوانده‌شده</span></div>'
                f'</a>')
        part_html.append(
            f'<section class="part-block" data-part="{p["n"]}" aria-labelledby="part-{p["n"]}">'
            f'<header class="part-head reveal">'
            f'<span class="part-no">بخش {fa2(p["n"])}</span>'
            f'<div class="part-title"><h2 id="part-{p["n"]}">{e(p["fa"])}</h2>'
            f'<p class="part-en" lang="en" dir="ltr">{e(p["en"])}</p></div>'
            f'<p class="part-desc">{e(p["desc"])}</p>'
            f'</header>'
            f'<div class="chapter-grid">{"".join(cards)}</div>'
            f'</section>')
    # fix chapter number badge text (two Persian digits)
    body = f"""
    <!-- HERO -->
    <section class="hero">
      <div class="container hero-grid">
        <div class="hero-copy">
          <div class="eyebrow"><span class="pulse"></span> PERSIAN TRANSLATION + STUDY GUIDE<span class="eyebrow-more"> · 2ND EDITION · 7 PARTS / 34 CHAPTERS</span></div>
          <h1>هنر توسعهٔ <span class="grad">اکسپلویت</span></h1>
          <p class="hero-en" lang="en" dir="ltr">{e(BOOK['title_en'])} — {e(BOOK['edition_en'])}</p>
          <p class="hero-sub-en" lang="en" dir="ltr">{e(BOOK['subtitle_en'])}</p>
          <p class="hero-lead">ترجمهٔ کامل فارسی کتاب، از خرابی حافظه تا فرار از جعبهٔ شنی، مرورگر و هسته — به پاس اجازهٔ صریح نویسنده برای کپی و ترجمه با ذکر نام او. در کنار ترجمه، راهنمای مطالعهٔ اصیل، نمودارهای مفهومی، آزمون‌های کوتاه و هفت آزمایشگاه تعاملی مرورگری نیز در دسترس است تا هر فصل را عمیق‌تر تمرین کنی.</p>
          <p class="hero-author">نویسندهٔ کتاب: <b lang="en" dir="ltr">{e(BOOK['author_en'])}</b> <span>·</span> <span>ترجمهٔ کامل فارسی با ذکر نام نویسنده + راهنمای مطالعه</span></p>
          <div class="hero-cta">
            <a class="btn btn-crimson" href="translation/01.html">شروع ترجمه از فصل ۰۱ {icon("arrow", "ico")}</a>
            <a class="btn btn-ink js-continue" href="translation/01.html">ادامهٔ مطالعه</a>
            <a class="btn btn-ghost" href="translation/index.html">{icon("book", "ico")} پیشگفتار و فهرست ترجمه</a>
            <a class="btn btn-ghost" href="labs.html">{icon("flask", "ico")} آزمایشگاه‌های تعاملی</a>
          </div>
          <dl class="hero-stats">
            <div><dt>PARTS</dt><dd><b>۷</b><span>بخش</span></dd></div>
            <div><dt>CHAPTERS</dt><dd><b>۳۴</b><span>فصل</span></dd></div>
            <div><dt>LABS</dt><dd><b>۷</b><span>آزمایشگاه</span></dd></div>
            <div><dt>APPENDICES</dt><dd><b>۵</b><span>پیوست</span></dd></div>
          </dl>
        </div>

        <div class="hero-art" aria-label="جلد کتاب و نماد مارپیچ DNA">
          <div class="art-orbit orbit-a" aria-hidden="true"></div>
          <div class="art-orbit orbit-b" aria-hidden="true"></div>
          <div class="helix-wrap" aria-hidden="true">{helix_html()}</div>
          <div class="cover3d" data-tilt>
            <div class="cover3d-inner">
              <img src="assets/img/book-cover.jpg" alt="جلد کتاب The Art of Exploit Development, 2nd Edition نوشتهٔ Ayukotsu Tenryoku Kazama" width="749" height="1123">
              <span class="cover-edge" aria-hidden="true"></span>
            </div>
            <span class="float-tag tag-1">۷ بخش · ۳۴ فصل</span>
            <span class="float-tag tag-2">از پشته تا هسته</span>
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
          <p class="progress-num"><b data-progress-count>۰</b><span>از ۳۴ فصل</span></p>
        </div>
        <div class="progress-track" role="progressbar" aria-label="پیشرفت مطالعه" aria-valuemin="0" aria-valuemax="34" aria-valuenow="0" data-progress-track><i data-progress-bar></i></div>
        <p class="progress-hint" data-progress-hint>هنوز فصلی را علامت نزده‌ای؛ از فصل ۰۱ شروع کن و هر فصل را که تمام کردی علامت بزن.</p>
      </div>
      <aside class="safety-card reveal" style="--d:80ms">
        <span class="mini-kicker">TRANSLATION &amp; PERMISSION / یادآوری</span>
        <h2>ترجمهٔ کامل، با اجازهٔ نویسنده</h2>
        <p>متن کامل کتاب به فارسی ترجمه شده و با ذکر نام <b lang="en" dir="ltr">{e(BOOK['author_en'])}</b> منتشر می‌شود؛ نویسنده در صفحهٔ دوم کتاب کپی، ترجمه و استفاده از محتوا را «به شرط ذکر نام نویسنده» مجاز اعلام کرده است. راهنمای مطالعه، نمودارها و آزمایشگاه‌های تعاملی اصیل و مکمل ترجمه‌اند. آزمایشگاه‌ها شبیه‌سازی سمت مرورگر و بدون هیچ هدف واقعی‌اند.</p>
      </aside>
    </section>

    <!-- ROADMAP -->
    <section class="roadmap" id="roadmap">
      <div class="container">
        <div class="section-head reveal">
          <div>
            <div class="eyebrow"><span class="pulse"></span> ROADMAP / نقشهٔ راه</div>
            <h2>۷ بخش، ۳۴ فصل، یک مسیر پیوسته</h2>
          </div>
          <p>روی هر فصل کلیک کن تا وارد شوی. فصل‌هایی که ترجمهٔ کاملشان آماده است مستقیم به متن فارسی باز می‌شوند؛ برای فصل‌های در حال ترجمه، فعلاً راهنمای مطالعه در دسترس است. فصل‌های دارای آزمایشگاه با نشان قرمز مشخص شده‌اند و پیشرفت مطالعه در همین مرورگر ذخیره می‌شود.</p>
        </div>

        <div class="toolbar reveal">
          <label class="search-box">
            {icon("search", "ico")}
            <input type="search" id="chapterSearch" placeholder="جست‌وجو در عنوان، موضوع یا کلیدواژه‌ها…" aria-label="جست‌وجو در فصل‌ها" autocomplete="off">
          </label>
          <div class="filters" role="group" aria-label="پالایش فصل‌ها">
            <button type="button" class="filter-chip active" data-filter="all">همه</button>
            <button type="button" class="filter-chip" data-filter="lab">دارای آزمایشگاه</button>
            <button type="button" class="filter-chip" data-filter="unread">خوانده‌نشده</button>
            <button type="button" class="filter-chip" data-filter="read">خوانده‌شده</button>
          </div>
          <span class="search-count" data-search-count>۳۴ فصل</span>
        </div>
        <p class="empty-search" data-empty-search hidden>فصلی با این مشخصات پیدا نشد. عبارت دیگری امتحان کن یا پالایش را روی «همه» بگذار.</p>

        <div class="parts" data-parts>
          {''.join(part_html)}
        </div>
      </div>
    </section>

    <!-- HOW TO READ -->
    <section class="container method-section">
      <div class="section-head reveal">
        <div>
          <div class="eyebrow"><span class="pulse"></span> METHOD / روش مطالعه</div>
          <h2>چطور از این راهنما بیشترین استفاده را ببریم؟</h2>
        </div>
      </div>
      <div class="method-grid">
        <article class="method-card reveal"><span class="method-no">۰۱</span><h3>ترجمهٔ کامل را بخوان</h3><p>هر فصل را از متن فارسی ترجمه بخوان، کدها و شکل‌ها را دنبال کن و فصل را به‌عنوان خوانده‌شده علامت بزن.</p></article>
        <article class="method-card reveal" style="--d:70ms"><span class="method-no">۰۲</span><h3>با راهنمای مطالعه مرور کن</h3><p>پس از هر فصل، راهنمای مطالعهٔ اصیل همان فصل را بخوان: خلاصهٔ مفهومی، نمودار، کلیدواژه‌ها، سه برداشت کلیدی و آزمون کوتاه.</p></article>
        <article class="method-card reveal" style="--d:140ms"><span class="method-no">۰۳</span><h3>در آزمایشگاه تمرین کن</h3><p>هفت آزمایشگاه تعاملی، مفاهیم سخت مثل قناری پشته، JIT و اجرای نمادین را به‌صورت دیداری و بی‌خطر تمرین می‌دهند.</p></article>
        <article class="method-card reveal" style="--d:210ms"><span class="method-no">۰۴</span><h3>مسئولانه به کار ببر</h3><p>همهٔ تمرین‌های عملی را در محیط مجازی و روی هدف‌های مجاز انجام بده و اصول افشای هماهنگ را رعایت کن.</p></article>
      </div>
    </section>

    <!-- CTA -->
    <section class="container cta-band">
      <div class="cta-panel reveal">
        <div>
          <span class="mini-kicker">READY / آماده‌ای؟</span>
          <h2>از فصل ۰۱ شروع کن: ذهنیت توسعه‌دهندهٔ اکسپلویت</h2>
          <p>ترجمهٔ کامل فصل ۰۱ را بخوان؛ با «ماشین عجیب»، جایگاه primitiveها و تفاوت کرش با اکسپلویت آشنا شو، سپس سراغ راهنمای مطالعه و آزمایشگاه سازندهٔ زنجیره برو.</p>
        </div>
        <div class="cta-actions">
          <a class="btn btn-crimson" href="translation/01.html">شروع ترجمه {icon("arrow", "ico")}</a>
          <a class="btn btn-ghost" href="translation/index.html#toc">فهرست کامل ترجمه</a>
        </div>
      </div>
    </section>
    <script type="application/json" id="translatedUnits">{json.dumps(sorted(avail))}</script>
    """
    return shell("", "", "ترجمهٔ کامل فارسی و راهنمای مطالعهٔ کتاب The Art of Exploit Development, 2nd Edition نوشتهٔ Ayukotsu Tenryoku Kazama (با اجازهٔ صریح نویسنده و ذکر نام او)؛ ۷ بخش، ۳۴ فصل، ۵ پیوست، ۷ آزمایشگاه تعاملی و منابع فارسی.", body, active="home", body_class="page-home")


# --------------------------------------------------------------------------
# Chapter / appendix shared pieces
# --------------------------------------------------------------------------
def sidebar_html(root, current_n=None, current_app=None):
    if current_app is not None:
        items = []
        for a in APPENDICES:
            cls = ' class="current"' if a["letter"] == current_app else ""
            items.append(f'<a href="{root}appendix-{a["letter"].lower()}.html"{cls}><span class="side-no">{a["letter"]}</span><span>{e(a["fa"])}</span></a>')
        return (f'<aside class="chapter-side"><details class="side-details" open>'
                f'<summary><span>ضمائم کتاب</span><span class="side-count">۵ پیوست</span></summary>'
                f'<p class="side-label">پیوست‌ها</p><nav class="side-nav">{"".join(items)}</nav>'
                f'<p class="side-label">بازگشت</p><nav class="side-nav">'
                f'<a href="{root}chapters/34.html"><span class="side-no">۳۴</span><span>فصل ۳۴: زنجیرهٔ کامل</span></a>'
                f'<a href="{root}resources.html"><span class="side-no">§</span><span>منابع و واژه‌نامه</span></a>'
                f'</nav></details></aside>')
    blocks = []
    for p in PARTS:
        chs = [c for c in CHAPTERS if c["part"] == p["n"]]
        links = []
        for c in chs:
            cls = ' class="current" aria-current="page"' if c["n"] == current_n else ""
            links.append(f'<a href="{root}chapters/{c["n"]:02d}.html"{cls}><span class="side-no">{fa2(c["n"])}</span><span>{e(c["fa"])}</span></a>')
        blocks.append(f'<p class="side-label">بخش {fa2(p["n"])} · {e(p["fa"])}</p><nav class="side-nav">{"".join(links)}</nav>')
    return (f'<aside class="chapter-side"><details class="side-details" open>'
            f'<summary><span>فهرست فصل‌ها</span><span class="side-count">۳۴ فصل</span></summary>'
            f'{"".join(blocks)}</details></aside>')


def quiz_html(q, ref_id):
    question, options, correct, explain = q
    opts = []
    for i, o in enumerate(options):
        opts.append(f'<button type="button" class="quiz-opt" data-correct="{1 if i == correct else 0}">'
                    f'<span class="opt-mark">{fa(i + 1)}</span><span class="opt-text">{e(o)}</span></button>')
    return (f'<div class="quiz reveal" data-quiz="{e(ref_id)}">'
            f'<div class="quiz-head"><span class="quiz-badge">آزمون کوتاه</span><span class="quiz-status" data-quiz-status>یک گزینه را انتخاب کن</span></div>'
            f'<p class="quiz-q">{e(question)}</p>'
            f'<div class="quiz-options">{"".join(opts)}</div>'
            f'<p class="quiz-explain" data-quiz-explain hidden><b>توضیح:</b> {e(explain)}</p>'
            f'<button type="button" class="quiz-retry" data-quiz-retry hidden>تلاش دوباره</button>'
            f'</div>')


def read_minutes(ch):
    words = len(ch["lead"].split()) + sum(len(p.split()) for _, p in ch["sections"])
    return max(3, round(words / 150))


# --------------------------------------------------------------------------
# Chapter pages
# --------------------------------------------------------------------------
def render_chapter(c):
    n = c["n"]
    p = PART_BY_N[c["part"]]
    lab = LABS.get(c["lab"])
    toc = "".join(f'<li><a href="#sec-{i + 1}">{e(h)}</a></li>' for i, (h, _) in enumerate(c["sections"]))
    sections = []
    for i, (h, para) in enumerate(c["sections"]):
        sections.append(f'<section class="article-sec reveal" id="sec-{i + 1}">'
                        f'<h2><span class="sec-no">{fa2(i + 1)}</span>{e(h)}</h2><p>{e(para)}</p></section>')
    concepts = "".join(f'<span>{e(k)}</span>' for k in c["concepts"])
    takeaways = "".join(f'<li>{icon("check", "ico")}<span>{e(t)}</span></li>' for t in c["takeaways"])
    lab_box = ""
    if lab:
        lab_box = (f'<aside class="lab-callout reveal"><div class="lab-callout-icon">{icon("flask", "ico")}</div>'
                   f'<div><span class="mini-kicker">LAB / آزمایشگاه تعاملی</span>'
                   f'<h2>{e(lab["name"])}</h2><p>{e(lab["desc"])}</p>'
                   f'<a class="btn btn-crimson btn-sm" href="../labs.html#lab-{c["lab"]}">رفتن به آزمایشگاه {icon("arrow", "ico")}</a></div></aside>')
    translated = TM.chapter_available(n)
    trans_btn = (f'<a class="btn btn-crimson" href="../translation/{n:02d}.html">{icon("book", "ico")} متن کامل ترجمه</a>'
                 if translated else "")
    trans_note = (f'<aside class="translation-link-card reveal"><span class="mini-kicker">FULL TRANSLATION / ترجمهٔ کامل</span>'
                  f'<h2>متن کامل فارسی این فصل</h2>'
                  f'<p>ترجمهٔ کامل فصل {fa2(n)} با ذکر نام نویسندهٔ کتاب در بخش ترجمه در دسترس است.</p>'
                  f'<a class="btn btn-crimson btn-sm" href="../translation/{n:02d}.html">خواندن ترجمهٔ کامل {icon("arrow", "ico")}</a></aside>'
                  if translated else "")
    lab_btn_cls = "btn btn-ghost" if translated else "btn btn-crimson"
    # prev / next
    if n == 1:
        prev = ("../index.html", "خانهٔ کتاب", "نقشهٔ راه ۷ بخش")
    else:
        prev_c = CH_BY_N[n - 1]
        prev = (f'{n - 1:02d}.html', f'فصل {fa2(n - 1)} · {prev_c["fa"]}', prev_c["en"])
    if n == 34:
        nxt = ("../appendix-a.html", "پیوست A · آزمایشگاه همراه", "Companion Lab")
    else:
        nxt_c = CH_BY_N[n + 1]
        nxt = (f'{n + 1:02d}.html', f'فصل {fa2(n + 1)} · {nxt_c["fa"]}', nxt_c["en"])
    pager = (f'<nav class="pager reveal" aria-label="فصل قبلی و بعدی">'
             f'<a class="pager-link pager-prev" href="{prev[0]}"><span class="pager-dir">{icon("back", "ico")} قبلی</span><b>{e(prev[1])}</b><small lang="en" dir="ltr">{e(prev[2])}</small></a>'
             f'<a class="pager-link pager-next" href="{nxt[0]}"><span class="pager-dir">بعدی {icon("arrow", "ico")}</span><b>{e(nxt[1])}</b><small lang="en" dir="ltr">{e(nxt[2])}</small></a>'
             f'</nav>')

    body = f"""
    <div class="container chapter-layout">
      {sidebar_html("../", current_n=n)}
      <article class="chapter" data-chapter="{n}" data-chapter-title="{e(c['fa'])}">
        <nav class="crumbs" aria-label="مسیر صفحه">
          <a href="../index.html">خانهٔ کتاب</a><span>/</span>
          <a href="../index.html#part-{p['n']}">بخش {fa(p['n'])} · {e(p['fa'])}</a><span>/</span>
          <span>فصل {fa2(n)}</span>
        </nav>

        <header class="chapter-head">
          <div class="chapter-kicker">
            <span class="pill pill-crimson">فصل {fa2(n)} از ۳۴</span>
            <span class="pill">بخش {fa(p['n'])} · {e(p['fa'])}</span>
          </div>
          <p class="chapter-en" lang="en" dir="ltr">{e(c['en'])}</p>
          <h1>{e(c['fa'])}</h1>
          <p class="chapter-tagline">{e(c['tagline'])}</p>
          <div class="chapter-actions">
            {trans_btn}
            <button type="button" class="btn btn-ink js-complete" data-complete="{n}">{icon("check", "ico")} علامت‌گذاری به‌عنوان خوانده‌شده</button>
            {('<a class="' + lab_btn_cls + '" href="../labs.html#lab-' + c['lab'] + '">' + icon("flask", "ico") + ' آزمایشگاه این فصل</a>') if lab else ''}
            <span class="read-time">{icon("clock", "ico")} حدود {fa(read_minutes(c))} دقیقه مطالعه</span>
          </div>
        </header>

        {trans_note}

        <p class="lead">{e(c['lead'])}</p>

        <details class="toc-box reveal" open>
          <summary>{icon("book", "ico")} در این فصل می‌خوانید</summary>
          <ol>{toc}</ol>
        </details>

        <div class="article-body">
          {''.join(sections)}
        </div>

        <div class="concept-box reveal">
          <h2>کلیدواژه‌های این فصل</h2>
          <div class="chips">{concepts}</div>
        </div>

        {diagram_block(c['diagram'])}

        {lab_box}

        <section class="takeaways reveal" aria-label="برداشت‌های کلیدی">
          <h2>{icon("chip", "ico")} سه برداشت کلیدی</h2>
          <ul>{takeaways}</ul>
        </section>

        {quiz_html(c['quiz'], str(n))}

        {pager}
      </article>
    </div>
    """
    return shell("../", f"فصل {fa2(n)} · {c['fa']}", f"فصل {fa2(n)} راهنمای مطالعهٔ فارسی: {c['fa']} — {c['tagline']}", body, active="home", body_class="page-chapter")


# --------------------------------------------------------------------------
# Appendix pages
# --------------------------------------------------------------------------
def render_appendix(a):
    letter = a["letter"]
    idx = APPENDICES.index(a)
    prev_link = ("chapters/34.html", "فصل ۳۴ · زنجیرهٔ کامل", "The Full Chain") if idx == 0 else (
        f'appendix-{APPENDICES[idx - 1]["letter"].lower()}.html', f'پیوست {APPENDICES[idx - 1]["letter"]} · {APPENDICES[idx - 1]["fa"]}', APPENDICES[idx - 1]["en"])
    if idx == len(APPENDICES) - 1:
        nxt_link = ("labs.html", "آزمایشگاه‌های تعاملی", "7 browser labs")
    else:
        na = APPENDICES[idx + 1]
        nxt_link = (f'appendix-{na["letter"].lower()}.html', f'پیوست {na["letter"]} · {na["fa"]}', na["en"])
    sections = "".join(
        f'<section class="article-sec reveal" id="sec-{i + 1}"><h2><span class="sec-no">{fa2(i + 1)}</span>{e(h)}</h2><p>{e(par)}</p></section>'
        for i, (h, par) in enumerate(a["sections"]))
    trans_app = TM.appendix_available(letter)
    app_trans_note = (f'<aside class="translation-link-card reveal"><span class="mini-kicker">FULL TRANSLATION / ترجمهٔ کامل</span>'
                      f'<h2>متن کامل فارسی پیوست {letter}</h2>'
                      f'<p>ترجمهٔ کامل پیوست {letter} با ذکر نام نویسندهٔ کتاب در بخش ترجمه در دسترس است.</p>'
                      f'<a class="btn btn-crimson btn-sm" href="translation/appendix-{letter.lower()}.html">خواندن ترجمهٔ کامل {icon("arrow", "ico")}</a></aside>'
                      if trans_app else "")
    tables = []
    for t in a["tables"]:
        rows = t[-1]
        ncol = len(rows[0])
        if len(t) == 5:
            cols = [t[1], t[2], t[3]]
        elif ncol == 3:
            cols = ["مورد", t[1], t[2]]
        else:
            cols = [t[1], t[2]]
        if len(cols) != ncol:
            cols = cols[:ncol] if len(cols) > ncol else cols + [""] * (ncol - len(cols))
        ths = "".join(f"<th>{e(c)}</th>" for c in cols)
        trs = "".join("<tr>" + "".join(f"<td>{e(cell)}</td>" for cell in r) + "</tr>" for r in rows)
        tables.append(f'<div class="table-card reveal"><h2>{e(t[0])}</h2><div class="table-wrap"><table><thead><tr>'
                      f'{ths}</tr></thead><tbody>{trs}</tbody></table></div></div>')
    concepts = "".join(f'<span>{e(k)}</span>' for k in a["concepts"])
    takeaways = "".join(f'<li>{icon("check", "ico")}<span>{e(t)}</span></li>' for t in a["takeaways"])
    pager = (f'<nav class="pager reveal" aria-label="پیوست قبلی و بعدی">'
             f'<a class="pager-link pager-prev" href="{prev_link[0]}"><span class="pager-dir">{icon("back", "ico")} قبلی</span><b>{e(prev_link[1])}</b><small lang="en" dir="ltr">{e(prev_link[2])}</small></a>'
             f'<a class="pager-link pager-next" href="{nxt_link[0]}"><span class="pager-dir">بعدی {icon("arrow", "ico")}</span><b>{e(nxt_link[1])}</b><small lang="en" dir="ltr">{e(nxt_link[2])}</small></a></nav>')
    trans_btn = (f'<div class="chapter-actions"><a class="btn btn-crimson" href="translation/appendix-{letter.lower()}.html">{icon("book", "ico")} متن کامل ترجمهٔ پیوست</a></div>'
                 if trans_app else "")
    body = f"""
    <div class="container chapter-layout">
      {sidebar_html("", current_app=letter)}
      <article class="chapter appendix" data-appendix="{letter}">
        <nav class="crumbs" aria-label="مسیر صفحه">
          <a href="index.html">خانهٔ کتاب</a><span>/</span>
          <a href="resources.html">منابع و ضمائم</a><span>/</span><span>پیوست {letter}</span>
        </nav>
        <header class="chapter-head">
          <div class="chapter-kicker">
            <span class="pill pill-crimson">پیوست {letter} از E</span>
            <span class="pill">ضمائم کتاب</span>
          </div>
          <p class="chapter-en" lang="en" dir="ltr">Appendix {letter} · {e(a['en'])}</p>
          <h1>{e(a['fa'])}</h1>
          {trans_btn}
        </header>
        <p class="lead">{e(a['lead'])}</p>
        {app_trans_note}
        <div class="article-body">{sections}</div>
        <div class="concept-box reveal"><h2>کلیدواژه‌های این پیوست</h2><div class="chips">{concepts}</div></div>
        {diagram_block(a['diagram'])}
        {''.join(tables)}
        <section class="takeaways reveal" aria-label="برداشت‌های کلیدی"><h2>{icon("chip", "ico")} برداشت‌های کلیدی</h2><ul>{takeaways}</ul></section>
        {quiz_html(a['quiz'], 'app-' + letter)}
        {pager}
      </article>
    </div>
    """
    return shell("", f"پیوست {letter} · {a['fa']}", f"پیوست {letter} راهنمای مطالعهٔ فارسی: {a['fa']} — {a['en']}", body, active="resources", body_class="page-appendix")


# --------------------------------------------------------------------------
# Labs page
# --------------------------------------------------------------------------
def render_labs():
    lab_blocks = []
    for lid in LAB_ORDER:
        L = LABS[lid]
        ch = CH_BY_N[L["chapter"]]
        ch_unit = f"{ch['n']:02d}"
        ch_href = (f"translation/{ch_unit}.html" if TM.chapter_available(ch["n"]) else f"chapters/{ch_unit}.html")
        lab_blocks.append(f"""
        <section class="lab-panel reveal" id="lab-{lid}" data-lab-panel="{lid}">
          <header class="lab-panel-head">
            <div class="lab-panel-title">
              <span class="lab-index">آزمایشگاه {fa2(L['n'])}</span>
              <h2>{e(L['name'])}</h2>
              <p>{e(L['desc'])}</p>
            </div>
            <div class="lab-panel-side">
              <a class="chip-link" href="{ch_href}">فصل {fa2(ch['n'])} · {e(ch['fa'])}</a>
              <button type="button" class="btn btn-sm btn-ink js-lab-done" data-lab-done="{lid}">{icon("check", "ico")} این آزمایشگاه را انجام دادم</button>
            </div>
          </header>
          <div class="lab-widget">{lab_widget(lid)}</div>
          <footer class="lab-panel-foot"><span class="mini-kicker">چه چیزی یاد می‌گیریم؟</span><p>{e(L['learn'])}</p></footer>
        </section>""")
    chips = "".join(f'<a class="lab-chip" href="#lab-{lid}"><span>{fa2(LABS[lid]["n"])}</span>{e(LABS[lid]["name"])}</a>' for lid in LAB_ORDER)
    body = f"""
    <section class="page-hero">
      <div class="container">
        <div class="eyebrow"><span class="pulse"></span> LABS / ۷ آزمایشگاه تعاملی</div>
        <h1>آزمایشگاه‌های <span class="grad">مرورگری</span></h1>
        <p class="page-hero-lead">این هفت آزمایشگاه، مفاهیم کلیدی کتاب را به‌صورت دیداری و تعاملی تمرین می‌دهند. همه‌چیز کاملاً در مرورگر و آفلاین اجرا می‌شود؛ هیچ کد واقعی اجرا یا تولید نمی‌شود، هیچ درخواست شبکه‌ای فرستاده نمی‌شود و هیچ هدف واقعی وجود ندارد. برای یادگیری بهتر، ابتدا فصل مرتبط را بخوان، پیش‌بینی خودت را بنویس و بعد آزمایش کن.</p>
        <nav class="lab-nav" aria-label="فهرست آزمایشگاه‌ها">{chips}</nav>
      </div>
    </section>
    <div class="container labs-stack">
      {''.join(lab_blocks)}
      <aside class="safety-card reveal" style="margin-top:6px">
        <span class="mini-kicker">SAFE BY DESIGN / امن به‌صورت طراحی</span>
        <h2>شبیه‌سازی انتزاعی، بدون کد عملیاتی</h2>
        <p>هیچ‌کدام از این آزمایشگاه‌ها payload، شل‌کد، آدرس واقعی یا روش عملی بهره‌برداری تولید نمی‌کند؛ همهٔ مقادیر نمایش‌داده‌شده ساختگی و برای درک مفهوم‌اند. تمرین‌های واقعی را فقط در محیط مجازی جدا و روی هدف‌های خودت یا با مجوز کتبی انجام بده.</p>
      </aside>
    </div>
    """
    return shell("", "آزمایشگاه‌های تعاملی", "هفت آزمایشگاه تعاملی و آفلاین برای درک مفاهیم هنر توسعهٔ اکسپلویت: زنجیره، پشته، دفاع‌ها، JIT، فازینگ، اجرای نمادین و مقایسهٔ وصله.", body, active="labs", body_class="page-labs")


def lab_widget(lid):
    if lid == "chain":
        return """
        <div class="widget" data-widget="chain">
          <p class="widget-hint">مرحله‌های زنجیره را از راست به چپ (به ترتیب رخ‌دادن) انتخاب کن. اگر مرحله‌ای را زودتر انتخاب کنی، راهنمایی می‌گیری.</p>
          <div class="chain-available" data-chain-available></div>
          <div class="chain-track" data-chain-track><span class="chain-empty">هنوز مرحله‌ای انتخاب نشده است…</span></div>
          <div class="widget-actions">
            <button type="button" class="btn btn-sm btn-ink" data-chain-reset>شروع دوباره</button>
            <button type="button" class="btn btn-sm btn-ghost" data-chain-solve>نمایش ترتیب درست</button>
          </div>
          <p class="widget-output" data-chain-msg aria-live="polite">با کلیک روی «ورودی نامنتظر» شروع کن.</p>
        </div>"""
    if lid == "stack":
        return """
        <div class="widget" data-widget="stack">
          <div class="widget-controls">
            <label class="slider-label" for="stackRange">طول ورودی: <output data-stack-len>8</output> بایت
              <input type="range" id="stackRange" min="0" max="64" step="4" value="8" data-stack-range>
            </label>
            <label class="switch"><input type="checkbox" data-stack-canary checked><span class="switch-ui" aria-hidden="true"></span><span>قناری پشته فعال باشد</span></label>
          </div>
          <div class="stack-legend"><span><i class="lg lg-buf"></i> دادهٔ ورودی</span><span><i class="lg lg-hit"></i> بایت بازنویسی‌شده</span><span><i class="lg lg-safe"></i> دست‌نخورده</span></div>
          <div class="stack-frame" data-stack-frame aria-live="polite"></div>
          <p class="widget-output" data-stack-msg></p>
          <p class="widget-note">چیدمان این مدل ساده‌سازی‌شده است: بافر ۳۲ بایتی، قناری ۸ بایتی، RBP ذخیره‌شده ۸ بایتی و آدرس بازگشت ۸ بایتی. مرزها بر حسب بایت‌اند و هیچ کدی اجرا نمی‌شود.</p>
        </div>"""
    if lid == "mitigation":
        return """
        <div class="widget" data-widget="mitigation">
          <p class="widget-hint">دفاع‌های فعال را انتخاب کن و ببین هر مرحله از زنجیرهٔ حمله چه وضعیتی پیدا می‌کند: باز، نیازمند نشت، قابل تشخیص یا مسدود.</p>
          <div class="mit-toggles" data-mit-toggles>
            <label class="mit-toggle"><input type="checkbox" data-mit="nx" checked><span class="switch-ui" aria-hidden="true"></span><b>NX / DEP</b><small>اجرای داده ممنوع</small></label>
            <label class="mit-toggle"><input type="checkbox" data-mit="canary" checked><span class="switch-ui" aria-hidden="true"></span><b>Stack Canary</b><small>تشخیص سرریز پشته</small></label>
            <label class="mit-toggle"><input type="checkbox" data-mit="aslr" checked><span class="switch-ui" aria-hidden="true"></span><b>ASLR</b><small>تصادفی‌سازی پایه‌ها</small></label>
            <label class="mit-toggle"><input type="checkbox" data-mit="relro"><span class="switch-ui" aria-hidden="true"></span><b>Full RELRO</b><small>قفل GOT</small></label>
            <label class="mit-toggle"><input type="checkbox" data-mit="cet"><span class="switch-ui" aria-hidden="true"></span><b>CET / Shadow Stack</b><small>محافظت از بازگشت</small></label>
            <label class="mit-toggle"><input type="checkbox" data-mit="mte"><span class="switch-ui" aria-hidden="true"></span><b>MTE / Tagging</b><small>برچسب حافظه</small></label>
          </div>
          <div class="mit-summary" data-mit-summary aria-live="polite"></div>
          <div class="mit-grid" data-mit-grid></div>
        </div>"""
    if lid == "jit":
        return """
        <div class="widget" data-widget="jit">
          <div class="jit-steps" data-jit-steps></div>
          <div class="jit-stage" data-jit-stage aria-live="polite"></div>
          <div class="widget-actions">
            <button type="button" class="btn btn-sm btn-ink" data-jit-next>مرحلهٔ بعد</button>
            <button type="button" class="btn btn-sm btn-ghost" data-jit-reset>شروع دوباره</button>
          </div>
          <p class="widget-output" data-jit-msg aria-live="polite"></p>
          <p class="widget-note">این نمایش کاملاً انتزاعی است: هیچ موتور واقعی، آدرس واقعی یا کدی اجرا نمی‌شود. هدف فقط دیدن این ایده است که فرض نوع در JIT چگونه به خواندن یک اشاره‌گر به‌صورت عدد می‌رسد.</p>
        </div>"""
    if lid == "fuzz":
        return """
        <div class="widget" data-widget="fuzz">
          <div class="fuzz-stats">
            <div><b data-fuzz-runs>۰</b><span>اجرا</span></div>
            <div><b data-fuzz-cov>۰٪</b><span>پوشش لبه‌ها</span></div>
            <div><b data-fuzz-corpus>۱</b><span>ورودی corpus</span></div>
            <div><b data-fuzz-crashes>۰</b><span>کرش یکتا</span></div>
          </div>
          <div class="fuzz-grid" data-fuzz-grid aria-hidden="true"></div>
          <div class="widget-actions">
            <button type="button" class="btn btn-sm btn-crimson" data-fuzz-run>اجرای ۱۰۰ جهش</button>
            <button type="button" class="btn btn-sm btn-ink" data-fuzz-step>یک جهش</button>
            <button type="button" class="btn btn-sm btn-ghost" data-fuzz-reset>ریست</button>
          </div>
          <div class="fuzz-log" data-fuzz-log aria-live="polite"><p>هدف شبیه‌سازی‌شده با ۲۴ لبهٔ کد آماده است. «اجرای ۱۰۰ جهش» را بزن.</p></div>
          <p class="widget-note">این یک هدف ساختگی با ۲۴ لبه است؛ پوشش و کرش کاملاً تصادفیِ کنترل‌شده‌اند تا چرخهٔ فازینگ پوشش‌محور را نشان دهند.</p>
        </div>"""
    if lid == "symbolic":
        return """
        <div class="widget" data-widget="symbolic">
          <p class="widget-hint">هدف: رسیدن به شاخه‌ای که در آن هر سه شرط درست‌اند. شرط‌ها را روشن/خاموش کن و بعد از solver بخواه ورودی بسازد. شرط خاموش یعنی آن شرط باید نقض شود.</p>
          <div class="sym-conds" data-sym-conds></div>
          <div class="sym-path"><span class="mini-kicker">قیدهای مسیر</span><code data-sym-constraint dir="ltr"></code></div>
          <div class="sym-result" data-sym-result aria-live="polite">هنوز حل نشده است.</div>
          <div class="widget-actions">
            <button type="button" class="btn btn-sm btn-crimson" data-sym-solve>حل قیدها با SMT</button>
            <button type="button" class="btn btn-sm btn-ghost" data-sym-reset>ریست</button>
          </div>
          <p class="widget-note">۳ شرط یعنی حداکثر ۲×۲×۲ = ۸ مسیر؛ با ۳۰ شرط بیش از یک میلیارد مسیر داریم — این همان انفجار مسیر است.</p>
        </div>"""
    if lid == "patch":
        return """
        <div class="widget" data-widget="patch">
          <div class="patch-grid">
            <div class="code-card"><header><span>نسخهٔ ۱.۲</span><small>پیش از وصله</small></header><pre dir="ltr"><code>int copy_name(const char *in, size_t n) {
    char buf[64];
    if (n &gt; 64) return -1;
    memcpy(buf, in, n);
    buf[n] = '\\0';
    return 0;
}</code></pre></div>
            <div class="code-card code-after"><header><span>نسخهٔ ۱.۳</span><small>پس از وصله</small></header><pre dir="ltr"><code>int copy_name(const char *in, size_t n) {
    char buf[64];
    <mark class="diff-del">if (n &gt; 64) return -1;</mark>
    <mark class="diff-add">if (n &gt;= sizeof(buf)) return -1;</mark>
    memcpy(buf, in, n);
    buf[n] = '\\0';
    return 0;
}</code></pre></div>
          </div>
          <div class="widget-actions">
            <button type="button" class="btn btn-sm btn-crimson" data-patch-reveal>بررسی تفاوت</button>
            <button type="button" class="btn btn-sm btn-ghost" data-patch-hint>نمایش توضیح تحلیل</button>
          </div>
          <p class="widget-output" data-patch-msg aria-live="polite"></p>
          <div class="patch-quiz" data-patch-quiz hidden>
            <p><b>کدام ورودی نسخهٔ ۱.۲ را می‌شکند؟</b></p>
            <div class="patch-options">
              <button type="button" class="quiz-opt" data-patch-answer="0"><span class="opt-mark">۱</span><span class="opt-text">n = 63</span></button>
              <button type="button" class="quiz-opt" data-patch-answer="1"><span class="opt-mark">۲</span><span class="opt-text">n = 64</span></button>
              <button type="button" class="quiz-opt" data-patch-answer="0"><span class="opt-mark">۳</span><span class="opt-text">n = 0</span></button>
            </div>
            <p class="quiz-explain" data-patch-explain hidden><b>توضیح:</b> در نسخهٔ ۱.۲ شرط <code>n &gt; 64</code> اجازه می‌دهد <code>n = 64</code> عبور کند؛ آن‌گاه <code>memcpy</code> دقیقاً ۶۴ بایت در بافر می‌نویسد و <code>buf[64] = '\\0'</code> یک بایت صفر بیرون از بافر می‌نویسد (off-by-one). وصله با <code>n &gt;= sizeof(buf)</code> این حالت مرزی را می‌بندد. این یک مثال آموزشی ساختگی است.</p>
            <button type="button" class="btn btn-sm btn-ghost" data-patch-retry hidden>تلاش دوباره</button>
          </div>
        </div>"""
    return ""


# --------------------------------------------------------------------------
# Resources page
# --------------------------------------------------------------------------
def render_resources():
    avail = TM.available()

    def ch_link(n):
        unit = f"{n:02d}"
        if unit in avail:
            return f'translation/{unit}.html', "ترجمهٔ کامل", "chapter"
        return f'chapters/{unit}.html', "راهنمای مطالعه", "chapter"

    def app_link(a):
        unit = f"appendix-{a['letter'].lower()}"
        if unit in avail:
            return f"translation/{unit}.html", "مطالعهٔ ترجمهٔ پیوست", "appendix"
        return f"appendix-{a['letter'].lower()}.html", "مطالعهٔ راهنمای پیوست", "appendix"

    rows = "".join(
        f'<tr><td><b>{fa2(c["n"])}</b></td><td><a href="{ch_link(c["n"])[0]}">{e(c["fa"])}</a><small lang="en" dir="ltr">{e(c["en"])}</small></td>'
        f'<td>بخش {fa(c["part"])} · {e(PART_BY_N[c["part"]]["fa"])}</td>'
        f'<td>{("<a class=\'chip-mini\' href=\'labs.html#lab-" + c["lab"] + "\'>" + e(LABS[c["lab"]]["name"]) + "</a>") if c["lab"] else "<span class=\'muted\'>—</span>"}</td></tr>'
        for c in CHAPTERS)
    app_cards = "".join(
        f'<a class="resource-card reveal" href="{app_link(a)[0]}"><span class="res-letter">{a["letter"]}</span>'
        f'<h3>{e(a["fa"])}</h3><p lang="en" dir="ltr">{e(a["en"])}</p><span class="res-more">{app_link(a)[1]} {icon("arrow", "ico")}</span></a>'
        for a in APPENDICES)
    gloss = "".join(
        f'<article class="gloss-item" data-term="{e((fa + " " + en + " " + desc).lower())}">'
        f'<div class="gloss-head"><h3>{e(fa)}</h3><code lang="en" dir="ltr">{e(en)}</code></div><p>{e(desc)}</p></article>'
        for fa_, en, desc in GLOSSARY for fa, _ in [(fa_, en)]
    )
    body = f"""
    <section class="page-hero">
      <div class="container">
        <div class="eyebrow"><span class="pulse"></span> RESOURCES / منابع، واژه‌نامه و ضمائم</div>
        <h1>منابع و <span class="grad">ضمائم</span> کتاب</h1>
        <p class="page-hero-lead">اینجا نقشهٔ کامل ۳۴ فصل، پنج پیوست کتاب، واژه‌نامهٔ ۳۵ اصطلاح کلیدی و یادداشت حق نشر، ترجمه و روش ساخت این مجموعه را یک‌جا داری. پیوست‌ها شامل آزمایشگاه همراه، مرجع ابزارها، جدول‌های سریع x86-64 و AArch64، اخلاق و افشای مسئولانه، و مسیر مطالعهٔ بیشترند.</p>
        <div class="hero-cta">
          <a class="btn btn-crimson" href="translation/index.html">{icon("book", "ico")} ترجمهٔ کامل کتاب</a>
          <a class="btn btn-ghost" href="#glossary">واژه‌نامه</a>
          <a class="btn btn-ghost" href="#atlas">اطلس ۳۴ فصل</a>
          <a class="btn btn-ghost" href="labs.html">{icon("flask", "ico")} آزمایشگاه‌ها</a>
        </div>
      </div>
    </section>

    <div class="container resources-stack">
      <section aria-labelledby="apps-title">
        <div class="section-head reveal">
          <div><div class="eyebrow"><span class="pulse"></span> APPENDICES A–E</div><h2 id="apps-title">پنج پیوست کتاب</h2></div>
          <p>هر پیوست یک صفحهٔ مستقل با توضیح اصیل، نمودار، جدول‌های مرجع و آزمون کوتاه دارد.</p>
        </div>
        <div class="resource-grid">{app_cards}</div>
      </section>

      <section id="atlas" aria-labelledby="atlas-title">
        <div class="section-head reveal">
          <div><div class="eyebrow"><span class="pulse"></span> CHAPTER ATLAS</div><h2 id="atlas-title">اطلس فصل‌ها</h2></div>
          <p>فهرست کامل فصل‌ها به ترتیب کتاب، همراه با بخش و آزمایشگاه مرتبط.</p>
        </div>
        <div class="table-card reveal"><div class="table-wrap"><table class="atlas-table">
          <thead><tr><th>#</th><th>فصل</th><th>بخش</th><th>آزمایشگاه مرتبط</th></tr></thead><tbody>{rows}</tbody>
        </table></div></div>
      </section>

      <section id="glossary" aria-labelledby="gloss-title">
        <div class="section-head reveal">
          <div><div class="eyebrow"><span class="pulse"></span> GLOSSARY / ۳۵ اصطلاح</div><h2 id="gloss-title">واژه‌نامهٔ مفاهیم</h2></div>
          <p>اصطلاح‌های پرتکرار کتاب با معادل انگلیسی و توضیح کوتاه فارسی.</p>
        </div>
        <label class="search-box glossary-search reveal">{icon("search", "ico")}
          <input type="search" id="glossarySearch" placeholder="جست‌وجو در واژه‌نامه…" aria-label="جست‌وجو در واژه‌نامه" autocomplete="off">
        </label>
        <p class="search-count" data-glossary-count>۳۵ اصطلاح</p>
        <div class="gloss-grid" data-glossary>{gloss}</div>
        <p class="empty-search" data-glossary-empty hidden>اصطلاحی با این عبارت پیدا نشد.</p>
      </section>

      <section class="copyright-card reveal" aria-labelledby="copy-title">
        <div class="mini-kicker">COPYRIGHT &amp; METHOD / حق نشر و روش ساخت</div>
        <h2 id="copy-title">یادداشت حق نشر، ترجمه و روش ساخت</h2>
        <p><b>این وب‌سایت شامل ترجمهٔ کامل فارسی کتاب</b> <span lang="en" dir="ltr">The Art of Exploit Development, 2nd Edition — A Practical Guide to Building Exploits for Modern Systems</span> نوشتهٔ <span lang="en" dir="ltr">Ayukotsu Tenryoku Kazama</span> است. نویسنده در صفحهٔ دوم کتاب به‌صراحت اعلام کرده است: «کپی کردن، ترجمه کردن و استفاده از این محتوا در هر وب‌سایت یا بستر دیگر مجاز است، به شرط آن‌که نام نویسنده ذکر شود… این هدیه‌ای است برای همهٔ علاقه‌مندان امنیت سایبری.» ترجمه بر پایهٔ همین اجازه و با ذکر نام نویسنده در همهٔ صفحات منتشر می‌شود؛ حق نشر کتاب اصلی، جلد و مطالب آن متعلق به نویسنده است.</p>
        <p>در کنار ترجمه، <b>راهنمای مطالعهٔ فارسی و اصیل</b>، نمودارهای مفهومی، آزمون‌های کوتاه، واژه‌نامه و هفت آزمایشگاه تعاملی نیز از صفر و به‌صورت مستقل نوشته شده‌اند تا مرور و تمرین مفاهیم هر فصل را آسان‌تر کنند. ساختار محتوایی از هفت بخش، ۳۴ فصل و پنج پیوست کتاب پیروی می‌کند.</p>
        <p>این سایت به‌صورت کامل آفلاین کار می‌کند: بدون CDN، بدون فونت آنلاین و بدون درخواست شبکه‌ای. تمام تعامل‌ها (جست‌وجو، آزمون، پیشرفت مطالعه و هفت آزمایشگاه) با جاوااسکریپت خالص در مرورگر اجرا می‌شوند و پیشرفت مطالعه فقط در حافظهٔ محلی مرورگر خودت ذخیره می‌شود. جلد کتاب از فایل تصویری ارائه‌شده توسط کاربر نمایش داده می‌شود و صرفاً برای شناسایی کتاب در کتابخانه است.</p>
        <p class="copyright-note">یادداشت منبع: در فایل PDF کتاب، چند صفحه (از جمله صفحهٔ ۷۶ چاپی و پایان برخی فصل‌ها) ناقص یا خالی است؛ در صفحهٔ هر فصل ترجمه، در صورت وجود نقص در منبع، یادداشت مربوط درج شده و ترجمه تمام متن موجود در PDF را پوشش می‌دهد.</p>
      </section>
    </div>
    """
    return shell("", "منابع و ضمائم", "منابع، پنج پیوست، اطلس ۳۴ فصل، واژه‌نامهٔ ۳۵ اصطلاح و یادداشت حق نشر و ترجمهٔ کامل فارسی کتاب The Art of Exploit Development, 2nd Edition نوشتهٔ Ayukotsu Tenryoku Kazama.", body, active="resources", body_class="page-resources")


# --------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------
FAVICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
           '<rect width="64" height="64" rx="15" fill="#f7f1e8"/>'
           '<path d="M22 12c0 12 20 14 20 26s-20 14-20 14M42 12c0 12-20 14-20 26s20 14 20 14" fill="none" stroke="#b3122b" stroke-width="4" stroke-linecap="round"/>'
           '<path d="M24 20h16M24 44h16" stroke="#171412" stroke-width="3" stroke-linecap="round"/></svg>')


def copy_assets():
    (OUT / "assets" / "css").mkdir(parents=True, exist_ok=True)
    (OUT / "assets" / "js").mkdir(parents=True, exist_ok=True)
    (OUT / "assets" / "fonts").mkdir(parents=True, exist_ok=True)
    (OUT / "assets" / "img").mkdir(parents=True, exist_ok=True)
    (OUT / "chapters").mkdir(parents=True, exist_ok=True)
    shutil.copy2(SRC / "css" / "style.css", OUT / "assets" / "css" / "style.css")
    shutil.copy2(SRC / "js" / "app.js", OUT / "assets" / "js" / "app.js")
    shutil.copy2(ROOT / "assets" / "fonts" / "Vazirmatn.woff2", OUT / "assets" / "fonts" / "Vazirmatn.woff2")
    shutil.copy2(ROOT / "assets" / "img" / "book-cover-dev.jpg", OUT / "assets" / "img" / "book-cover.jpg")
    (OUT / "assets" / "img" / "favicon.svg").write_text(FAVICON, encoding="utf-8")


def build():
    copy_assets()
    pages = []
    pages.append((OUT / "index.html", render_home()))
    for c in CHAPTERS:
        pages.append((OUT / "chapters" / f"{c['n']:02d}.html", render_chapter(c)))
    for a in APPENDICES:
        pages.append((OUT / f"appendix-{a['letter'].lower()}.html", render_appendix(a)))
    pages.append((OUT / "labs.html", render_labs()))
    pages.append((OUT / "resources.html", render_resources()))
    for path, content in pages:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    print(f"Built {len(pages)} pages in {OUT.relative_to(ROOT)}.")


if __name__ == "__main__":
    build()
