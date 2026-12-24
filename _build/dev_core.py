# -*- coding: utf-8 -*-
"""Shared metadata for the Persian companion to 'The Art of Exploit Development'.

This companion is an independent, original Persian study guide. It follows the
book's part/chapter structure but does not reproduce or translate its text.
"""

BOOK = {
    "title_en": "The Art of Exploit Development",
    "subtitle_en": "A Practical Guide to Building Exploits for Modern Systems",
    "subtitle2_en": "From Memory Corruption to Kernel Privilege Escalation",
    "edition_en": "2nd Edition",
    "title_fa": "هنر توسعهٔ اکسپلویت",
    "author_en": "Ayukotsu Tenryoku Kazama",
    "year_fa": "۲۰۲۶",
    "slug": "art-of-exploit-dev",
    "book_pages": 705,
    "chapters": 34,
    "parts": 7,
    "appendices": 5,
}

PARTS = [
    dict(n=1, fa="میدان نبرد مدرن", en="The Modern Battlefield",
         desc="نگاه توسعه‌دهندهٔ اکسپلویت، ساخت آزمایشگاه بازتولیدپذیر، مدل ماشین x86-64 و AArch64، و کار روزمره با ابزارهای مهندسی معکوس."),
    dict(n=2, fa="خرابی حافظه در سیستم‌های مدرن", en="Memory Corruption on Modern Systems",
         desc="قاب پشته، شل‌کد در دوران محدودیت syscall، باگ‌های قالب رشته‌ای و عددی، کدگزینی بازگشتمحور (ROP) و کدگزینی پیشرفته."),
    dict(n=3, fa="شکستن دفاع‌های مدرن", en="Defeating Modern Mitigations",
         desc="نشت اطلاعات برای عبور از ASLR، قناری پشته و RELRO، یکپارچگی جریان کنترل، و دفاع‌های سخت‌افزاری CET، PAC و MTE."),
    dict(n=4, fa="فضای کاربر و هیپ", en="The Userland Heap",
         desc="درون glibc malloc، primitive‌های هیپ، تکنیک‌های House، استفادهٔ پس از آزادسازی و سردرگمی نوع در C++، و هیپ ویندوز."),
    dict(n=5, fa="مرورگر و بهره‌برداری از JIT", en="Browser and JIT Exploitation",
         desc="باغ‌وحش پردازش‌های مرورگر، درون موتور جاوااسکریپت، بهره‌برداری از JIT با addrof و fakeobj، اجرای کد در renderer و فرار از جعبه‌شنی."),
    dict(n=6, fa="بهره‌برداری از هسته", en="Kernel Exploitation",
         desc="مدل تهدید هسته، هیپ SLUB لینوکس، اهداف مدرن هسته، هستهٔ ویندوز و لایهٔ امنیت مبتنی بر مجازی‌سازی."),
    dict(n=7, fa="تحقیق آسیب‌پذیری در مقیاس بزرگ", en="Vulnerability Research at Scale",
         desc="فازینگ پوششمحور و ساختارآگاه، تحلیل ایستا و گونه‌یابی، اجرای نمادین، مقایسهٔ وصله‌ها و زنجیرهٔ کامل از کرش تا اکسپلویت."),
]

# All chapters, each entry:
# n, part, slug, fa, en, tagline, lead, sections [(h, p)], concepts [..],
# diagram (kind, title, payload), lab (widget id or None), takeaways [3],
# quiz (question, [options], correct_index, explanation)
CHAPTERS = []

# Appendices, each entry: letter, slug, fa, en, lead, sections [(h, p)],
# concepts, diagram, takeaways
APPENDICES = []

