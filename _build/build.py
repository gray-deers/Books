#!/usr/bin/env python3
"""Static site builder for the Persian 'Art of Exploitation' learning project.

The pages in _src/pages are original Persian educational content. The builder
wraps them in a shared RTL shell so every chapter is a real, standalone page.
"""
from pathlib import Path
from datetime import date

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "_src" / "pages"
# The book site lives in its own folder so the repository root can be the
# personal library homepage (gray-deer) without path collisions.
OUT = ROOT / "books" / "art-of-exploit"
SITE_NAME = "هنر اکسپلویت"

ICONS = {
    "0x100": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="m15.5 8.5-2.2 5-5 2.2 2.2-5 5-2.2Z"/></svg>',
    "0x200": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="m8 7-5 5 5 5M16 7l5 5-5 5M14 4l-4 16"/></svg>',
    "0x300": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M13 2 4 14h7l-1 8 9-12h-7l1-8Z"/></svg>',
    "0x400": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="5" cy="12" r="2.5"/><circle cx="19" cy="5" r="2.5"/><circle cx="19" cy="19" r="2.5"/><path d="m7.3 10.8 9.4-4.8M7.3 13.2l9.4 4.8M19 7.5v9"/></svg>',
    "0x500": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/><rect x="9.5" y="9.5" width="5" height="5" rx="1"/></svg>',
    "0x600": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3 4.5 6v5.5c0 4.4 3.1 7.9 7.5 9.5 4.4-1.6 7.5-5.1 7.5-9.5V6L12 3Z"/><path d="m8.7 12.2 2.2 2.2 4.4-4.6"/></svg>',
    "0x700": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="8" cy="15" r="4"/><path d="m11 12 8-8M16 7l2.5 2.5M13.5 9.5 16 12"/></svg>',
    "0x800": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M6 21V4M6 5h11l-2.5 3.5L17 12H6"/></svg>',
}

