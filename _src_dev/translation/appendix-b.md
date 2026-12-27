# مرجع ابزارها

راهنمای فشرده (cheat-sheet) برای ابزارهایی که این کتاب بر آن‌ها تکیه دارد. این مرجع برای ورق‌زدن سریع است، نه فصلی که بخواهید یک‌باره از ابتدا تا انتها بخوانید.

## pwntools

جعبه‌ابزار اکسپلویت‌نویسی پایتون که تقریباً در همهٔ فصل‌ها استفاده می‌شود.

```python
from pwn import *
context.binary = elf = ELF('./target')      # تنظیم معماری/تعداد بیت‌ها/ترتیب بایت از روی باینری
context.log_level = 'debug'                  # نمایش بایت‌ها روی بستر ارتباطی

io = process('./target')                    # محلی
io = remote('host', 1337)                   # شبکه
io = gdb.debug('./target', gdbscript='b main\nc')

io.recvuntil(b'> '); io.sendline(b'payload')
io.recvline(); io.recvn(8)
leak = u64(io.recv(6).ljust(8, b'\x00'))    # باز کردن (unpack) یک نشت ۶ بایتی

p64(0xdeadbeef); p32(...); u64(...)         # بسته‌بندی/بازکردن (pack/unpack)
cyclic(200); cyclic_find(0x6161616c)        # یافتن آفست De Bruijn
rop = ROP(elf); rop.raw(...); rop.call('system', [next(elf.search(b'/bin/sh'))])
print(rop.dump()); payload = rop.chain()

elf.sym['win']; elf.got['puts']; elf.plt['puts']; libc.address = leak - libc.sym['puts']
io.interactive()
```

> **نکته:** اسکریپت حل را با GDB، یا REMOTE به‌همراه host و port، یا بدون هیچ‌کدام، با استفاده از شیء args اجرا کنید (به common/exploit_helpers.py نگاه کنید).

## pwndbg (gdb)

رابط جلویی (front-end) دیباگر که کتاب فرض می‌کند. یک‌بار بارگذاریش کنید (در آزمایشگاه، ~/.gdbinit آن را source می‌کند).

```gdb
checksec                  # mitigationهای فعلی باینری
vmmap                     # نقشهٔ حافظه؛ یافتن پایه‌های libc/heap/stack
telescope $rsp 24        # نمایش هوشمند پشته همراه با dereference
context                  # رجیسترها + کد + پشته در یک نما
b *main+123 ; c          # توقف در یک آدرس؛ ادامه
piebase / libc           # چاپ پایهٔ بارگذاری PIE و libc
heap ; bins ; vis        # هپ glibc: chunkها، binها و نمایش بصری
find /bin/sh ; search     # جست‌وجوی بایت‌ها در حافظه
p $rsp & 0xf             # تأیید هم‌ترازی ۱۶ بایتی پیش از gadget فراخوانی
xinfo <addr>             # این آدرس چیست؟ (کدام نگاشت، چه آفستی)
```

> **نکته:** GEF ( gef ) معادل‌هایی ارائه می‌دهد ( vmmap ، heap chunks ، pattern create/search ) اگر آن را ترجیح می‌دهید.

## ROPgadget و ropper

یافتن gadgetها برای زنجیرهٔ ROP/JOP.

```bash
ROPgadget --binary ./target --only 'pop|ret'
ROPgadget --binary ./libc.so.6 --ropchain
ropper -f ./target --search 'pop rdi; ret'
ropper -f ./target --search 'mov qword ptr [%], %'   # gadgetهای write-what-where
ropper --file ./target --jop                           # dispatcherهای JOP
```

## one_gadget

یافتن gadgetهای تک‌فراخوانی execve('/bin/sh') در یک libc به‌همراه محدودیت‌هایشان.

```bash
one_gadget ./libc.so.6           # فهرست آفست‌ها و محدودیت‌های رجیستر/پشته‌ای که هرکدام نیاز دارند
```

> **نکته:** همیشه محدودیت‌های چاپ‌شده را بررسی کنید—یک one_gadget فقط وقتی کار می‌کند که پیش‌شرط‌هایش در محل فراخوانی برقرار باشند.