GLOSSARY = [
    ("اکسپلویت", "Exploit", "ورودی مشخصی که با بهره‌گیری از یک آسیب‌پذیری به هدف کنترل‌شده می‌رسد؛ نه صرفاً یک کرش."),
    ("Primitive", "اولیه / قابلیت پایه", "کوچک‌ترین قابلیت قابل‌اتکا مثل «یک بایت نوشتن» یا «یک آدرس خواندن» که زنجیرهٔ اکسپلویت را می‌سازد."),
    ("خرابی حافظه", "Memory Corruption", "نوشتن یا خواندن خارج از مرزهای مورد انتظار یک ناحیهٔ حافظه که می‌تواند دادهٔ مجاور را تغییر دهد."),
    ("پشته", "Stack", "ناحیه‌ای از حافظه برای قاب‌های فراخوانی، متغیرهای محلی و آدرس‌های بازگشت."),
    ("هیپ", "Heap", "ناحیه‌ای از حافظه برای تخصیص پویا که مدیر حافظه (مثل glibc malloc) آن را اداره می‌کند."),
    ("قناری پشته", "Stack Canary", "مقدار نگهبان میان بافر محلی و داده‌های کنترلی؛ تغییر آن هنگام بازگشت از تابع شناسایی می‌شود."),
    ("NX / DEP", "Non-Executable Memory", "دفاعی که اجازه نمی‌دهد صفحه‌های داده (مثل پشته) به‌عنوان کد اجرا شوند."),
    ("ASLR", "Address Space Layout Randomization", "تصادفی‌سازی آدرس پایهٔ ناحیه‌های حافظه در هر اجرا؛ آفست‌های درون هر ناحیه معمولاً ثابت می‌مانند."),
    ("PIE", "Position-Independent Executable", "برنامه‌ای که برای اجرا در آدرس پایهٔ تصادفی کامپایل شده است."),
    ("ROP", "Return-Oriented Programming", "ساخت برنامه از قطعه‌کدهای موجود (gadget) که با دستور بازگشت به هم زنجیر می‌شوند."),
    ("JOP / COP", "Jump / Call-Oriented Programming", "کدگزینی با پرش‌ها یا فراخوانی‌های غیرمستقیم، وقتی بازگشت‌ها محافظت شده‌اند."),
    ("CFI", "Control-Flow Integrity", "مجموعه‌ای از سازوکارها که جریان کنترل غیرمستقیم را به هدف‌های مجاز محدود می‌کند."),
    ("CET", "Control-flow Enforcement Technology", "دفاع سخت‌افزاری اینتل شامل پشتهٔ سایه برای بازگشت‌ها و IBT برای پرش‌های غیرمستقیم."),
    ("PAC", "Pointer Authentication", "امضای رمزنگاری اشاره‌گرها در ARM برای تشخیص دستکاری آدرس."),
    ("MTE", "Memory Tagging Extension", "برچسب‌گذاری تخصیص‌های حافظه و بررسی تطابق برچسب در دسترسی‌ها در ARM."),
    ("شل‌کد", "Shellcode", "کد ماشین کوچک و موقعیت‌مستقل که وظیفهٔ مشخصی را در سطح پردازنده انجام می‌دهد؛ امروزه به‌شدت محدود شده است."),
    ("syscall", "System Call", "دروازهٔ کنترل‌شدهٔ برنامهٔ کاربر برای درخواست سرویس از هسته."),
    ("tcache", "Thread-Cache", "کش سریع هر رشته در glibc برای تخصیص‌های کوچک که نخستین مسیر malloc/free است."),
    ("UAF", "Use-After-Free", "استفاده از اشاره‌گری به شیئی که آزاد شده و ممکن است با دادهٔ دیگری بازتخصیص شده باشد."),
    ("سردرگمی نوع", "Type Confusion", "تفسیر داده به‌عنوان نوعی غیر از نوع واقعی آن که منجر به دسترسی یا فراخوانی نامعتبر می‌شود."),
    ("JIT", "Just-In-Time Compilation", "کامپایل کد در زمان اجرا بر اساس نوع‌های مشاهده‌شده؛ گمانه‌زنی سریع اما شکننده."),
    ("addrof / fakeobj", "آدرس شیء / شیء جعلی", "دو primitive مفهومی در بهره‌برداری موتورهای JS: نشت آدرس یک شیء و ساختن ارجاع به شیئی در آدرس دلخواه."),
    ("جعبه‌شنی", "Sandbox", "لایه‌ای از محدودیت‌ها (مثل seccomp-bpf) که آسیب دیدن renderer را به آسیب دیدن کل سیستم تبدیل نمی‌کند."),
    ("SLUB", "SLUB Allocator", "تخصیص‌دهندهٔ هیپ هستهٔ لینوکس که اشیاء هم‌اندازه را در slab‌ها نگه می‌دارد."),
    ("KASLR", "Kernel ASLR", "تصادفی‌سازی آدرس پایهٔ هسته؛ نیازمند نشت اطلاعات برای هدف‌گیری دقیق."),
    ("SMEP / SMAP", "Supervisor Mode Execution/Access Prevention", "دفاع‌های سخت‌افزاری که اجرای کد کاربر یا دسترسی هسته به دادهٔ کاربر را در حالت هسته محدود می‌کنند."),
    ("VBS", "Virtualization-Based Security", "استفاده از hypervisor برای جدا کردن لایه‌های امنیتی از هستهٔ اصلی ویندوز."),
    ("فازینگ", "Fuzzing", "آزمون خودکار با ورودی‌های جهش‌یافته و پایش کرش یا پوشش کد برای یافتن باگ."),
    ("فازینگ پوششمحور", "Coverage-Guided Fuzzing", "فازینگی که از بازخورد پوشش کد برای نگه‌داشتن ورودی‌های جالب و هدایت جهش‌ها استفاده می‌کند."),
    ("Snapshot Fuzzing", "فازینگ عکس لحظه‌ای", "ذخیره و بازگردانی وضعیت هدف برای اجرای سریع و تکرارپذیر ورودی‌ها."),
    ("تحلیل ایستا", "Static Analysis", "بررسی کد بدون اجرای آن؛ از الگوهای سطحی تا تحلیل جریان داده و معنایی."),
    ("گونه‌یابی", "Variant Analysis", "جست‌وجوی نمونه‌های دیگر همان الگوی باگ در سراسر یک کدپایه یا مخزن."),
    ("اجرای نمادین", "Symbolic Execution", "اجرای برنامه روی مقادیر نمادین و جمع‌آوری قیدهای مسیر برای حل با SMT solver."),
    ("مقایسهٔ وصله", "Patch Diffing", "مقایسهٔ نسخهٔ پیش و پس از وصله برای یافتن ریشهٔ باگ و محرک آن."),
    ("N-Day", "N-Day", "آسیب‌پذیری‌ای که وصله‌اش منتشر شده اما همچنان روی سیستم‌های وصله‌نشده فعال است."),
]

# Chapter 1-34 and appendices are imported from separate modules to keep sources manageable.
from dev_chapters_a import A as _A  # noqa: E402
from dev_chapters_b import B as _B  # noqa: E402
from dev_chapters_c import C as _C  # noqa: E402
from dev_chapters_d import D as _D  # noqa: E402
from dev_appendices import APPS  # noqa: E402

CHAPTERS = _A + _B + _C + _D
APPENDICES = APPS