CHAPTERS = {
    "0x100": {
        "title": "مقدمه",
        "en": "INTRODUCTION",
        "accent": "cyan",
        "artifact": "intro",
        "short": "از کنجکاوی تا روش؛ چرخهٔ ذهن مهاجم، قرارداد دامنه و نقشهٔ آزمایشگاه امن.",
        "lead": "پیش از نخستین بایت، یک تصمیم است: مهاجم چه چیزی را می‌بیند، کجا را فشار می‌دهد و کجا باید بایستد؟ این فصل نقشهٔ ذهنی و قواعد بازی را می‌سازد.",
        "tags": ["ذهن مهاجم", "دامنهٔ مجاز", "متدولوژی"],
        "prev": ("home", "خانه / نقشهٔ راه", "هنر اکسپلویت", "شروع دوباره"),
        "next": ("0x200", "فصل بعد", "برنامه‌نویسی", "0x200"),
    },
    "0x200": {
        "title": "برنامه‌نویسی",
        "en": "PROGRAMMING",
        "accent": "lime",
        "artifact": "memory",
        "short": "زبان ماشین، حافظه، اشاره‌گرها و پشته؛ جایی که هر باگ به یک قابلیت تبدیل می‌شود.",
        "lead": "برنامه فقط متن نیست؛ اجرای آن یعنی حافظه، ثبات‌ها و پشته. برای مهاجم، درک برنامه یعنی دیدن مرزهایی که توسعه‌دهنده فراموش کرده محافظت کند.",
        "tags": ["حافظه", "پشته", "اشاره‌گر"],
        "prev": ("0x100", "فصل قبلی", "مقدمه", "0x100"),
        "next": ("0x300", "فصل بعد", "اکسپلویت", "0x300"),
    },
    "0x300": {
        "title": "اکسپلویت",
        "en": "EXPLOITATION",
        "accent": "pink",
        "artifact": "stack",
        "short": "از سرریز پشته تا رشتهٔ قالبی و هیپ؛ هنر تبدیل یک نقص کوچک به کنترل جریان اجرا.",
        "lead": "آسیب‌پذیری یک نقص است؛ اکسپلویت هنر تبدیل آن نقص به کنترل است. در این فصل، از سرریز پشته و هیپ تا رشتهٔ قالبی، منطق بهره‌برداری را کالبدشکافی می‌کنیم.",
        "tags": ["Stack", "Heap", "Format String"],
        "prev": ("0x200", "فصل قبلی", "برنامه‌نویسی", "0x200"),
        "next": ("0x400", "فصل بعد", "شبکه", "0x400"),
    },
    "0x400": {
        "title": "شبکه",
        "en": "NETWORKING",
        "accent": "blue",
        "artifact": "network",
        "short": "بسته‌ها، سوکت‌ها، شنود، اسکن و حمله‌های سیلابی؛ میدان نبرد از لایهٔ داده تا کاربرد.",
        "lead": "شبکه میدان نبرد است: بسته‌ها حرکت می‌کنند، سرویس‌ها پاسخ می‌دهند و هر پاسخ یک سرنخ است. از مدل لایه‌ها تا شنود، اسکن و حمله‌های سیلابی را از دریچهٔ مهاجم می‌بینیم.",
        "tags": ["TCP/IP", "Sniffing", "Scanning"],
        "prev": ("0x300", "فصل قبلی", "اکسپلویت", "0x300"),
        "next": ("0x500", "فصل بعد", "شل‌کد", "0x500"),
    },
    "0x500": {
        "title": "شل‌کد",
        "en": "SHELLCODE",
        "accent": "amber",
        "artifact": "helix",
        "short": "از اسمبلی و syscall تا payload بدون بایت صفر؛ مهندسی کوچک‌ترین کد ممکن برای اجرا.",
        "lead": "وقتی کنترل جریان به دست می‌آید، باید چه کدی اجرا شود؟ شل‌کد، هنر نوشتن کدی کوچک، مستقل و سازگار با محدودیت‌های هدف است.",
        "tags": ["Assembly", "Syscall", "Payload"],
        "prev": ("0x400", "فصل قبلی", "شبکه", "0x400"),
        "next": ("0x600", "فصل بعد", "اقدامات متقابل", "0x600"),
    },
    "0x600": {
        "title": "اقدامات متقابل",
        "en": "COUNTERMEASURES",
        "accent": "violet",
        "artifact": "shield",
        "short": "از دید مهاجم، دفاع یعنی هزینه؛ تشخیص، لاگ، استتار و سخت‌سازی مدرن را بشناس.",
        "lead": "دفاع، سرعت مهاجم را کم نمی‌کند؛ شکل حمله را عوض می‌کند. مهاجم خوب دفاع را می‌شناسد تا هزینهٔ دور زدن آن را بسنجد و تیم آبی، رد پای او را زودتر ببیند.",
        "tags": ["Detection", "Hardening", "ASLR"],
        "prev": ("0x500", "فصل قبلی", "شل‌کد", "0x500"),
        "next": ("0x700", "فصل بعد", "رمزنگاری", "0x700"),
    },
    "0x700": {
        "title": "رمزنگاری",
        "en": "CRYPTOLOGY",
        "accent": "teal",
        "artifact": "knot",
        "short": "نظریهٔ اطلاعات، رمزهای متقارن و نامتقارن، حملهٔ مرد میانی، شکستن گذرواژه و درس WEP.",
        "lead": "رمزنگاری معمولاً از ریاضیات شکست نمی‌خورد؛ از پیاده‌سازی، پروتکل و انسان شکست می‌خورد. از یک‌بارمصرف تا WEP را از نگاه کسی می‌خوانیم که دنبال ضعیف‌ترین حلقه است.",
        "tags": ["RSA", "MITM", "WEP"],
        "prev": ("0x600", "فصل قبلی", "اقدامات متقابل", "0x600"),
        "next": ("0x800", "فصل بعد", "نتیجه‌گیری", "0x800"),
    },
    "0x800": {
        "title": "نتیجه‌گیری",
        "en": "CONCLUSION",
        "accent": "orange",
        "artifact": "flag",
        "short": "زنجیرهٔ کامل حمله در آزمایشگاه، گزارش حرفه‌ای، مسئولیت و نقشهٔ ادامهٔ مسیر.",
        "lead": "قطعه‌ها را کنار هم بگذار: از شناسایی تا گزارش. این فصل، زنجیرهٔ کامل یک عملیات تهاجمی در آزمایشگاه را با مسئولیت حرفه‌ای کامل می‌کند.",
        "tags": ["Attack Chain", "Report", "Ethics"],
        "prev": ("0x700", "فصل قبلی", "رمزنگاری", "0x700"),
        "next": ("lab", "مقصد بعد", "آزمایشگاه جامع", "LAB"),
    },
}

