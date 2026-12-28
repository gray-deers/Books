#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static site builder for the Persian companion to
'The Web Application Hacker's Handbook, 2nd Edition'.

Reads the Persian Markdown translation units from _src_wahh/translation/00.md
through 21.md and writes a fully offline, RTL book site under
books/webapp-hackers-handbook/.

Layout and interaction model follow the Book 2 site (art-of-exploit-dev):
home page with 3D cover scene, roadmap/search, translation index, 22 reading
pages with sidebar/TOC/pager, a labs page and a resources page.
"""
import html
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import md2html  # noqa: E402

ROOT = HERE.parent
SRC = ROOT / "_src_wahh"
OUT = ROOT / "books" / "webapp-hackers-handbook"
TRANS_SRC = SRC / "translation"
TRANS_OUT = OUT / "translation"

BOOK = {
    "slug": "webapp-hackers-handbook",
    "title_fa": "راهنمای هکر برنامه‌های وب",
    "title_en": "The Web Application Hacker's Handbook",
    "edition_en": "2nd Edition",
    "subtitle_en": "Finding and Exploiting Security Flaws",
    "author_en": "Dafydd Stuttard & Marcus Pinto",
    "authors_fa": "دفید استوتارد و مارکوس پینتو",
}

PARTS = [
    {
        "n": 1,
        "fa": "مبانی و نقشه‌برداری",
        "en": "Foundations & Mapping",
        "desc": "پیش از حمله باید بدانی با چه چیزی روبه‌رو هستی: مدل امنیتی برنامه‌های وب، سازوکارهای دفاعی، فناوری‌های پایه و روش نقشه‌برداری از سطح حمله.",
        "units": ["01", "02", "03", "04"],
    },
    {
        "n": 2,
        "fa": "سازوکارهای برنامه",
        "en": "Application Mechanisms",
        "desc": "کنترل‌های سمت کاربر، احراز هویت، مدیریت نشست و کنترل دسترسی؛ ستون‌های اصلی دفاع که معمولاً ضعیف‌ترین حلقه‌های برنامه‌اند.",
        "units": ["05", "06", "07", "08"],
    },
    {
        "n": 3,
        "fa": "داده و منطق",
        "en": "Data & Logic",
        "desc": "ورودی کاربر کجا به داده، فرمان یا گردش‌کار تبدیل می‌شود؟ تزریق در مخازن داده، مؤلفه‌های پشتی و نقص‌های منطق برنامه.",
        "units": ["09", "10", "11"],
    },
    {
        "n": 4,
        "fa": "کاربران و خودکارسازی",
        "en": "Users & Automation",
        "desc": "حمله به کاربران از راه XSS و دیگر تکنیک‌های سمت مرورگر، و خودکارسازی هوشمندانهٔ حملات سفارشی برای هدف‌های واقعی.",
        "units": ["12", "13", "14"],
    },
    {
        "n": 5,
        "fa": "تکنیک‌های پیشرفته و روش‌شناسی",
        "en": "Advanced Techniques & Methodology",
        "desc": "افشای اطلاعات، برنامه‌های بومی، معماری و سرور، بازبینی کد منبع، جعبه‌ابزار و در نهایت روش‌شناسی کامل آزمون نفوذ.",
        "units": ["15", "16", "17", "18", "19", "20", "21"],
    },
]

UNITS = [
    {"u": "00", "n": 0, "fa": "مقدمه", "en": "Introduction", "part": 0,
     "tagline": "کتاب چه چیزی را پوشش می‌دهد و چطور از آن استفاده کنیم؟",
     "concepts": ["برنامه‌های وب", "امنیت کاربردی", "ساختار کتاب", "روش مطالعه"], "lab": None},
    {"u": "01", "n": 1, "fa": "امنیت (و ناامنی) برنامه‌های وب", "en": "Web Application (In)security", "part": 1,
     "tagline": "چرا برنامه‌های وب ناامن‌اند و مسئلهٔ اصلی امنیتی چیست؟",
     "concepts": ["سطح حمله", "ورودی کاربر", "مدیریت هویت", "چرخهٔ حیات داده"], "lab": None},
    {"u": "02", "n": 2, "fa": "سازوکارهای اصلی دفاعی", "en": "Core Defense Mechanisms", "part": 1,
     "tagline": "کنترل دسترسی، احراز هویت، مدیریت نشست و پردازش ورودی",
     "concepts": ["کنترل دسترسی", "احراز هویت", "مدیریت نشست", "مدیریت ورودی"], "lab": None},
    {"u": "03", "n": 3, "fa": "فناوری‌های برنامه‌های وب", "en": "Web Application Technologies", "part": 1,
     "tagline": "HTTP، کوکی‌ها، زبان‌های سمت سرور و کدگذاری داده‌ها",
     "concepts": ["HTTP", "کوکی", "سمت سرور", "کدگذاری داده"], "lab": None},
    {"u": "04", "n": 4, "fa": "نقشه‌برداری از برنامه", "en": "Mapping the Application", "part": 1,
     "tagline": "فهرست‌کردن محتوا، یافتن نقاط ورود و شناسایی فناوری‌ها",
     "concepts": ["کشف محتوا", "نقاط ورود", "فهرست‌کردن", "شناسایی فناوری"], "lab": None},
    {"u": "05", "n": 5, "fa": "دور زدن کنترل‌های سمت کاربر", "en": "Bypassing Client-Side Controls", "part": 2,
     "tagline": "چرا کنترل‌های مرورگر جای اعتبارسنجی سمت سرور را نمی‌گیرند",
     "concepts": ["کنترل سمت کاربر", "فیلد پنهان", "کوکی", "اعتبارسنجی سمت سرور"], "lab": "client"},
    {"u": "06", "n": 6, "fa": "حمله به احراز هویت", "en": "Attacking Authentication", "part": 2,
     "tagline": "ورود، ثبت‌نام، تغییر گذرواژه و بازیابی حساب",
     "concepts": ["احراز هویت", "گذرواژه", "شمارش کاربران", "جست‌وجوی فراگیر"], "lab": "auth"},
    {"u": "07", "n": 7, "fa": "حمله به مدیریت نشست", "en": "Attacking Session Management", "part": 2,
     "tagline": "توکن‌های نشست ضعیف، قابل پیش‌بینی و قابل ربایش",
     "concepts": ["نشست", "توکن نشست", "کوکی", "ربایش نشست"], "lab": None},
    {"u": "08", "n": 8, "fa": "حمله به کنترل‌های دسترسی", "en": "Attacking Access Controls", "part": 2,
     "tagline": "دسترسی افقی و عمودی، IDOR و دور زدن بررسی‌های دسترسی",
     "concepts": ["کنترل دسترسی", "IDOR", "دسترسی افقی", "دسترسی عمودی"], "lab": "idor"},
    {"u": "09", "n": 9, "fa": "حمله به مخازن داده", "en": "Attacking Data Stores", "part": 3,
     "tagline": "تزریق SQL، تزریق کور و حمله به NoSQL، XPath و LDAP",
     "concepts": ["تزریق SQL", "پایگاه داده", "تزریق کور", "NoSQL"], "lab": "sqli"},
    {"u": "10", "n": 10, "fa": "حمله به مؤلفه‌های پشت‌صحنه", "en": "Attacking Back-End Components", "part": 3,
     "tagline": "تزریق فرمان، پیمایش مسیر، درج فایل و حمله به مؤلفه‌های پشتی",
     "concepts": ["تزریق فرمان", "پیمایش مسیر", "درج فایل", "XML و SOAP"], "lab": None},
    {"u": "11", "n": 11, "fa": "حمله به منطق برنامه", "en": "Attacking Application Logic", "part": 3,
     "tagline": "وقتی گردش‌کار و قواعد کسب‌وکار، منطق نادرستی پیدا می‌کنند",
     "concepts": ["منطق برنامه", "گردش‌کار", "قواعد کسب‌وکار", "دور زدن مراحل"], "lab": None},
    {"u": "12", "n": 12, "fa": "حمله به کاربران: اسکریپت‌نویسی میان‌پایگاه (XSS)", "en": "Attacking Users: Cross-Site Scripting", "part": 4,
     "tagline": "XSS بازتابی، ذخیره‌شده و DOM؛ بافت‌ها و کدگذاری",
     "concepts": ["XSS", "XSS ذخیره‌شده", "XSS بازتابی", "XSS مبتنی بر DOM"], "lab": "xss"},
    {"u": "13", "n": 13, "fa": "حمله به کاربران: سایر تکنیک‌ها", "en": "Attacking Users: Other Techniques", "part": 4,
     "tagline": "CSRF، کلیک‌ربایی، تزریق هدر و حمله‌های سمت مرورگر",
     "concepts": ["CSRF", "کلیک‌ربایی", "هم‌مبدأ", "تزریق هدر"], "lab": None},
    {"u": "14", "n": 14, "fa": "خودکارسازی حملات سفارشی", "en": "Automating Customized Attacks", "part": 4,
     "tagline": "خودکارسازی درخواست‌ها، کدگذاری، محدودیت نرخ و CAPTCHA",
     "concepts": ["خودکارسازی", "اسکریپت‌نویسی", "کدگذاری", "CAPTCHA"], "lab": None},
    {"u": "15", "n": 15, "fa": "بهره‌برداری از افشای اطلاعات", "en": "Exploiting Information Disclosure", "part": 5,
     "tagline": "بهره‌برداری از پیام‌های خطا، تفاوت پاسخ‌ها و کانال‌های جانبی",
     "concepts": ["افشای اطلاعات", "پیام خطا", "کانال جانبی", "استنتاج"], "lab": None},
    {"u": "16", "n": 16, "fa": "حمله به برنامه‌های بومی کامپایل‌شده", "en": "Attacking Native Compiled Applications", "part": 5,
     "tagline": "سرریز بافر، آسیب‌پذیری قالب رشته و مؤلفه‌های بومی",
     "concepts": ["کد بومی", "سرریز بافر", "قالب رشته", "حافظه"], "lab": None},
    {"u": "17", "n": 17, "fa": "حمله به معماری برنامه", "en": "Attacking Application Architecture", "part": 5,
     "tagline": "لایه‌بندی، مؤلفه‌های مشترک، جداسازی و جعبهٔ شنی",
     "concepts": ["معماری برنامه", "لایه‌بندی", "مؤلفه‌های مشترک", "جعبهٔ شنی"], "lab": None},
    {"u": "18", "n": 18, "fa": "حمله به سرور برنامه", "en": "Attacking the Application Server", "part": 5,
     "tagline": "پیکربندی سرور، میزبانی مشترک و نشتی اطلاعات",
     "concepts": ["سرور برنامه", "پیکربندی", "میزبانی مشترک", "دسترسی"], "lab": None},
    {"u": "19", "n": 19, "fa": "یافتن آسیب‌پذیری‌ها در کد منبع", "en": "Finding Vulnerabilities in Source Code", "part": 5,
     "tagline": "بازبینی کد، الگوهای ناامن و ردیابی داده‌ها",
     "concepts": ["کد منبع", "بازبینی کد", "الگوی ناامن", "ردیابی داده"], "lab": None},
    {"u": "20", "n": 20, "fa": "جعبه‌ابزار هکر برنامه‌های وب", "en": "A Web Application Hacker’s Toolkit", "part": 5,
     "tagline": "پروکسی، مرورگر، اسکنر و ابزارهای روزمرهٔ آزمون نفوذ",
     "concepts": ["پروکسی", "اسکنر", "مرورگر", "جعبه‌ابزار"], "lab": None},
    {"u": "21", "n": 21, "fa": "روش‌شناسی هکر برنامه‌های وب", "en": "A Web Application Hacker’s Methodology", "part": 5,
     "tagline": "از کشف و نقشه‌برداری تا بهره‌برداری، گزارش و پاک‌سازی",
     "concepts": ["روش‌شناسی", "نقشه‌برداری", "آزمون نفوذ", "گزارش"], "lab": None},
]

UNIT_BY_U = {u["u"]: u for u in UNITS}
PART_BY_N = {p["n"]: p for p in PARTS}
UNIT_ORDER = [u["u"] for u in UNITS]

LABS = {
    "client": {
        "lid": "lab-client", "n": 1, "unit": "05",
        "name": "دستکاری قیمت سمت کاربر",
        "desc": "در فیلد قیمتی که در سمت مرورگر قرار دارد دست ببر و ببین سرورِ بدون اعتبارسنجی دوباره چه پاسخی می‌دهد.",
        "learn": "تفاوت کنترل سمت کاربر و اعتبارسنجی سمت سرور؛ هر داده‌ای که از مرورگر می‌آید قابل دستکاری است و سرور باید خودش آن را بررسی کند.",
        "hint": "قیمت اصلی ۲۴۹٬۰۰۰ است. آن را به ۱۰۰ تغییر بده و «اعتبارسنجی سمت سرور» را یک بار روشن و یک بار خاموش امتحان کن.",
    },
    "auth": {
        "lid": "lab-auth", "n": 2, "unit": "06",
        "name": "شمارش نام کاربری",
        "desc": "پیام‌های خطای ورود را با هم مقایسه کن و ببین چگونه اختلاف کوچک در پیام‌ها وجود حساب‌ها را افشا می‌کند.",
        "learn": "یکسان‌سازی پاسخ‌های خطا، محدودکردن تلاش‌ها و طراحی جریان بازیابی حساب برای جلوگیری از شمارش کاربران.",
        "hint": "با admin و رمز اشتباه تست کن، سپس نام کاربری ناموجود مثل nobody را امتحان کن و بعد «پیام یکسان» را روشن کن. برای دیدن ورود موفق: admin / letmein.",
    },
    "idor": {
        "lid": "lab-idor", "n": 3, "unit": "08",
        "name": "شناسهٔ شیء مستقیم (IDOR)",
        "desc": "با تغییر شناسهٔ فاکتور در درخواست، به منبع کاربر دیگری دست پیدا کن؛ سپس بررسی مالکیت را در سرور روشن کن.",
        "learn": "کنترل دسترسی باید در سمت سرور و بر پایهٔ مالکیت واقعی منبع انجام شود، نه فقط با پنهان‌کردن یا غیرقابل‌حدس‌کردن شناسه.",
        "hint": "فاکتور خودت 1003 است. شناسهٔ 1004 را امتحان کن، سپس «بررسی مالکیت» را روشن کن و دوباره همان درخواست را بفرست.",
    },
    "sqli": {
        "lid": "lab-sqli", "n": 4, "unit": "09",
        "name": "شبیه‌ساز تزریق SQL",
        "desc": "یک ورودی نام کاربری بساز که شرط WHERE را دور بزند و همهٔ ردیف‌های جدول کاربران را برگرداند.",
        "learn": "اینکه چگونه رشتهٔ ورودی می‌تواند منطق SQL را تغییر دهد و چرا پارامتردهی و پرس‌وجوهای آماده راه‌حل اصلی‌اند.",
        "hint": "اول admin را جست‌وجو کن تا پرس‌وجوی سالم را ببینی؛ سپس ورودی «' OR '1'='1» را امتحان کن.",
    },
    "xss": {
        "lid": "lab-xss", "n": 5, "unit": "12",
        "name": "کدگذاری خروجی در بافت‌های مختلف",
        "desc": "یک payload را در بافت‌های HTML، ویژگی، جاوااسکریپت و URL ببین و خروجی خام را با خروجی کدگذاری‌شده مقایسه کن.",
        "learn": "کدگذاری خروجی باید متناسب با بافت مقصد باشد؛ یک کدگذاری واحد برای همهٔ بافت‌ها کافی نیست و برخی بافت‌ها قواعد سخت‌گیرانه‌تری دارند.",
        "hint": "payload پیش‌فرض را ببین، سپس بافت را عوض کن و مثلاً یک مقدار شامل کوتیشن یا علامت کوچک‌تر را امتحان کن.",
    },
}
LAB_ORDER = ["client", "auth", "idor", "sqli", "xss"]

GLOSSARY = [
    ("برنامهٔ وب", "Web Application", "برنامه‌ای که از طریق مرورگر وب با یک سرور ارتباط می‌گیرد و داده‌ها و کارکردهایش را به‌صورت پویا ارائه می‌کند."),
    ("آسیب‌پذیری", "Vulnerability", "ضعف در طراحی، پیاده‌سازی یا پیکربندی که به مهاجم امکان می‌دهد به رفتار ناخواسته‌ای دست پیدا کند."),
    ("بهره‌برداری", "Exploit", "روش یا ورودی مشخصی که از یک آسیب‌پذیری برای رسیدن به اثر دلخواه مهاجم استفاده می‌کند."),
    ("سطح حمله", "Attack Surface", "مجموعهٔ همهٔ نقاط ورود، قابلیت‌ها و مؤلفه‌هایی که یک مهاجم می‌تواند با آن‌ها تعامل کند."),
    ("نقشه‌برداری", "Mapping", "فرایند کشف محتوا، قابلیت‌ها، نقاط ورود و فناوری‌های یک برنامه پیش از شروع آزمون."),
    ("ورودی کاربر", "User Input", "هر داده‌ای که از سمت کاربر یا مرورگر به برنامه می‌رسد؛ برنامه باید آن را نامعتمد بداند."),
    ("اعتبارسنجی سمت سرور", "Server-Side Validation", "بررسی داده در سرور به‌عنوان مرجع نهایی؛ اعتبارسنجی سمت مرورگر به‌تنهایی هرگز کافی نیست."),
    ("کنترل دسترسی", "Access Control", "مجموعهٔ قواعدی که تعیین می‌کند هر کاربر مجاز به دیدن یا انجام چه کاری است."),
    ("احراز هویت", "Authentication", "فرایند تأیید هویت کاربر؛ معمولاً با نام کاربری و گذرواژه یا سازوکارهای قوی‌تر انجام می‌شود."),
    ("مدیریت نشست", "Session Management", "سازوکارهایی که برنامه با آن‌ها وضعیت یک کاربر را در میان چند درخواست بی‌حالت HTTP نگه می‌دارد."),
    ("توکن نشست", "Session Token", "شناسهٔ یکتایی که برنامه به کاربر می‌دهد تا درخواست‌های بعدی او را بشناسد؛ باید غیرقابل پیش‌بینی و محافظت‌شده باشد."),
    ("IDOR", "Insecure Direct Object Reference", "شناسهٔ شیء مستقیم و ناامن؛ زمانی رخ می‌دهد که برنامه برای دسترسی به منبع فقط به شناسهٔ ارسالی کاربر تکیه کند."),
    ("تزریق SQL", "SQL Injection", "جاگذاری ورودی مهاجم در پرس‌وجوی SQL به‌گونه‌ای که ساختار پرس‌وجو تغییر کند و نتیجهٔ ناخواسته بدهد."),
    ("تزریق کور", "Blind SQL Injection", "نوعی تزریق SQL که در آن نتیجهٔ پرس‌وجو مستقیم نمایش داده نمی‌شود و مهاجم از تفاوت پاسخ‌ها یا تأخیرها استفاده می‌کند."),
    ("تزریق فرمان", "OS Command Injection", "تزریق داده به فرمان سیستم‌عامل در برنامه‌ای که ورودی کاربر را بدون پاک‌سازی به پوسته یا خط فرمان می‌فرستد."),
    ("پیمایش مسیر", "Path Traversal", "دستکاری مسیر فایل با دنباله‌هایی مانند ../ برای خواندن یا نوشتن فایل‌های خارج از پوشهٔ مجاز."),
    ("XSS", "Cross-Site Scripting", "اجرای اسکریپت در مرورگر کاربر دیگر از طریق خروجی کدگذاری‌نشدهٔ برنامه."),
    ("XSS ذخیره‌شده", "Stored XSS", "نوعی XSS که در آن payload در سرور ذخیره و بعداً برای کاربران دیگر نمایش داده می‌شود."),
    ("XSS بازتابی", "Reflected XSS", "نوعی XSS که در آن payload در پاسخ همان درخواست بازتاب می‌یابد و معمولاً از طریق پیوند آلوده اجرا می‌شود."),
    ("CSRF", "Cross-Site Request Forgery", "وادارکردن مرورگر کاربر قربانی به ارسال درخواستی معتبر به برنامه‌ای که در آن وارد شده است."),
    ("کلیک‌ربایی", "Clickjacking", "پوشاندن عناصر نامرئی روی صفحهٔ کاربر تا او ناخواسته روی دکمه یا پیوندی هدف کلیک کند."),
    ("هم‌مبدأ", "Same-Origin Policy", "قاعدهٔ امنیتی مرورگر که دسترسی اسکریپت یک مبدأ به منابع مبدأ دیگر را محدود می‌کند."),
    ("شمارش کاربران", "Username Enumeration", "کشف اینکه کدام نام‌های کاربری در برنامه وجود دارند، مثلاً از راه تفاوت پیام‌های خطای ورود."),
    ("جست‌وجوی فراگیر", "Brute-Force Attack", "آزمودن نظام‌مند تعداد زیادی رمز یا فضای جواب برای یافتن مقدار درست."),
    ("پروکسی رهگیر", "Intercepting Proxy", "ابزاری که ترافیک میان مرورگر و سرور را می‌بیند و امکان بازبینی و تغییر درخواست‌ها و پاسخ‌ها را می‌دهد."),
    ("کدگذاری خروجی", "Output Encoding", "تبدیل داده پیش از قرارگرفتن در HTML، ویژگی، جاوااسکریپت یا URL تا به‌عنوان کد تفسیر نشود."),
    ("افشای اطلاعات", "Information Disclosure", "نشت اطلاعات حساس یا مفید از راه پیام‌های خطا، سرآیندها، تفاوت پاسخ‌ها یا فایل‌های عمومی."),
    ("امنیت با مبهم‌سازی", "Security by Obscurity", "تکیه بر پنهان‌کاری جزئیات برای امنیت؛ به‌تنهایی کافی نیست و باید با کنترل‌های واقعی همراه شود."),
    ("روش‌شناسی", "Methodology", "رویهٔ ساخت‌یافته و گام‌به‌گام برای انجام یک آزمون نفوذ کامل و قابل تکرار."),
]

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
        "chip": '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
        "shield": '<path d="M12 3 5 6v5c0 4.5 3 8 7 10 4-2 7-5.5 7-10V6z"/><path d="m9 12 2 2 4-4"/>',
        "code": '<path d="m9 7-5 5 5 5M15 7l5 5-5 5"/>',
        "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.2 3 14.8 0 18M12 3c-3 3.2-3 14.8 0 18"/>',
    }
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            f'{paths.get(name, "")}</svg>')


def globe_svg(cls="dna-mark"):
    return (f'<svg class="{cls}" viewBox="0 0 32 32" fill="none" aria-hidden="true">'
            '<rect x="3" y="4.5" width="26" height="20.5" rx="4.5" stroke="currentColor" stroke-width="2.1"/>'
            '<path d="M3 10.5h26" stroke="currentColor" stroke-width="2.1"/>'
            '<circle cx="7.2" cy="7.6" r="1" fill="currentColor"/><circle cx="10.6" cy="7.6" r="1" fill="currentColor"/>'
            '<circle cx="17" cy="18.2" r="5.3" stroke="currentColor" stroke-width="1.7"/>'
            '<path d="M11.8 18.2h10.4M17 12.9c2.6 2.8 2.6 7.8 0 10.6M17 12.9c-2.6 2.8-2.6 7.8 0 10.6" stroke="currentColor" stroke-width="1.35"/>'
            '<path d="m21.2 21.8 3.6 3.6" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/>'
            '</svg>')


# --------------------------------------------------------------------------
# Source Markdown helpers
# --------------------------------------------------------------------------
def available_units():
    out = []
    for uid in UNIT_ORDER:
        p = TRANS_SRC / f"{uid}.md"
        if p.exists() and len(p.read_text(encoding="utf-8").split()) >= 200:
            out.append(uid)
    return out


def read_md(uid):
    return (TRANS_SRC / f"{uid}.md").read_text(encoding="utf-8")


def reading_minutes(text):
    return max(1, round(len(text.split()) / 170))


def unit_label(uid):
    u = UNIT_BY_U[uid]
    if uid == "00":
        return "مقدمه", "Introduction"
    return f"فصل {fa2(u['n'])} · {u['fa']}", f"Chapter {u['n']} · {u['en']}"


def toc_list(heads):
    """Nested TOC markup from md2html headings [(level, id, text)]."""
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
<html lang="fa" dir="rtl" data-theme="dark">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(full_title)}</title>
  <meta name="description" content="{e(desc)}">
  <meta name="author" content="gray-deer">
  <meta name="theme-color" content="#130b18">
  <meta property="og:title" content="{e(full_title)}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:type" content="website">
  <link rel="icon" href="{root}assets/img/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{root}assets/css/style.css">
  <script>document.documentElement.classList.add("js");try{{var t=localStorage.getItem("wahh-theme");if(t==="dark"||t==="light")document.documentElement.dataset.theme=t;}}catch(err){{}}</script>
</head>
<body class="{body_class}">
  <a class="skip-link" href="#main">پرش به محتوای اصلی</a>
  <div class="paper-bg" aria-hidden="true"></div>
  <div class="read-progress" aria-hidden="true"><i id="readBar"></i></div>

  <header class="site-head" id="siteHead">
    <div class="container head-inner">
      <a class="brand" href="{root}index.html" aria-label="{e(BOOK['title_fa'])} — خانهٔ کتاب">
        <span class="brand-mark">{globe_svg("dna-mark")}</span>
        <span class="brand-text">
          <b>{e(BOOK['title_fa'])}</b>
          <small lang="en" dir="ltr">WEB APP HACKER’S HANDBOOK · FA</small>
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
          <span class="brand-mark">{globe_svg("dna-mark")}</span>
          <span class="brand-text"><b>{e(BOOK['title_fa'])}</b><small lang="en" dir="ltr">TRANSLATION &amp; STUDY GUIDE</small></span>
        </a>
        <p>ترجمهٔ فارسی و راهنمای مطالعهٔ کتاب <span lang="en" dir="ltr">The Web Application Hacker’s Handbook, 2nd Edition</span> نوشتهٔ <span lang="en" dir="ltr">Dafydd Stuttard &amp; Marcus Pinto</span>. صفحهٔ دوم فایل PDF منبع می‌گوید این کتاب برای استفادهٔ عمومی و کاملاً رایگان منتشر شده است؛ این ترجمه با ذکر نام نویسندگان و برای مطالعهٔ آموزشی عرضه می‌شود و حق نشر اثر اصلی از آنِ نویسندگان و ناشر است. آزمایشگاه‌ها صرفاً شبیه‌سازی مرورگری و آفلاین‌اند.</p>
      </div>
      <div class="foot-col">
        <h3>مسیرهای کتاب</h3>
        <a href="{root}index.html">خانهٔ کتاب</a>
        <a href="{root}translation/index.html">ترجمهٔ کامل کتاب</a>
        <a href="{root}index.html#roadmap">نقشهٔ راه ۵ بخش</a>
        <a href="{root}labs.html">۵ آزمایشگاه تعاملی</a>
        <a href="{root}resources.html">منابع و واژه‌نامه</a>
      </div>
      <div class="foot-col">
        <h3>یادآوری</h3>
        <p class="foot-note">نویسندگان کتاب <span lang="en" dir="ltr">Dafydd Stuttard</span> و <span lang="en" dir="ltr">Marcus Pinto</span> هستند. آنچه در این سایت می‌خوانی ترجمهٔ فارسی با کمک ابزارهای ترجمهٔ ماشینی است، نه اثری رسمی یا مورد تأیید نویسندگان یا ناشر. آزمایشگاه‌ها شبیه‌سازی سمت مرورگر و بدون هیچ هدف واقعی‌اند؛ تمرین واقعی فقط با مجوز و در محیط مجاز.</p>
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
    lab = LABS.get(u["lab"]) if u["lab"] else None
    part = PART_BY_N.get(u["part"])
    lab_badge = f'<span class="ch-lab">{icon("flask", "ico")} آزمایشگاه</span>' if lab else ""
    search = " ".join([
        u["fa"], u["en"], u["tagline"], " ".join(u["concepts"]),
        (part["fa"] + " " + part["en"]) if part else "مقدمه Introduction",
    ]).lower()
    return (
        f'<a class="ch-card reveal" href="translation/{u["u"]}.html" '
        f'data-chapter="{u["u"]}" data-search="{e(search)}" data-has-lab="{1 if lab else 0}" style="--d:{delay}ms">'
        f'<span class="ch-no">{fa2(u["n"])}</span>'
        f'<div class="ch-body"><h3>{e(u["fa"])}</h3>'
        f'<p class="ch-en" lang="en" dir="ltr">{e(u["en"])}</p>'
        f'<p class="ch-tag">{e(u["tagline"])}</p></div>'
        f'<div class="ch-meta"><span class="ch-trans">ترجمهٔ کامل</span>{lab_badge}<span class="ch-state">خوانده‌شده</span></div>'
        f'</a>'
    )


def render_home():
    intro = UNIT_BY_U["00"]
    intro_block = (
        '<section class="part-block" data-part="0" aria-labelledby="part-0">'
        '<header class="part-head reveal">'
        '<span class="part-no">شروع</span>'
        '<div class="part-title"><h2 id="part-0">مقدمه</h2>'
        '<p class="part-en" lang="en" dir="ltr">Introduction</p></div>'
        '<p class="part-desc">کتاب با مقدمه‌ای دربارهٔ هدف، مخاطبان، ساختار و روش مطالعه آغاز می‌شود؛ سپس فصل‌های ۱ تا ۲۱ در پنج بخش موضوعی دنبال می‌شوند.</p>'
        '</header>'
        f'<div class="chapter-grid">{unit_card(intro)}</div>'
        '</section>'
    )
    part_html = []
    for p in PARTS:
        cards = [unit_card(UNIT_BY_U[uid], i * 40) for i, uid in enumerate(p["units"])]
        part_html.append(
            f'<section class="part-block" data-part="{p["n"]}" aria-labelledby="part-{p["n"]}">'
            f'<header class="part-head reveal">'
            f'<span class="part-no">بخش {fa2(p["n"])}</span>'
            f'<div class="part-title"><h2 id="part-{p["n"]}">{e(p["fa"])}</h2>'
            f'<p class="part-en" lang="en" dir="ltr">{e(p["en"])}</p></div>'
            f'<p class="part-desc">{e(p["desc"])}</p>'
            f'</header>'
            f'<div class="chapter-grid">{"".join(cards)}</div>'
            f'</section>'
        )

    body = f"""
    <!-- HERO -->
    <section class="hero">
      <div class="container hero-grid">
        <div class="hero-copy">
          <div class="eyebrow"><span class="pulse"></span> PERSIAN TRANSLATION + STUDY GUIDE<span class="eyebrow-more"> · 2ND EDITION · 5 PARTS / 21 CHAPTERS</span></div>
          <h1>راهنمای هکر <span class="grad">برنامه‌های وب</span></h1>
          <p class="hero-en" lang="en" dir="ltr">{e(BOOK['title_en'])} — {e(BOOK['edition_en'])}</p>
          <p class="hero-sub-en" lang="en" dir="ltr">{e(BOOK['subtitle_en'])}</p>
          <p class="hero-lead">ترجمهٔ فارسی کتاب کلاسیک دفید استوتارد و مارکوس پینتو دربارهٔ یافتن و بهره‌برداری از آسیب‌پذیری‌های برنامه‌های وب؛ از مبانی HTTP و نقشه‌برداری از برنامه تا احراز هویت، نشست، کنترل دسترسی، تزریق، XSS، بازبینی کد منبع و روش‌شناسی کامل آزمون نفوذ. در کنار ترجمه، پنج آزمایشگاه تعاملی مرورگری و منابع فارسی هم در دسترس است.</p>
          <p class="hero-author">نویسندگان کتاب: <b lang="en" dir="ltr">{e(BOOK['author_en'])}</b> <span>·</span> <span>ترجمهٔ فارسی برای مطالعهٔ آموزشی + آزمایشگاه‌های مرورگری</span></p>
          <div class="hero-cta">
            <a class="btn btn-crimson" href="translation/00.html">شروع ترجمه از مقدمه {icon("arrow", "ico")}</a>
            <a class="btn btn-ink js-continue" href="translation/00.html" hidden>ادامهٔ مطالعه</a>
            <a class="btn btn-ghost" href="translation/index.html">{icon("book", "ico")} یادداشت منبع و فهرست ترجمه</a>
            <a class="btn btn-ghost" href="labs.html">{icon("flask", "ico")} آزمایشگاه‌های تعاملی</a>
          </div>
          <dl class="hero-stats">
            <div><dt>PARTS</dt><dd><b>۵</b><span>بخش</span></dd></div>
            <div><dt>CHAPTERS</dt><dd><b>۲۱</b><span>فصل</span></dd></div>
            <div><dt>LABS</dt><dd><b>۵</b><span>آزمایشگاه</span></dd></div>
            <div><dt>UNITS</dt><dd><b>۲۲</b><span>واحد مطالعه</span></dd></div>
          </dl>
        </div>

        <div class="hero-art" aria-label="جلد کتاب راهنمای هکر برنامه‌های وب">
          <div class="art-orbit orbit-a" aria-hidden="true"></div>
          <div class="art-orbit orbit-b" aria-hidden="true"></div>
          <div class="wahh-scene">
            <div class="wahh-globe" aria-hidden="true"></div>
            <span class="wahh-ticket" lang="en" dir="ltr" aria-hidden="true">GET /admin HTTP/1.1</span>
            <div class="cover3d" data-tilt>
              <div class="cover3d-inner">
                <img src="assets/img/cover.jpg" alt="جلد کتاب The Web Application Hacker’s Handbook, 2nd Edition نوشتهٔ Dafydd Stuttard و Marcus Pinto" width="795" height="1000">
                <span class="cover-edge" aria-hidden="true"></span>
              </div>
              <span class="float-tag tag-1">۵ بخش · ۲۱ فصل</span>
              <span class="float-tag tag-2">ترجمهٔ کامل فارسی</span>
            </div>
            <div class="wahh-window" aria-hidden="true">
              <div class="wahh-window-bar"><i></i><i></i><i></i><span class="wahh-window-url">https://target.example/account?id=1004</span></div>
              <div class="wahh-window-body">
                <div><span class="k">GET</span> /account?id=<span class="b">1004</span> <span class="k">HTTP/1.1</span></div>
                <div><span class="k">Cookie:</span> <span class="s">SESSION=…</span></div>
                <div><span class="k">HTTP/1.1</span> <span class="b">200 OK</span></div>
                <div><span class="s">{"{ \"owner\": \"someone-else\", \"debug\": true }"}</span></div>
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
          <p class="progress-num"><b data-progress-count>۰</b><span>از ۲۲ واحد</span></p>
        </div>
        <div class="progress-track" role="progressbar" aria-label="پیشرفت مطالعه" aria-valuemin="0" aria-valuemax="22" aria-valuenow="0" data-progress-track><i data-progress-bar></i></div>
        <p class="progress-hint" data-progress-hint>هنوز واحدی را علامت نزده‌ای؛ با مقدمه شروع کن و هر بخش را که تمام کردی علامت بزن.</p>
      </div>
      <aside class="safety-card reveal" style="--d:80ms">
        <span class="mini-kicker">SOURCE NOTE / یادداشت منبع</span>
        <h2>ترجمهٔ فارسی با ذکر نام نویسندگان</h2>
        <p>صفحهٔ دوم فایل PDF منبع می‌گوید: «This book has been published for public use, completely free of charge.» این ترجمه با ذکر نام <b lang="en" dir="ltr">Dafydd Stuttard</b> و <b lang="en" dir="ltr">Marcus Pinto</b> و فقط برای مطالعهٔ آموزشی عرضه می‌شود؛ ادعای اجازهٔ صریح ترجمه وجود ندارد و حق نشر اثر اصلی از آنِ نویسندگان و ناشر است. آزمایشگاه‌ها شبیه‌سازی سمت مرورگر و بدون هیچ هدف واقعی‌اند.</p>
      </aside>
    </section>

    <!-- ROADMAP -->
    <section class="roadmap" id="roadmap">
      <div class="container">
        <div class="section-head reveal">
          <div>
            <div class="eyebrow"><span class="pulse"></span> ROADMAP / نقشهٔ راه</div>
            <h2>پنج بخش، ۲۱ فصل، یک مسیر پیوسته</h2>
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
          <span class="search-count" data-search-count>۲۲ واحد</span>
        </div>
        <p class="empty-search" data-empty-search hidden>واحدی با این مشخصات پیدا نشد. عبارت دیگری امتحان کن یا پالایش را روی «همه» بگذار.</p>

        <div class="parts" data-parts>
          {intro_block}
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
        <article class="method-card reveal"><span class="method-no">۰۱</span><h3>ترجمه را بخوان</h3><p>هر واحد را از متن فارسی بخوان، سرعنوان‌ها و نمونه‌کدها را دنبال کن و پس از پایان آن را «خوانده‌شده» علامت بزن تا مسیر ادامه پیدا کند.</p></article>
        <article class="method-card reveal" style="--d:70ms"><span class="method-no">۰۲</span><h3>آزمایشگاه را تمرین کن</h3><p>پنج آزمایشگاه مرورگری، مفاهیم دستکاری سمت کاربر، شمارش کاربران، IDOR، تزریق SQL و کدگذاری خروجی XSS را بی‌خطر و دیداری تمرین می‌دهند.</p></article>
        <article class="method-card reveal" style="--d:140ms"><span class="method-no">۰۳</span><h3>واژه‌نامه و منابع را ببین</h3><p>در صفحهٔ منابع، واژه‌نامهٔ فارسی، اطلس ۲۲ واحد و چک‌لیست کوتاه روش‌شناسی را مرور کن تا تصویر کلی کتاب در ذهنت جمع شود.</p></article>
        <article class="method-card reveal" style="--d:210ms"><span class="method-no">۰۴</span><h3>مسئولانه به کار ببر</h3><p>همه‌چیز اینجا آموزشی و آفلاین است. هر تمرین واقعی را فقط در محیط آزمایشگاهی مجاز، روی هدف‌های خودت یا با مجوز کتبی انجام بده و افشای هماهنگ را رعایت کن.</p></article>
      </div>
    </section>

    <!-- CTA -->
    <section class="container cta-band">
      <div class="cta-panel reveal">
        <div>
          <span class="mini-kicker">READY / آماده‌ای؟</span>
          <h2>از مقدمه شروع کن و مسیر ۲۲ واحدی را باز کن</h2>
          <p>ابتدا مقدمه را بخوان تا با ساختار کتاب و روش مطالعه آشنا شوی؛ سپس فصل‌های ۱ تا ۴ را برای ساختن پایه‌های امنیتی و نقشه‌برداری از برنامه دنبال کن.</p>
        </div>
        <div class="cta-actions">
          <a class="btn btn-crimson" href="translation/00.html">شروع از مقدمه {icon("arrow", "ico")}</a>
          <a class="btn btn-ghost" href="translation/index.html#toc">فهرست کامل ترجمه</a>
        </div>
      </div>
    </section>
    <script type="application/json" id="translatedUnits">{json.dumps(available_units())}</script>
    """
    desc = ("ترجمهٔ فارسی و راهنمای مطالعهٔ کتاب The Web Application Hacker's Handbook, 2nd Edition نوشتهٔ "
            "Dafydd Stuttard و Marcus Pinto؛ ۵ بخش، ۲۱ فصل، ۵ آزمایشگاه تعاملی و منابع فارسی. "
            "ترجمه با ذکر نام نویسندگان و بر پایهٔ یادداشت استفادهٔ عمومی صفحهٔ دوم PDF منبع عرضه می‌شود.")
    return shell("", "", desc, body, active="home", body_class="page-home")


# --------------------------------------------------------------------------
# Translation index + sidebar + unit pages
# --------------------------------------------------------------------------
def sidebar_index(root, current=None):
    idx_cls = ' class="current" aria-current="page"' if current == "index" else ""
    intro_cls = ' class="current" aria-current="page"' if current == "00" else ""
    blocks = []
    for p in PARTS:
        links = []
        for uid in p["units"]:
            u = UNIT_BY_U[uid]
            cls = ' class="current" aria-current="page"' if uid == current else ""
            links.append(
                f'<a href="{root}{uid}.html"{cls}><span class="side-no">{fa2(u["n"])}</span>'
                f'<span>{e(u["fa"])}</span></a>'
            )
        blocks.append(
            f'<p class="side-label">بخش {fa2(p["n"])} · {e(p["fa"])}</p>'
            f'<nav class="side-nav">{"".join(links)}</nav>'
        )
    return (
        '<aside class="chapter-side translation-side"><details class="side-details" open>'
        '<summary><span>فهرست ترجمهٔ کامل</span><span class="side-count">۲۲ واحد</span></summary>'
        '<p class="side-label">شروع</p><nav class="side-nav">'
        f'<a href="{root}index.html"{idx_cls}><span class="side-no">§</span><span>یادداشت منبع و فهرست</span></a>'
        f'<a href="{root}00.html"{intro_cls}><span class="side-no">۰۰</span><span>مقدمه</span></a>'
        '</nav>'
        f'{"".join(blocks)}'
        '<p class="side-label">مسیرهای دیگر</p><nav class="side-nav">'
        f'<a href="{root}../index.html"><span class="side-no">⌂</span><span>خانهٔ کتاب و نقشهٔ راه</span></a>'
        f'<a href="{root}../labs.html"><span class="side-no">⚗</span><span>۵ آزمایشگاه تعاملی</span></a>'
        f'<a href="{root}../resources.html"><span class="side-no">☰</span><span>منابع و واژه‌نامه</span></a>'
        '</nav></details></aside>'
    )


def part_banner(p):
    return f"""
    <section class="part-banner reveal" aria-label="آغاز بخش {fa2(p['n'])}">
      <div class="part-banner-no"><span>PART</span><b>{fa2(p['n'])}</b></div>
      <div class="part-banner-body">
        <p class="part-banner-en" lang="en" dir="ltr">Part {p['n']} · {e(p['en'])}</p>
        <h2>بخش {fa2(p['n'])} · {e(p['fa'])}</h2>
        <p class="part-banner-desc">{e(p['desc'])}</p>
      </div>
    </section>"""


def credit_box():
    return f"""
    <aside class="credit-box reveal" aria-label="اعتبار و یادداشت منبع">
      <div class="credit-mark">{globe_svg("dna-mark")}</div>
      <div>
        <span class="mini-kicker">CREDIT &amp; SOURCE NOTE / اعتبار و یادداشت منبع</span>
        <h2>ترجمهٔ فارسی با ذکر نام نویسندگان</h2>
        <p>نویسندگان کتاب <b lang="en" dir="ltr">{e(BOOK['author_en'])}</b> هستند. صفحهٔ دوم فایل PDF منبع می‌گوید: «این کتاب برای استفادهٔ عمومی و کاملاً رایگان منتشر شده است.» این ترجمه با ذکر نام نویسندگان و فقط برای مطالعهٔ آموزشی عرضه می‌شود؛ ادعای اجازهٔ صریح ترجمه وجود ندارد و حق نشر اثر اصلی، جلد و مطالب آن از آنِ نویسندگان و ناشر است.</p>
        <p class="credit-en" lang="en" dir="ltr">“This book has been published for public use, completely free of charge.”</p>
      </div>
    </aside>"""


def pager_html(root, uid):
    idx = UNIT_ORDER.index(uid)
    if idx > 0:
        pu = UNIT_ORDER[idx - 1]
        pl, pe = unit_label(pu)
        prev = (f"{root}{pu}.html", pl, pe)
    else:
        prev = (f"{root}index.html", "یادداشت منبع و فهرست", "Front matter & contents")
    if idx < len(UNIT_ORDER) - 1:
        nu = UNIT_ORDER[idx + 1]
        nl, ne = unit_label(nu)
        nxt = (f"{root}{nu}.html", nl, ne)
    else:
        nxt = (f"{root}../labs.html", "آزمایشگاه‌های تعاملی", "5 browser labs")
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
    label = u["fa"] if uid == "00" else f'فصل {fa2(u["n"])}: {u["fa"]}'
    return (
        f'<li class="toc-item"><a href="{uid}.html" aria-label="{e(label)}">'
        f'<span class="toc-no">{fa2(u["n"])}</span>'
        f'<span class="toc-body"><span class="toc-title">{e(u["fa"])}</span>'
        f'<span class="toc-en" lang="en" dir="ltr">{e(u["en"])}</span>'
        f'<span class="toc-tag">{e(u["tagline"])}</span></span>'
        f'<span class="toc-status toc-done">مطالعهٔ ترجمه</span></a></li>'
    )


def toc_section():
    intro = UNIT_BY_U["00"]
    intro_html = (
        '<section class="toc-part reveal" id="part-0" aria-labelledby="toc-part-0">'
        '<header class="toc-part-head">'
        '<span class="toc-part-no">شروع</span>'
        '<div><p class="toc-part-en" lang="en" dir="ltr">Introduction</p>'
        '<h3 id="toc-part-0">مقدمه</h3>'
        '<p class="toc-part-desc">هدف کتاب، مخاطبان، ساختار فصل‌ها و روش مطالعهٔ آن.</p></div>'
        '</header>'
        f'<ol class="toc-list">{toc_item("00")}</ol>'
        '</section>'
    )
    parts_html = [intro_html]
    for p in PARTS:
        items = "".join(toc_item(uid) for uid in p["units"])
        parts_html.append(
            f'<section class="toc-part reveal" id="part-{p["n"]}" aria-labelledby="toc-part-{p["n"]}">'
            '<header class="toc-part-head">'
            f'<span class="toc-part-no">بخش {fa2(p["n"])}</span>'
            f'<div><p class="toc-part-en" lang="en" dir="ltr">Part {p["n"]} · {e(p["en"])}</p>'
            f'<h3 id="toc-part-{p["n"]}">{e(p["fa"])}</h3>'
            f'<p class="toc-part-desc">{e(p["desc"])}</p></div>'
            f'</header><ol class="toc-list">{items}</ol></section>'
        )
    return f"""
    <section class="translation-toc" id="toc" aria-labelledby="toc-title">
      <div class="section-head reveal">
        <div>
          <div class="eyebrow"><span class="pulse"></span> CONTENTS / فهرست مطالب</div>
          <h2 id="toc-title">مقدمه و ۲۱ فصل در پنج بخش</h2>
        </div>
        <p>فهرست کامل کتاب به ترتیب متن اصلی. هر ۲۲ واحد به متن فارسی ترجمه شده‌اند و با کلیک روی هر عنوان مستقیم به همان واحد می‌روی. فصل‌های دارای آزمایشگاه در صفحهٔ آزمایشگاه‌ها تمرین تعاملی دارند.</p>
      </div>
      <div class="toc-parts">{''.join(parts_html)}</div>
    </section>"""


def render_translation_index():
    body = f"""
    <section class="page-hero translation-hero">
      <div class="container trans-hero-grid">
        <div class="trans-hero-copy">
          <div class="eyebrow"><span class="pulse"></span> PERSIAN TRANSLATION · 2ND EDITION<span class="eyebrow-more"> · 5 PARTS / 21 CHAPTERS</span></div>
          <h1>راهنمای هکر <span class="grad">برنامه‌های وب</span></h1>
          <p class="hero-en" lang="en" dir="ltr">{e(BOOK['title_en'])} — {e(BOOK['edition_en'])}</p>
          <p class="hero-sub-en" lang="en" dir="ltr">{e(BOOK['subtitle_en'])}</p>
          <p class="page-hero-lead">ترجمهٔ فارسی کتاب <b>راهنمای هکر برنامه‌های وب</b>، از مبانی HTTP و نقشه‌برداری از برنامه تا احراز هویت، نشست، کنترل دسترسی، تزریق، XSS، بازبینی کد منبع و روش‌شناسی کامل آزمون نفوذ. این ترجمه با ذکر نام نویسندگان و برای مطالعهٔ آموزشی عرضه می‌شود؛ در کنار آن پنج آزمایشگاه تعاملی و منابع فارسی نیز در دسترس است.</p>
          <p class="hero-author">نویسندگان کتاب: <b lang="en" dir="ltr">{e(BOOK['author_en'])}</b> <span>·</span> <span>ترجمهٔ فارسی برای مطالعهٔ آموزشی</span></p>
          <div class="hero-cta">
            <a class="btn btn-crimson" href="00.html">شروع از مقدمه {icon("arrow", "ico")}</a>
            <a class="btn btn-ghost" href="#toc">{icon("book", "ico")} فهرست کامل مطالب</a>
            <a class="btn btn-ghost" href="../labs.html">{icon("flask", "ico")} آزمایشگاه‌های تعاملی</a>
          </div>
        </div>
        <div class="trans-hero-art wahh-cover" aria-label="جلد کتاب">
          <div class="art-orbit orbit-a" aria-hidden="true"></div>
          <div class="art-orbit orbit-b" aria-hidden="true"></div>
          <div class="cover3d" data-tilt>
            <div class="cover3d-inner">
              <img src="../assets/img/cover.jpg" alt="جلد کتاب The Web Application Hacker’s Handbook, 2nd Edition نوشتهٔ Dafydd Stuttard و Marcus Pinto" width="795" height="1000">
              <span class="cover-edge" aria-hidden="true"></span>
            </div>
            <span class="float-tag tag-1">ترجمهٔ کامل فارسی</span>
            <span class="float-tag tag-2">۵ بخش · ۲۱ فصل</span>
          </div>
        </div>
      </div>
    </section>

    <div class="container translation-index-layout">
      {sidebar_index("", current="index")}
      <div class="translation-index-main">
        <section class="permission-card reveal" id="source-note" aria-labelledby="source-note-title">
          <div class="permission-head">
            <span class="permission-seal">{icon("check", "ico")}</span>
            <div>
              <span class="mini-kicker">SOURCE NOTE / یادداشت منبع و استفادهٔ عمومی</span>
              <h2 id="source-note-title">آنچه صفحهٔ دوم کتاب منبع می‌گوید</h2>
            </div>
          </div>
          <blockquote lang="en" dir="ltr">“This book has been published for public use, completely free of charge.”<cite>— Page 2 of the source PDF</cite></blockquote>
          <p class="permission-fa"><b>ترجمه:</b> «این کتاب برای استفادهٔ عمومی و کاملاً رایگان منتشر شده است.»</p>
          <p class="permission-note">این ترجمهٔ فارسی با ذکر نام نویسندگان، <b lang="en" dir="ltr">{e(BOOK['author_en'])}</b>، و بر پایهٔ همین یادداشت منبع، فقط برای مطالعه و آموزش عرضه می‌شود. اینجا ادعا نمی‌کنیم که اجازهٔ صریحی برای ترجمه گرفته شده است؛ حق نشر اثر اصلی، جلد و مطالب آن از آنِ نویسندگان و ناشر است. فایل PDF منبع ۸۹۶ صفحه دارد؛ نمایهٔ پایان کتاب در این ترجمه آورده نشده و متن از مقدمه تا پایان فصل ۲۱ را پوشش می‌دهد.</p>
        </section>

        <article class="chapter translation-front translation-body" aria-label="دربارهٔ این ترجمه">
          <h2 id="about-translation">دربارهٔ این ترجمه</h2>
          <p>این بخش متن فارسی مقدمه و ۲۱ فصل کتاب <b>The Web Application Hacker’s Handbook, 2nd Edition</b> نوشتهٔ <b>Dafydd Stuttard</b> و <b>Marcus Pinto</b> را در ۲۲ واحد مطالعاتی عرضه می‌کند: مقدمه و فصل‌های ۱ تا ۲۱. برای مطالعهٔ راحت‌تر، واحدها در پنج بخش موضوعی گروه‌بندی شده‌اند: مبانی و نقشه‌برداری، سازوکارهای برنامه، داده و منطق، کاربران و خودکارسازی، و تکنیک‌های پیشرفته و روش‌شناسی.</p>
          <p>ترجمه با کمک ابزارهای ترجمهٔ ماشینی و ویرایش ساختاری انجام شده است؛ بنابراین ممکن است در برخی جمله‌ها لحن ماشینی یا خطای نگارشی دیده شود. عنوان‌های تخصصی، نام ابزارها و نمونه‌کدها تا حد امکان به شکل اصلی نگه داشته شده‌اند. برای دقت بیشتر در مفاهیم فنی، کنار متن هر فصل می‌توانی به آزمایشگاه‌ها و واژه‌نامهٔ فارسی مراجعه کنی.</p>
          <p>این ترجمه یک اثر رسمی یا مورد تأیید نویسندگان یا ناشر نیست و هدف آن صرفاً کمک به مطالعهٔ فارسی‌زبانان است. اگر به متن اصلی دسترسی داری، برای ارجاع دقیق به کتاب چاپی یا PDF اصلی مراجعه کن.</p>
        </article>
      </div>
    </div>

    <div class="container">{toc_section()}</div>
    """
    desc = ("ترجمهٔ کامل فارسی کتاب The Web Application Hacker's Handbook, 2nd Edition نوشتهٔ Dafydd Stuttard و Marcus Pinto: "
            "یادداشت منبع، مقدمه، ۲۱ فصل در پنج بخش و فهرست کامل مطالب.")
    return shell("../", "ترجمهٔ کامل کتاب", desc, body, active="translation",
                 body_class="page-translation page-translation-index")


def render_unit(uid):
    raw = read_md(uid)
    body_html, heads, _title = md2html.md_to_html(raw)
    words = len(raw.split())
    mins = reading_minutes(raw)
    toc = toc_list([h for h in heads if h[0] in (2, 3)])
    u = UNIT_BY_U[uid]
    lab = LABS.get(u["lab"]) if u["lab"] else None

    if uid == "00":
        crumbs = ('<nav class="crumbs" aria-label="مسیر صفحه">'
                  '<a href="../index.html">خانهٔ کتاب</a><span>/</span>'
                  '<a href="index.html">ترجمهٔ کامل</a><span>/</span>'
                  '<span>مقدمه</span></nav>')
        kicker = '<span class="pill pill-crimson">ترجمهٔ کامل · مقدمه</span><span class="pill">آغاز کتاب</span>'
        en = "Introduction"
        h1 = u["fa"]
        tagline = u["tagline"]
        banner = ""
        title_tag = "ترجمهٔ مقدمه"
        desc = ("ترجمهٔ فارسی مقدمهٔ کتاب The Web Application Hacker's Handbook, 2nd Edition نوشتهٔ "
                "Dafydd Stuttard و Marcus Pinto.")
    else:
        p = PART_BY_N[u["part"]]
        crumbs = ('<nav class="crumbs" aria-label="مسیر صفحه">'
                  '<a href="../index.html">خانهٔ کتاب</a><span>/</span>'
                  '<a href="index.html">ترجمهٔ کامل</a><span>/</span>'
                  f'<a href="index.html#part-{p["n"]}">بخش {fa(p["n"])} · {e(p["fa"])}</a><span>/</span>'
                  f'<span>فصل {fa2(u["n"])}</span></nav>')
        kicker = (f'<span class="pill pill-crimson">ترجمهٔ کامل · فصل {fa2(u["n"])} از ۲۱</span>'
                  f'<span class="pill">بخش {fa(p["n"])} · {e(p["fa"])}</span>')
        en = f'Chapter {u["n"]} · {u["en"]}'
        h1 = u["fa"]
        tagline = u["tagline"]
        banner = part_banner(p) if p["units"][0] == uid else ""
        title_tag = f"ترجمهٔ فصل {fa2(u['n'])} · {u['fa']}"
        desc = (f"ترجمهٔ کامل فارسی فصل {fa2(u['n'])} کتاب The Web Application Hacker's Handbook, 2nd Edition "
                f"نوشتهٔ Dafydd Stuttard و Marcus Pinto: {u['fa']} ({u['en']}).")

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
          <p class="translation-credit-line">{icon("book", "ico")} ترجمهٔ فارسی با ذکر نام نویسندگان · نویسندگان کتاب: <b lang="en" dir="ltr">{e(BOOK['author_en'])}</b> · <a href="index.html#source-note">یادداشت منبع</a></p>
        </header>

        {banner}

        <details class="toc-box reveal translation-toc-box"{' open' if len(heads) <= 10 else ''}>
          <summary>{icon("book", "ico")} در این {'بخش' if uid == '00' else 'فصل'} می‌خوانید</summary>
          {toc}
        </details>

        <div class="translation-body">
          {body_html}
        </div>

        {lab_html}
        {credit_box()}
        {pager_html("", uid)}
      </article>
    </div>
    """
    return shell("../", title_tag, desc, body, active="translation", body_class="page-translation")