## seccomp-tools

پیش از برنامه‌ریزی برای payload شل‌کد، فیلتر فراخوانی سیستمی هدف را بررسی کنید.

```bash
seccomp-tools dump ./target        # دیس‌اسمبل کردن فیلتر seccomp-bpf نصب‌شده
```

> **نکته:** اگر execve مسدود باشد، به‌جای شل به یک payload از نوع open/read/write (ORW) نیاز خواهید داشت.

## Ghidra

مجموعهٔ رایگان مهندسی معکوس که در فصل ۴ استفاده می‌شود.

```text
واردکردن یک باینری → auto-analyze → مرور Decompiler (پنجرهٔ سمت راست).
تغییر نام/نوع متغیرها (L / Ctrl-L) برای خوانا شدن دی‌کامپایل.
Window → Function Graph برای نمای CFG.
Script Manager / کنسول Python (Jython) برای خودکارسازی؛
headless: analyzeHeadless <proj_dir> <proj> -import ./target -postScript myscript.py
```

> **نکته:** Binary Ninja و IDA Pro جایگزین‌های تجاری با گردش‌کارهای مشابه و دی‌کامپایلرهای قوی‌تر هستند.

## angr

اجرای نمادین/هم‌راه (concolic) (فصل ۳۲).

```python
import angr, claripy
proj = angr.Project('./target', auto_load_libs=False)
state = proj.factory.entry_state()
simgr = proj.factory.simulation_manager(state)
simgr.explore(find=0x401337, avoid=[0x401300])     # رسیدن به یک آدرس هدف
print(simgr.found[0].posix.dumps(0))               # ورودی stdin که به آنجا می‌رسد
```

## CodeQL

تحلیل معنایی کد و تحلیل گونه‌ها (variant analysis) (فصل ۳۱).

```bash
codeql database create db --language=cpp --command 'make'
codeql database analyze db my-queries.qls --format=sarif-latest --output=out.sarif
```

> **نکته:** پرس‌وجوها را در QL بنویسید تا یک جریان آلودگی (taint flow) از source به sink را مدل کنید، سپس هر جایی را که آن جریان رخ می‌دهد شکار کنید.

## WinDbg با Time Travel Debugging

برای فصل‌های ویندوز (۱۸، ۲۷). یک‌بار ضبط کنید، سپس در اجرای دقیق به عقب و جلو قدم بزنید.

```text
File → Start debugging → Launch executable (advanced) → Record with Time Travel Debugging
!ttd / g- (go back) / p- (step back) / t (step)
dx @$curprocess.TTD.Calls("kernelbase!VirtualAlloc")   # پرس‌وجوی هر فراخوانی در ردگیری
!heap ; !address ; dt nt!_EPROCESS <addr>              # نماهای هپ، حافظه و ساختارها
lm ; x module!sym*                                     # ماژول‌ها و نمادها
```

> **نکته:** TTD عبارت «بازتولید crash» را به «جست‌وجو در ضبط» تبدیل می‌کند، که برای باگ‌های سخت‌رخداد (hard-to-hit) دگرگون‌کننده است.

## انتخاب سریع

| می‌خواهید… | ابزار |
|---|---|
| یک اکسپلویت را اسکریپت‌نویسی کنید | pwntools |
| وضعیت/هپ را به‌صورت زنده بررسی کنید | pwndbg (یا GEF) |
| gadgetهای ROP/JOP را پیدا کنید | ROPgadget، ropper |
| یک execve تک‌مرحله‌ای را پیدا کنید | one_gadget |
| یک فیلتر فراخوانی سیستمی را ببینید | seccomp-tools |
| یک باینری را به‌صورت ایستا بفهمید | Ghidra (Binary Ninja / IDA) |
| محدودیت‌ها را حل کنید / به یک حالت برسید | angr |
| هر گونه‌ای از یک باگ را پیدا کنید | CodeQL (weggli، Semgrep) |
| ویندوز را با عقب‌گرد دیباگ کنید | WinDbg + TTD |

**جدول ب-۱.** سراغ کدام ابزار برویم
