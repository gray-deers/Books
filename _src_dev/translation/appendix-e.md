# مطالعهٔ بیشتر و منابع پژوهشی

این حوزه آن‌قدر سریع پیش می‌رود که هر فهرست مطالعه‌ای تنها یک تصویر لحظه‌ای است. آنچه در ادامه می‌آید مجموعه‌ای گزیده و ماندگار از نقاط شروع است: مقالات بنیادینی که هنوز هم شکل‌دهندهٔ طرز فکر ما هستند، کتاب‌هایی که ارزش داشتن را دارند، وبلاگ‌ها و نوشته‌هایی که مرزهای کنونی را مستند می‌کنند، و منابع عملی که در آن‌ها واقعاً مهارت پیدا می‌کنید. همهٔ موارد اینجا واقعی و قابل بررسی‌اند؛ بروید و خودتان راستی‌آزمایی کنید.

## مقالات بنیادین

- Aleph One، «Smashing the Stack for Fun and Profit»، Phrack 49 (1996). سند مبدأ. آن را به‌عنوان تاریخ بخوانید.
- H. Shacham، «The Geometry of Innocent Flesh on the Bone: Return-into-libc Without Function Calls»، ACM CCS (2007). ROP در اینجا متولد می‌شود.
- M. Abadi، M. Budiu، Ú. Erlingsson، J. Ligatti، «Control-Flow Integrity»، ACM CCS (2005). ایدهٔ پشت CFG/CFI.
- L. Szekeres، M. Payer، T. Wei، D. Song، «SoK: Eternal War in Memory»، IEEE S&P (2013). بهترین نقشهٔ یکپارچه از چشم‌انداز آلودگی حافظه (memory corruption).
- N. Carlini و همکاران، «Control-Flow Bending» و E. Göktaş و همکاران، «Out of Control: Overcoming Control-Flow Integrity»، IEEE S&P (2014). چرا CFI درشت‌دانه کافی نیست.
- F. Schuster و همکاران، «Counterfeit Object-Oriented Programming»، IEEE S&P (2015)، و H. Hu و همکاران، «Data-Oriented Programming»، IEEE S&P (2016). چرخش به‌سوی حملات صرفاً داده‌ای (data-only) که CET و PAC همه را به آن سوق می‌دهند.
- J. Ravichandran و همکاران، «PACMAN: Attacking ARM Pointer Authentication with Speculative Execution»، ISCA (2022). پیشرفته‌ترین وضعیت هنر در برابر PAC.

## کتاب‌ها

- Andriesse، Practical Binary Analysis (No Starch، 2018) — همراه مدرن تحلیل دودویی (binary analysis) و ابزارسازی (instrumentation) برای این کتاب.
- Dowd، McDonald، Schuh، The Art of Software Security Assessment (Addison-Wesley، 2006) — هنوز هم انجیل یافتن باگ از راه خواندن کد است.
- Anley، Heasman، Lindner، Richarte، The Shellcoder’s Handbook، ویرایش دوم — مبانی کلاسیک بهره‌کشی (exploitation).
- Perla و Oldani، A Guide to Kernel Exploitation — در جزئیات قدیمی، اما در روش ماندگار.
- Russinovich، Solomon، Ionescu، Allievi، Windows Internals (ویرایش هفتم) — برای فصل‌های ویندوز ضروری است.
- Yosifovich و همکاران / مراجع برنامه‌نویسی هستهٔ ویندوز، و Klein، A Bug Hunter’s Diary — کتاب دوم تور کوتاه و عالی‌ای از باگ‌های واقعی، از کشف تا بهره‌کشی است.

## وبلاگ‌ها و نوشته‌های دنیای واقعی

- Google Project Zero (googleprojectzero.blogspot.com) — تک‌منبع ارزشمند و مستمر. زنجیره‌های کامل مرورگر و هسته، و مجموعهٔ سالانهٔ «In-the-Wild 0-day» را بخوانید.
- saelo، «Attacking JavaScript Engines»، Phrack 70، و به‌طور کلی آرشیو Phrack — هنوز هم شفاف‌ترین مسیر ورود به بهره‌کشی JIT است.
- وبلاگ‌های مهندسی فروشندگان: وبلاگ V8 (v8.dev/blog) برای جزئیات درونی موتور، و نوشته‌های امنیتی Chromium/Chrome برای جعبه‌شنی (sandbox) و Mojo.
- مجموعهٔ بهره‌کشی هستهٔ لینوکس xairy (github.com/xairy/linux-kernel-exploitation) — نمایه‌ای گزیده و به‌روز از نوشته‌های تکنیک‌های هسته.
- how2heap (github.com/shellphish/how2heap) — نمایش‌های قابل‌اجرا از هر تکنیک هیپ glibc، نسخه‌بندی‌شده بر اساس libc.

## عملی: جایی که واقعاً مهارت پیدا می‌کنید

- pwn.college — برنامهٔ درسی ساخت‌یافته و رایگان از مقدماتی تا پیشرفته، همراه با چالش‌های نمره‌دار.
- ROP Emporium (ropemporium.com) — چالش‌های متمرکز بر ROP در معماری‌های مختلف، از جمله AArch64.
- Exploit Education (exploit.education، مجموعهٔ Phoenix/Nebula) — تمرین‌های تدریجی آلودگی حافظه.
- pwnable.kr / pwnable.tw — بازی‌های جنگی کلاسیک که شهود واقعی می‌سازند.
- Nightmare (guyinatuxedo.github.io) — دورهٔ رایگان و جامع pwn در CTF، ساخته‌شده حول چالش‌های حل‌شده.
- Azeria Labs (azeria-labs.com) — بهترین مقدمهٔ رایگان برای اسمبلی و بهره‌کشی ARM/AArch64.
- CTFها — آن‌ها را بازی کنید. دسته‌های pwn در CTFهای سطح بالا جایی هستند که تکنیک‌های مدرن نخستین‌بار در آن‌ها ابداع و منتشر می‌شوند.

## مستندات ابزارها

- راهنماهای pwntools (docs.pwntools.com)، pwndbg و GEF.
- AFL++ (aflplus.plus) و libFuzzer (مستندات LLVM)؛ Fuzzing101 از Antonio Morales برای شروعی هدایت‌شده؛
- مستندات syzkaller برای فازینگ هسته.
- مستندات CodeQL و وبلاگ GitHub Security Lab برای تحلیل واریانت (variant analysis)؛ مستندات و نمونه‌های angr برای اجرای نمادین (symbolic execution).
- مستندات Ghidra و مواد دورهٔ Ghidra از NSA.

## به‌روز ماندن

حساب‌های پژوهشی امنیت و فهرست‌های ایمیل (oss-security، فهرست full-disclosure) را دنبال کنید، مسیرهای کنفرانسی را که پژوهش تهاجمی منتشر می‌کنند تماشا کنید — USENIX Security، IEEE S&P، ACM CCS، NDSS، Black Hat، OffensiveCon، REcon و Hardwear.io — و وصله‌ها را بخوانید. حجم چشمگیری از دانش مرزی از طریق پیام‌های کامیت، پیگیرهای باگ و نوشته‌های افشاگری که پس از آن‌ها می‌آید منتقل می‌شود. پژوهشی که اصلاحیه را می‌خواند، باگ را می‌فهمد.