# --------------------------------------------------------------------------
# Labs page
# --------------------------------------------------------------------------
def lab_widget(lid):
    if lid == "client":
        return f"""
        <div class="widget" data-widget="lab-client">
          <h4>شبیه‌ساز سبد خرید — فیلد قیمت در سمت مرورگر</h4>
          <p class="widget-hint">{e(LABS['client']['hint'])}</p>
          <div class="lab-row">
            <label>قیمت ارسالی به سرور (ریال)
              <input type="number" data-client-price value="249000" min="0" step="1000" dir="ltr" inputmode="numeric">
            </label>
            <label class="switch"><input type="checkbox" data-client-validate checked><span class="switch-ui" aria-hidden="true"></span><span>اعتبارسنجی قیمت در سمت سرور</span></label>
            <button type="button" class="btn btn-sm btn-crimson" data-client-run>ارسال سفارش</button>
          </div>
          <div class="lab-out" data-client-out aria-live="polite">هنوز درخواستی ارسال نشده است. قیمت را تغییر بده و «ارسال سفارش» را بزن.</div>
          <p class="lab-msg">در حالت واقعی، فیلد قیمت در HTML یا درخواست POST قابل تغییر است. اگر سرور قیمت را دوباره از کاتالوگ خودش نخواند، مهاجم می‌تواند کالا را با قیمت دلخواه بخرد.</p>
        </div>"""
    if lid == "auth":
        return f"""
        <div class="widget" data-widget="lab-auth">
          <h4>شبیه‌ساز ورود — پیام‌های خطای متفاوت</h4>
          <p class="widget-hint">{e(LABS['auth']['hint'])}</p>
          <div class="lab-row">
            <label>نام کاربری
              <input type="text" data-auth-user value="admin" dir="ltr" autocomplete="off" autocapitalize="off" spellcheck="false">
            </label>
            <label>گذرواژه
              <input type="text" data-auth-pass value="wrong-pass" dir="ltr" autocomplete="off" autocapitalize="off" spellcheck="false">
            </label>
            <label class="switch"><input type="checkbox" data-auth-unified><span class="switch-ui" aria-hidden="true"></span><span>پیام یکسان برای همهٔ خطاها</span></label>
            <button type="button" class="btn btn-sm btn-crimson" data-auth-run>تلاش برای ورود</button>
          </div>
          <div class="lab-out" data-auth-out aria-live="polite">هنوز تلاشی انجام نشده است.</div>
          <p class="lab-msg">کاربران نمونهٔ این شبیه‌سازی: <code>admin</code> و <code>alice</code>. وقتی «پیام یکسان» خاموش است، پاسخ سرور بین «رمز اشتباه» و «کاربر یافت نشد» فرق می‌گذارد و مهاجم می‌تواند فهرست کاربران معتبر را بسازد.</p>
        </div>"""
    if lid == "idor":
        return f"""
        <div class="widget" data-widget="lab-idor">
          <h4>شبیه‌ساز سامانهٔ فاکتور — شناسهٔ قابل حدس</h4>
          <p class="widget-hint">{e(LABS['idor']['hint'])}</p>
          <div class="lab-row">
            <label>شناسهٔ فاکتور
              <input type="text" data-idor-id value="1004" dir="ltr" autocomplete="off" inputmode="numeric">
            </label>
            <label class="switch"><input type="checkbox" data-idor-check><span class="switch-ui" aria-hidden="true"></span><span>بررسی مالکیت منبع در سرور</span></label>
            <button type="button" class="btn btn-sm btn-crimson" data-idor-run>دریافت فاکتور</button>
          </div>
          <div class="lab-out" data-idor-out aria-live="polite">شناسهٔ 1004 را امتحان کن، سپس «بررسی مالکیت» را روشن کن.</div>
          <p class="lab-msg">در این شبیه‌سازی فرض کن با کاربر <code>gray-deer</code> وارد شده‌ای و فاکتور خودت شناسهٔ <code>1003</code> را دارد. اگر سرور به‌جای بررسی مالکیت فقط شناسه را چک کند، IDOR رخ می‌دهد.</p>
        </div>"""
    if lid == "sqli":
        return f"""
        <div class="widget" data-widget="lab-sqli">
          <h4>شبیه‌ساز جست‌وجوی کاربر — پرس‌وجوی رشته‌ای</h4>
          <p class="widget-hint">{e(LABS['sqli']['hint'])}</p>
          <div class="lab-row">
            <label>نام کاربری برای جست‌وجو
              <input type="text" data-sqli-user value="admin" dir="ltr" autocomplete="off" autocapitalize="off" spellcheck="false">
            </label>
            <button type="button" class="btn btn-sm btn-crimson" data-sqli-run>اجرای جست‌وجو</button>
          </div>
          <div class="lab-out" data-sqli-out aria-live="polite">ورودی را بنویس و «اجرای جست‌وجو» را بزن.</div>
          <p class="lab-msg">سرور فرضی این پرس‌وجو را می‌سازد: <code dir="ltr">SELECT id, name, role FROM users WHERE name = '&lt;ورودی&gt;'</code>. هدف این است که ببینی چگونه یک رشتهٔ ورودی می‌تواند شرط <code dir="ltr">WHERE</code> را دور بزند. این شبیه‌سازی هیچ پایگاه دادهٔ واقعی ندارد.</p>
        </div>"""
    if lid == "xss":
        return f"""
        <div class="widget" data-widget="lab-xss">
          <h4>شبیه‌ساز کدگذاری خروجی — چهار بافت مختلف</h4>
          <p class="widget-hint">{e(LABS['xss']['hint'])}</p>
          <div class="lab-row">
            <label>Payload ورودی
              <textarea data-xss-payload dir="ltr" spellcheck="false" rows="3">&lt;img src=x onerror=alert(1)&gt;</textarea>
            </label>
            <label>بافت خروجی
              <select data-xss-context>
                <option value="body">HTML body — &lt;div&gt;…&lt;/div&gt;</option>
                <option value="attr">HTML attribute — value="…"</option>
                <option value="js">JavaScript string — "…"</option>
                <option value="url">URL attribute — href="…"</option>
              </select>
            </label>
            <button type="button" class="btn btn-sm btn-crimson" data-xss-run>نمایش خروجی</button>
          </div>
          <div class="lab-out" data-xss-out aria-live="polite">یک payload بنویس، بافت را انتخاب کن و «نمایش خروجی» را بزن.</div>
          <p class="lab-msg">خروجی این آزمایشگاه فقط متن است و هیچ اسکریپتی اجرا نمی‌شود. هدف، مقایسهٔ خروجی خام با خروجی کدگذاری‌شده و درک این نکته است که کدگذاری باید متناسب با بافت مقصد باشد.</p>
        </div>"""
    return ""