DASH = "—"


def href_for(root: str, key: str) -> str:
    if key == "home":
        return f"{root}index.html"
    if key == "lab":
        return f"{root}lab.html"
    if key == "resources":
        return f"{root}resources.html"
    if key == "translation":
        return f"{root}translation/index.html"
    return f"{root}chapters/{key}.html"


def nav_html(root: str, active: str) -> str:
    items = [
        ("home", "خانه"),
        ("#chapters", "فصل‌ها"),
        ("translation", "ترجمهٔ کتاب"),
        ("lab", "آزمایشگاه"),
        ("resources", "منابع"),
    ]
    out = []
    for key, label in items:
        if key == "#chapters":
            href = f"{root}index.html#chapters"
            cls = ""
        else:
            href = href_for(root, key)
            cls = "active" if active == key else ""
            if active.startswith("0x") and key == "home":
                cls = ""
            elif active.startswith("0x") and key == "lab":
                pass
        aria = ' aria-current="page"' if cls else ""
        out.append(f'<a class="{cls}" href="{href}"{aria}>{label}</a>')
    # mark "فصل‌ها" current for chapter pages
    if active.startswith("0x"):
        out[1] = out[1].replace('class=""', 'class="active" aria-current="page"')
    if active == "translation":
        out[2] = out[2].replace('class=""', 'class="active" aria-current="page"')
    return "".join(out)


def footer_chapters(root: str) -> str:
    links = []
    for hex_id, ch in CHAPTERS.items():
        links.append(f'<a href="{href_for(root, hex_id)}"><span dir="ltr">{hex_id}</span> {ch["title"]}</a>')
    return "".join(links)


def shell(title: str, desc: str, body: str, root: str, active: str, body_class: str = "") -> str:
    nav = nav_html(root, active)
    year = date.today().year
    return f"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title} | {SITE_NAME}</title>
  <meta name="description" content="{desc}">
  <meta name="theme-color" content="#06090f">
  <link rel="icon" href="{root}assets/img/favicon.svg" type="image/svg+xml">
  <link rel="preload" href="{root}assets/fonts/Vazirmatn.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{root}assets/css/style.css">
  <script>document.documentElement.classList.add("js");</script>
</head>
<body class="{body_class}" data-root="{root}">
  <canvas id="bgCanvas" class="bg-canvas" aria-hidden="true"></canvas>
  <div class="bg-vignette" aria-hidden="true"></div>
  <div class="scroll-progress" aria-hidden="true"><span id="scrollProgress"></span></div>

  <header class="site-header" id="siteHeader">
    <div class="container header-inner">
      <a class="brand" href="{root}index.html" aria-label="{SITE_NAME} — خانه">
        <span class="brand-mark" aria-hidden="true">AX</span>
        <span class="brand-text"><b>{SITE_NAME}</b><small>ART OF EXPLOITATION / FA</small></span>
      </a>
      <nav class="main-nav" id="mainNav" aria-label="ناوبری اصلی">{nav}</nav>
      <div class="header-actions">
        <span class="lab-status-pill"><i></i> LAB ONLINE</span>
        <a class="btn btn-small btn-primary header-cta" href="{root}lab.html">ورود به آزمایشگاه</a>
        <button class="nav-toggle" id="navToggle" type="button" aria-label="باز و بسته کردن منو" aria-expanded="false" aria-controls="mainNav"><span></span><span></span></button>
      </div>
    </div>
  </header>

  {body}

  <footer class="site-footer">
    <div class="container footer-grid">
      <div class="footer-about">
        <a class="brand" href="{root}index.html" aria-label="{SITE_NAME} — خانه">
          <span class="brand-mark" aria-hidden="true">AX</span>
          <span class="brand-text"><b>{SITE_NAME}</b><small>OFFENSIVE MINDSET / SAFE LAB</small></span>
        </a>
        <p>یک پروژهٔ آموزشی مستقل دربارهٔ امنیت تهاجمی: حافظه، شبکه، شل‌کد، دفاع و رمزنگاری. همهٔ آزمایش‌ها شبیه‌سازی مرورگری‌اند و هیچ اتصالی به هدف واقعی برقرار نمی‌کنند.</p>
        <p class="footer-copy">صفحات راهنمای مطالعه محتوایی اصیل و مستقل‌اند که با الهام از ساختار موضوعی کتاب <em>Hacking: The Art of Exploitation, 2nd Edition</em> نوشته شده‌اند. ترجمهٔ کامل فارسی کتاب، با ذکر نام نویسنده و بر پایهٔ اجازهٔ عمومی مندرج در فایل PDF منبع، به‌صورت بخشی جداگانه در <a href="{root}translation/index.html">ترجمهٔ کتاب</a> در دسترس است؛ این ترجمه رسمی یا مورد تأیید ناشر نیست.</p>
      </div>
      <div class="footer-col">
        <h4>فصل‌ها</h4>
        <div class="footer-links two-col">{footer_chapters(root)}</div>
      </div>
      <div class="footer-col">
        <h4>دسترسی سریع</h4>
        <div class="footer-links">
          <a href="{root}translation/index.html">ترجمهٔ کامل کتاب</a>
          <a href="{root}translation/front.html">شناسنامه و یادداشت منبع</a>
          <a href="{root}lab.html">آزمایشگاه مجازی</a>
          <a href="{root}resources.html">منابع و واژه‌نامه</a>
          <a href="{root}resources.html#copyright">یادداشت حق نشر</a>
          <a href="{root}resources.html#rules">قواعد استفاده</a>
        </div>
      </div>
    </div>
    <div class="container footer-bottom">
      <span>© {year} · ساخته‌شده برای یادگیری مسئولانه</span>
      <span class="footer-signal"><i></i> NO REAL TARGETS · NO LIVE EXPLOITS</span>
    </div>
  </footer>

  <script src="{root}assets/js/app.js" defer></script>
  <script src="{root}assets/js/artifacts.js" defer></script>
  <script src="{root}assets/js/labs.js" defer></script>
</body>
</html>
"""


def chapter_card(hex_id: str, ch: dict, root: str, index: int) -> str:
    tags = "".join(f"<span>{t}</span>" for t in ch["tags"])
    return f"""<a href="{href_for(root, hex_id)}" class="chapter-card tilt reveal accent-{ch['accent']}" style="--delay:{index * 70}ms">
        <span class="card-glow" aria-hidden="true"></span>
        <span class="card-top"><span class="hex" dir="ltr">{hex_id}</span><span class="card-icon" aria-hidden="true">{ICONS[hex_id]}</span></span>
        <h3>{ch['title']}</h3>
        <p>{ch['short']}</p>
        <span class="card-tags">{tags}</span>
        <span class="card-foot"><span class="en" dir="ltr">{ch['en']}</span><span class="card-arrow" aria-hidden="true">←</span></span>
      </a>"""


def chapter_cards(root: str) -> str:
    return "\n      ".join(chapter_card(h, c, root, i) for i, (h, c) in enumerate(CHAPTERS.items()))


def pager_card(root: str, data: tuple, direction: str) -> str:
    key, label, title, hex_id = data
    href = href_for(root, key)
    arrow = "→" if direction == "prev" else "←"
    cls = "pager-prev" if direction == "prev" else "pager-next"
    return f"""<a class="pager-card {cls}" href="{href}">
          <span class="pager-label"><span class="pager-arrow" aria-hidden="true">{arrow}</span>{label}</span>
          <strong>{title}</strong>
          <small dir="ltr">{hex_id}</small>
        </a>"""


def build_chapter(hex_id: str, ch: dict) -> None:
    root = "../"
    body_src = (SRC / f"{hex_id}.html").read_text(encoding="utf-8").replace("{{root}}", root)
    tags = "".join(f'<span class="chip">{t}</span>' for t in ch["tags"])
    body = f"""<main class="chapter-page accent-{ch['accent']}" data-chapter="{hex_id}">
    <section class="chapter-hero">
      <div class="chapter-hero-aura" aria-hidden="true"></div>
      <div class="container chapter-hero-grid">
        <div class="chapter-copy">
          <nav class="breadcrumbs reveal" aria-label="مسیر صفحه">
            <a href="{root}index.html">خانه</a><span aria-hidden="true">/</span><a href="{root}index.html#chapters">فصل‌ها</a><span aria-hidden="true">/</span><span dir="ltr">{hex_id}</span>
          </nav>
          <div class="eyebrow reveal"><span class="pulse"></span> CHAPTER <span dir="ltr">{hex_id}</span> / <span dir="ltr">{ch['en']}</span></div>
          <h1 class="reveal">{ch['title']}</h1>
          <p class="hero-lead reveal">{ch['lead']}</p>
          <div class="chapter-tags reveal">{tags}</div>
        </div>
        <div class="chapter-visual reveal">
          <div class="artifact-stage">
            <canvas class="artifact-canvas" data-artifact="{ch['artifact']}" data-accent="{ch['accent']}" role="img" aria-label="مجسمهٔ سه‌بعدی متحرک مربوط به فصل {ch['title']}"></canvas>
            <div class="artifact-hud hud-top"><span><i></i> 3D / LIVE</span><span dir="ltr">{hex_id}</span></div>
            <div class="artifact-hud hud-bottom"><span>DRAG TO ROTATE</span><span>SAFE LAB BUILD</span></div>
            <span class="artifact-corner c1" aria-hidden="true"></span>
            <span class="artifact-corner c2" aria-hidden="true"></span>
            <span class="artifact-corner c3" aria-hidden="true"></span>
            <span class="artifact-corner c4" aria-hidden="true"></span>
          </div>
        </div>
      </div>
    </section>

    <section class="chapter-wrap">
      <div class="container chapter-layout">
        <aside class="toc" aria-label="فهرست این فصل">
          <div class="toc-head"><span class="toc-dot"></span> در این فصل</div>
          <nav class="toc-nav" data-toc></nav>
          <a class="toc-lab-link" href="#lab"><span>آزمایشگاه فصل</span><span aria-hidden="true">↓</span></a>
        </aside>
        <div class="chapter-main">
          {body_src}
        </div>
      </div>
    </section>

    <section class="chapter-pager-section">
      <div class="container chapter-pager">
        {pager_card(root, ch['prev'], 'prev')}
        {pager_card(root, ch['next'], 'next')}
      </div>
    </section>
  </main>"""
    title = f"{ch['title']} ({hex_id})"
    desc = ch["lead"]
    out = shell(title, desc, body, root, active=hex_id, body_class="page-chapter")
    (OUT / "chapters").mkdir(parents=True, exist_ok=True)
    (OUT / "chapters" / f"{hex_id}.html").write_text(out, encoding="utf-8")


def build_simple(src_name: str, out_name: str, active: str, body_class: str) -> None:
    root = ""
    body = (SRC / src_name).read_text(encoding="utf-8")
    body = body.replace("{{root}}", root).replace("{{chapter_cards}}", chapter_cards(root))
    # page title / description are set inside the fragment via <!--TITLE:...--> header
    text = body
    title = SITE_NAME
    desc = "پروژهٔ آموزشی مستقل دربارهٔ امنیت تهاجمی، با آزمایشگاه شبیه‌سازی‌شده و محتوای فارسی."
    if text.startswith("<!--"):
        end = text.find("-->")
        header = text[4:end].strip()
        text = text[end + 3:].lstrip()
        for line in header.splitlines():
            if line.startswith("TITLE:"):
                title = line.split(":", 1)[1].strip()
            elif line.startswith("DESC:"):
                desc = line.split(":", 1)[1].strip()
    out = shell(title, desc, text, root, active=active, body_class=body_class)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / out_name).write_text(out, encoding="utf-8")


def bundle(parts: list[Path], out: Path, banner: str) -> None:
    chunks = [p.read_text(encoding="utf-8").rstrip() + "\n" for p in sorted(parts)]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(banner + "\n" + "\n".join(chunks), encoding="utf-8")


def bundle_assets() -> None:
    src = ROOT / "_src"
    bundle(
        list((src / "css").glob("*.css")),
        OUT / "assets" / "css" / "style.css",
        "/* Generated from _src/css by _build/build.py — edit the source parts, not this file. */",
    )
    bundle(
        list((src / "js").glob("labs-*.js")),
        OUT / "assets" / "js" / "labs.js",
        "/* Generated from _src/js/labs-*.js by _build/build.py — edit the source parts, not this file. */",
    )


def main() -> None:
    bundle_assets()
    for hex_id, ch in CHAPTERS.items():
        build_chapter(hex_id, ch)
    build_simple("index.html", "index.html", "home", "page-home")
    build_simple("lab.html", "lab.html", "lab", "page-lab")
    build_simple("resources.html", "resources.html", "resources", "page-resources")
    print(f"Built 11 pages in {OUT.relative_to(ROOT)}.")


if __name__ == "__main__":
    main()