def render_labs():
    lab_blocks = []
    for lid in LAB_ORDER:
        L = LABS[lid]
        u = UNIT_BY_U[L["unit"]]
        if L["unit"] == "00":
            ch_label = "مقدمه"
        else:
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
              <a class="chip-link" href="translation/{L['unit']}.html">{e(ch_label)}</a>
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
        <div class="eyebrow"><span class="pulse"></span> LABS / ۵ آزمایشگاه تعاملی</div>
        <h1>آزمایشگاه‌های <span class="grad">مرورگری</span></h1>
        <p class="page-hero-lead">این پنج آزمایشگاه مفاهیم کلیدی فصل‌های ۵، ۶، ۸، ۹ و ۱۲ را به‌صورت دیداری و تعاملی تمرین می‌دهند. همه‌چیز کاملاً در مرورگر و آفلاین اجرا می‌شود؛ هیچ درخواست شبکه‌ای فرستاده نمی‌شود، هیچ کد مخربی اجرا نمی‌شود و هیچ هدف واقعی وجود ندارد. برای یادگیری بهتر، ابتدا فصل مرتبط را بخوان، پیش‌بینی خودت را بنویس و بعد آزمایش کن.</p>
        <nav class="lab-nav" aria-label="فهرست آزمایشگاه‌ها">{chips}</nav>
      </div>
    </section>
    <div class="container labs-stack">
      {''.join(lab_blocks)}
      <aside class="safety-card reveal" style="margin-top:6px">
        <span class="mini-kicker">SAFE BY DESIGN / امن به‌صورت طراحی</span>
        <h2>شبیه‌سازی آموزشی، بدون هیچ هدف واقعی</h2>
        <p>همهٔ داده‌ها، شناسه‌ها و پاسخ‌های سرور در این آزمایشگاه‌ها ساختگی‌اند و فقط برای درک مفهوم‌اند. یادگیری امنیت وب وقتی ارزشمند است که مسئولانه به کار برود: هر آزمون واقعی را فقط روی سامانه‌های خودت، محیط آزمایشگاهی مجاز یا با مجوز کتبی انجام بده و یافته‌ها را به‌صورت هماهنگ و مسئولانه افشا کن.</p>
      </aside>
    </div>
    """
    desc = ("پنج آزمایشگاه تعاملی و آفلاین برای درک مفاهیم راهنمای هکر برنامه‌های وب: "
            "دستکاری سمت کاربر، شمارش کاربران، IDOR، تزریق SQL و کدگذاری خروجی XSS.")
    return shell("", "آزمایشگاه‌های تعاملی", desc, body, active="labs", body_class="page-labs")


# --------------------------------------------------------------------------
# Resources page
# --------------------------------------------------------------------------
def render_resources():
    rows = []
    for uid in UNIT_ORDER:
        u = UNIT_BY_U[uid]
        if uid == "00":
            part_txt = "آغاز کتاب"
            lab_txt = '<span class="muted">—</span>'
        else:
            p = PART_BY_N[u["part"]]
            part_txt = f'بخش {fa(u["part"])} · {e(p["fa"])}'
            if u["lab"]:
                L = LABS[u["lab"]]
                lab_txt = f'<a class="chip-mini" href="labs.html#{L["lid"]}">{e(L["name"])}</a>'
            else:
                lab_txt = '<span class="muted">—</span>'
        rows.append(
            f'<tr><td><b>{fa2(u["n"])}</b></td>'
            f'<td><a href="translation/{uid}.html">{e(u["fa"])}</a>'
            f'<small lang="en" dir="ltr">{e(u["en"])}</small></td>'
            f'<td>{part_txt}</td><td>{lab_txt}</td></tr>'
        )
    gloss = "".join(
        f'<article class="gloss-item" data-term="{e((fa_t + " " + en + " " + desc).lower())}">'
        f'<div class="gloss-head"><h3>{e(fa_t)}</h3><code lang="en" dir="ltr">{e(en)}</code></div>'
        f'<p>{e(desc)}</p></article>'
        for fa_t, en, desc in GLOSSARY
    )
    body = f"""
    <section class="page-hero">
      <div class="container">
        <div class="eyebrow"><span class="pulse"></span> RESOURCES / منابع و واژه‌نامه</div>
        <h1>منابع و <span class="grad">واژه‌نامه</span> کتاب</h1>
        <p class="page-hero-lead">اینجا اطلس ۲۲ واحد کتاب، واژه‌نامهٔ {fa(len(GLOSSARY))} اصطلاح کلیدی، چک‌لیست کوتاه روش‌شناسی و یادداشت منبع و ترجمه را یک‌جا داری. این بخش مکمل ترجمه است و به‌صورت مستقل و فارسی نوشته شده است.</p>
        <div class="hero-cta">
          <a class="btn btn-crimson" href="translation/index.html">{icon("book", "ico")} ترجمهٔ کامل کتاب</a>
          <a class="btn btn-ghost" href="#glossary">واژه‌نامه</a>
          <a class="btn btn-ghost" href="#atlas">اطلس ۲۲ واحد</a>
          <a class="btn btn-ghost" href="labs.html">{icon("flask", "ico")} آزمایشگاه‌ها</a>
        </div>
      </div>
    </section>

    <div class="container resources-stack">
      <section id="atlas" aria-labelledby="atlas-title">
        <div class="section-head reveal">
          <div><div class="eyebrow"><span class="pulse"></span> UNIT ATLAS</div><h2 id="atlas-title">اطلس واحدهای کتاب</h2></div>
          <p>فهرست مقدمه و ۲۱ فصل به ترتیب کتاب، همراه با بخش موضوعی و آزمایشگاه مرتبط.</p>
        </div>
        <div class="table-card reveal"><div class="table-wrap"><table class="atlas-table">
          <thead><tr><th>#</th><th>واحد</th><th>بخش</th><th>آزمایشگاه مرتبط</th></tr></thead><tbody>{''.join(rows)}</tbody>
        </table></div></div>
      </section>

      <section id="glossary" aria-labelledby="gloss-title">
        <div class="section-head reveal">
          <div><div class="eyebrow"><span class="pulse"></span> GLOSSARY / {fa(len(GLOSSARY))} اصطلاح</div><h2 id="gloss-title">واژه‌نامهٔ مفاهیم</h2></div>
          <p>اصطلاح‌های پرتکرار کتاب با معادل انگلیسی و توضیح کوتاه فارسی؛ برای جست‌وجو، فارسی یا انگلیسی تایپ کن.</p>
        </div>
        <label class="search-box glossary-search reveal">{icon("search", "ico")}
          <input type="search" id="glossarySearch" placeholder="جست‌وجو در واژه‌نامه…" aria-label="جست‌وجو در واژه‌نامه" autocomplete="off">
        </label>
        <p class="search-count" data-glossary-count>{fa(len(GLOSSARY))} اصطلاح</p>
        <div class="gloss-grid" data-glossary>{gloss}</div>
        <p class="empty-search" data-glossary-empty hidden>اصطلاحی با این عبارت پیدا نشد.</p>
      </section>

      <section id="checklist" aria-labelledby="checklist-title">
        <div class="section-head reveal">
          <div><div class="eyebrow"><span class="pulse"></span> QUICK REFERENCE / چک‌لیست روش‌شناسی</div><h2 id="checklist-title">چک‌لیست کوتاه آزمون نفوذ برنامه‌های وب</h2></div>
          <p>این چک‌لیست خلاصه‌ای اصیل و آموزشی از مسیر کلی فصل‌های کتاب است؛ نه فهرست جامع و نه جایگزین متن فصل‌ها.</p>
        </div>
        <div class="method-grid">
          <article class="method-card reveal"><span class="method-no">۰۱</span><h3>کشف و نقشه‌برداری</h3><p>محتوا، نقاط ورود و فناوری‌ها را فهرست کن؛ نقشهٔ سطح حمله و اولویت‌ها را بنویس. (فصل‌های ۳ و ۴)</p></article>
          <article class="method-card reveal" style="--d:70ms"><span class="method-no">۰۲</span><h3>کنترل‌های سمت کاربر</h3><p>هر داده‌ای که مرورگر می‌فرستد را نامعتمد بدان و ببین سرور مستقل از آن چه چیزی را بررسی می‌کند. (فصل ۵)</p></article>
          <article class="method-card reveal" style="--d:140ms"><span class="method-no">۰۳</span><h3>احراز هویت و نشست</h3><p>ورود، ثبت‌نام، بازیابی گذرواژه، توکن‌های نشست و خروج را برای ضعف‌های منطقی و پیش‌بینی‌پذیری بررسی کن. (فصل‌های ۶ و ۷)</p></article>
          <article class="method-card reveal" style="--d:210ms"><span class="method-no">۰۴</span><h3>کنترل دسترسی</h3><p>با چند حساب و نقش مختلف، دسترسی افقی و عمودی را بیازما؛ به شناسه‌های قابل تغییر و نقاط ورود پنهان توجه کن. (فصل ۸)</p></article>
          <article class="method-card reveal"><span class="method-no">۰۵</span><h3>ورودی‌های تزریقی</h3><p>ورودی‌ها را در SQL، NoSQL، XPath، LDAP، فرمان سیستم‌عامل، XML، مسیر فایل و قالب‌ها دنبال کن. (فصل‌های ۹ و ۱۰)</p></article>
          <article class="method-card reveal" style="--d:70ms"><span class="method-no">۰۶</span><h3>منطق برنامه</h3><p>گردش‌کارها را مرحله‌به‌مرحله زیر سؤال ببر: ترتیب مراحل، تعداد دفعات، نقش‌ها، قیمت‌ها و قواعد کسب‌وکار. (فصل ۱۱)</p></article>
          <article class="method-card reveal" style="--d:140ms"><span class="method-no">۰۷</span><h3>کاربران و مرورگر</h3><p>XSS در همهٔ بافت‌ها، CSRF، کلیک‌ربایی، تزریق هدر و سیاست هم‌مبدأ را بررسی کن. (فصل‌های ۱۲ و ۱۳)</p></article>
          <article class="method-card reveal" style="--d:210ms"><span class="method-no">۰۸</span><h3>خطاها و اطلاعات</h3><p>پیام‌های خطا، تفاوت پاسخ‌ها، کدهای وضعیت و افشای اطلاعات را ثبت و تحلیل کن. (فصل ۱۵)</p></article>
          <article class="method-card reveal"><span class="method-no">۰۹</span><h3>کد منبع و جعبه‌ابزار</h3><p>اگر کد منبع را داری، الگوهای ناامن را با ردیابی داده پیدا کن؛ ابزارها را بر اساس مرحلهٔ آزمون انتخاب کن. (فصل‌های ۱۹ و ۲۰)</p></article>
          <article class="method-card reveal" style="--d:70ms"><span class="method-no">۱۰</span><h3>روش‌شناسی و گزارش</h3><p>یافته‌ها را با گام‌های بازتولیدپذیر، اثر واقعی و توصیهٔ اصلاحی مکتوب کن و همهٔ مسیرها را دوباره مرور کن. (فصل‌های ۱۴ و ۲۱)</p></article>
        </div>
      </section>

      <section class="copyright-card reveal" aria-labelledby="copy-title">
        <div class="mini-kicker">SOURCE &amp; TRANSLATION NOTE / یادداشت منبع و ترجمه</div>
        <h2 id="copy-title">یادداشت منبع، حق نشر و روش ساخت</h2>
        <p><b>کتاب منبع:</b> <span lang="en" dir="ltr">The Web Application Hacker’s Handbook: Finding and Exploiting Security Flaws, 2nd Edition</span> نوشتهٔ <span lang="en" dir="ltr">Dafydd Stuttard</span> و <span lang="en" dir="ltr">Marcus Pinto</span>. صفحهٔ دوم فایل PDF منبع نوشته است: «This book has been published for public use, completely free of charge.» («این کتاب برای استفادهٔ عمومی و کاملاً رایگان منتشر شده است.»)</p>
        <p><b>وضعیت ترجمه:</b> این ترجمهٔ فارسی با کمک ابزارهای ترجمهٔ ماشینی و ویرایش ساختاری تهیه شده و ادعای رسمی‌بودن، HUMAN proofread کامل یا اجازهٔ صریح ترجمه از نویسندگان یا ناشر را ندارد. حق نشر اثر اصلی، جلد و مطالب آن از آنِ نویسندگان و ناشر است. متن از مقدمه تا پایان فصل ۲۱ را پوشش می‌دهد؛ نمایهٔ پایان کتاب (Index) در این ترجمه آورده نشده است.</p>
        <p><b>ساختار سایت:</b> صفحهٔ خانه، فهرست ترجمه، ۲۲ صفحهٔ مطالعه (مقدمه و ۲۱ فصل)، پنج آزمایشگاه تعاملی مرورگری، واژه‌نامهٔ {fa(len(GLOSSARY))} اصطلاحی و همین صفحهٔ منابع، همگی با HTML، CSS و جاوااسکریپت خالص و بدون هیچ CDN یا درخواست شبکه‌ای ساخته شده‌اند. جلد کتاب از فایل تصویری ارائه‌شده توسط کاربر (با ابعاد ۷۹۵×۱۰۰۰ پیکسل) نمایش داده می‌شود و صرفاً برای شناسایی کتاب در کتابخانه است.</p>
        <p>آزمایشگاه‌ها شبیه‌سازی سمت مرورگر و ساختگی‌اند؛ هیچ کد واقعی، هدف واقعی یا درخواست شبکه‌ای در آن‌ها وجود ندارد. پیشرفت مطالعه در حافظهٔ محلی مرورگر خودت ذخیره می‌شود و هیچ داده‌ای جایی ارسال نمی‌شود.</p>
        <p class="copyright-note">یادآوری اخلاقی: دانش این کتاب فقط برای آزمون امنیتی مجاز، دفاع، پژوهش و یادگیری در محیط‌های تحت کنترل است. هرگونه استفادهٔ غیرمجاز علیه سامانه‌هایی که مالک آن‌ها نیستی یا مجوز کتبی نداری، غیرقانونی و غیراخلاقی است.</p>
      </section>
    </div>
    """
    desc = ("منابع، اطلس ۲۲ واحد، واژه‌نامهٔ فارسی، چک‌لیست روش‌شناسی و یادداشت منبع و ترجمهٔ کتاب "
            "The Web Application Hacker's Handbook, 2nd Edition نوشتهٔ Dafydd Stuttard و Marcus Pinto.")
    return shell("", "منابع و واژه‌نامه", desc, body, active="resources", body_class="page-resources")


# --------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------
def copy_assets():
    (OUT / "assets" / "css").mkdir(parents=True, exist_ok=True)
    (OUT / "assets" / "js").mkdir(parents=True, exist_ok=True)
    (OUT / "assets" / "fonts").mkdir(parents=True, exist_ok=True)
    (OUT / "assets" / "img").mkdir(parents=True, exist_ok=True)
    TRANS_OUT.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SRC / "css" / "style.css", OUT / "assets" / "css" / "style.css")
    shutil.copy2(SRC / "js" / "app.js", OUT / "assets" / "js" / "app.js")
    if not (OUT / "assets" / "fonts" / "Vazirmatn.woff2").exists():
        shutil.copy2(ROOT / "assets" / "fonts" / "Vazirmatn.woff2", OUT / "assets" / "fonts" / "Vazirmatn.woff2")
    if not (OUT / "assets" / "img" / "cover.jpg").exists():
        shutil.copy2(ROOT / "81a2pCFfm9L._AC_UF1000,1000_QL80_.jpg", OUT / "assets" / "img" / "cover.jpg")
    shutil.copy2(SRC / "assets" / "img" / "favicon.svg", OUT / "assets" / "img" / "favicon.svg")


def build():
    avail = available_units()
    copy_assets()
    # clean stale generated translation pages
    for old in TRANS_OUT.glob("*.html"):
        old.unlink()

    pages = []
    pages.append((OUT / "index.html", render_home()))
    pages.append((TRANS_OUT / "index.html", render_translation_index()))
    for uid in avail:
        pages.append((TRANS_OUT / f"{uid}.html", render_unit(uid)))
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
