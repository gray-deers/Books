
  /* ======================================================================
     LAB 0x300 — Stack overflow simulator
     ====================================================================== */
  register("stack", {
    html: `
      <div class="lab-grid-2">
        <div>
          <div class="lab-field">
            <label for="stackInput">ورودی کاربر (ASCII) — بایت‌ها داخل بافر نوشته می‌شوند</label>
            <input class="lab-input ltr" id="stackInput" data-role="input" value="AAAA" maxlength="40" spellcheck="false" autocomplete="off">
          </div>
          <div class="lab-btn-row" style="margin-bottom:14px">
            <button class="lab-preset" data-fill="16">۱۶ بایت</button>
            <button class="lab-preset" data-fill="20">۲۰ بایت</button>
            <button class="lab-preset" data-fill="24">۲۴ بایت</button>
            <button class="lab-preset" data-fill="32">۳۲ بایت</button>
          </div>
          <label class="check-item" style="margin-bottom:14px">
            <input type="checkbox" data-role="canary" checked> Stack Canary فعال باشد
          </label>
          <div class="lab-status" data-role="status"></div>
        </div>
        <div>
          <div class="stack-slots" data-role="slots"></div>
          <div class="lab-meter-line" style="margin-top:14px"><span>پرشدگی بافر</span><div class="meter-bar"><i data-role="bufbar"></i></div><b data-role="bufpct">0%</b></div>
          <div class="lab-meter-line"><span>بازنویسی آدرس بازگشت</span><div class="meter-bar danger"><i data-role="ctrlbar"></i></div><b class="bad" data-role="ctrlpct">0%</b></div>
        </div>
      </div>
      <p class="lab-note"><b>مدل ساده‌شده (x86 32-bit):</b> بافر ۱۶ بایتی، سپس canary چهاربایتی (در صورت فعال بودن)، saved RBP و آدرس بازگشت. آدرس‌ها و canary ساختگی‌اند و هیچ کدی اجرا نمی‌شود؛ فقط منطق بازنویسی را می‌بینی.</p>
    `,
    init(root) {
      const input = root.querySelector('[data-role="input"]');
      const canaryBox = root.querySelector('[data-role="canary"]');
      const slotsEl = root.querySelector('[data-role="slots"]');
      const status = root.querySelector('[data-role="status"]');
      const bufBar = root.querySelector('[data-role="bufbar"]');
      const ctrlBar = root.querySelector('[data-role="ctrlbar"]');
      const bufPct = root.querySelector('[data-role="bufpct"]');
      const ctrlPct = root.querySelector('[data-role="ctrlpct"]');
      const CANARY = [0xa1, 0xb2, 0xc3, 0xd4];
      const RBP = [0xf0, 0x1a, 0x9b, 0xff];
      const RET = [0xb0, 0x84, 0x04, 0x08];

      function slotRow(label, cls, bytes) {
        return `<div class="stack-slot-row ${cls}"><span class="slot-label">${label}</span><span class="slot-bytes">${hexBytes(bytes)}</span></div>`;
      }

      function render() {
        const canaryOn = canaryBox.checked;
        const canaryStart = 16;
        const rbpStart = canaryOn ? 20 : 16;
        const retStart = rbpStart + 4;
        const total = retStart + 4;
        const base = [0, 0, 0, 0];
        if (canaryOn) base.push(...CANARY);
        base.push(...RBP, ...RET);
        const mem = base.slice(0, total);
        const typed = asciiBytes(input.value, total);
        const len = typed.length;
        for (let i = 0; i < len; i++) mem[i] = typed[i];

        let html = "";
        for (let row = 0; row < 4; row++) {
          const s = row * 4;
          const mod = len > s && len < 16;
          html += slotRow("buf[" + row + "]", "buf" + (mod ? " corrupt" : ""), mem.slice(s, s + 4));
        }
        if (canaryOn) {
          const cm = len > canaryStart;
          html += slotRow("canary", "canary" + (cm ? " canary-bad" : ""), mem.slice(canaryStart, canaryStart + 4));
        }
        const rbpMod = len > rbpStart;
        html += slotRow("saved rbp", "rbp" + (rbpMod ? " corrupt" : ""), mem.slice(rbpStart, rbpStart + 4));
        const retOver = clamp(len - retStart, 0, 4);
        html += slotRow("ret addr", "ret" + (retOver > 0 ? " corrupt" : ""), mem.slice(retStart, retStart + 4));
        slotsEl.innerHTML = html;

        const buf = clamp(len / 16, 0, 1) * 100;
        const ctrl = (retOver / 4) * 100;
        bufBar.style.width = buf + "%";
        ctrlBar.style.width = ctrl + "%";
        bufPct.textContent = Math.round(buf) + "%";
        ctrlPct.textContent = Math.round(ctrl) + "%";

        let state = "good", msg = "";
        if (len <= 16) {
          state = "good";
          msg = "ورودی داخل بافر جا شده و آدرس بازگشت دست‌نخورده است. مرز امن همین‌جاست: ۱۶ بایت.";
        } else if (canaryOn) {
          state = "bad";
          msg = "Canary (چهار بایت پس از بافر) بازنویسی شد. در یک سیستم واقعی، بررسی canary پیش از بازگشت از تابع شکست می‌خورد و فرایند پیش از رسیدن به آدرس بازگشت متوقف می‌شود. canary را خاموش کن تا ادامهٔ سرریز را ببینی.";
        } else if (len <= 20) {
          state = "warn";
          msg = "saved RBP بازنویسی شد، اما آدرس بازگشت هنوز سالم است. چارچوب پشته خراب شده و بازگشت از تابع احتمالاً به کرش منجر می‌شود.";
        } else if (len <= 24) {
          state = "bad";
          msg = "آدرس بازگشت به‌صورت جزئی بازنویسی شد. در یک برنامهٔ واقعی، پرش به آدرس ناقص و نامعتبر تقریباً همیشه کرش است؛ مهاجم باید آدرس را کامل و دقیق بازنویسی کند.";
        } else {
          state = "bad";
          msg = "آدرس بازگشت کامل بازنویسی شد. در سناریوی آسیب‌پذیر، مهاجم می‌تواند مقصد بازگشت را تعیین کند؛ در این شبیه‌ساز فقط بایت‌های ورودی نوشته می‌شوند و هیچ کدی اجرا نمی‌شود.";
        }
        status.className = "lab-status " + state;
        status.textContent = msg;
      }

      input.addEventListener("input", render);
      canaryBox.addEventListener("change", render);
      root.querySelectorAll("[data-fill]").forEach(b => b.addEventListener("click", () => {
        input.value = "A".repeat(parseInt(b.dataset.fill, 10));
        render();
      }));
      render();
    }
  });

  /* ======================================================================
     LAB 0x300 — Format string explorer (toy stack)
     ====================================================================== */
  register("fmt", {
    html: `
      <div class="lab-field">
        <label for="fmtInput">رشتهٔ ورودی — جایی که برنامهٔ آسیب‌پذیر آن را به‌عنوان format به printf می‌دهد</label>
        <input class="lab-input ltr" id="fmtInput" data-role="fmt" value="%x.%x.%x.%x" maxlength="80" spellcheck="false" autocomplete="off">
      </div>
      <div class="fmt-presets">
        <button class="lab-preset" data-fmt="%x.%x.%x.%x">%x.%x.%x.%x</button>
        <button class="lab-preset" data-fmt="%08x|%08x|%08x">%08x|%08x|%08x</button>
        <button class="lab-preset" data-fmt="%2$x.%4$x.%6$x">%2$x.%4$x.%6$x</button>
        <button class="lab-preset" data-fmt="%p.%p.%p">%p.%p.%p</button>
        <button class="lab-preset" data-fmt="AAAA.%x.%x.%n">%n (مسدود)</button>
      </div>
      <div class="fmt-output" data-role="out" aria-live="polite"></div>
      <div class="lab-kv" style="margin-top:12px">
        <div><small>تبدیل‌های مصرف‌شده</small><b class="cy" data-role="consumed">0</b></div>
        <div><small>طول خروجی (بایت)</small><b data-role="bytes">0</b></div>
        <div><small>نوشتن در حافظه (%n)</small><b class="pk" data-role="write">not used</b></div>
      </div>
      <div class="lab-status" data-role="status"></div>
      <p class="lab-note"><b>پشتهٔ ساختگی:</b> ۱۲ مقدار آماده در آرگومان‌های بعدی printf. در این شبیه‌ساز فقط <code>%x</code>، <code>%p</code>، <code>%n</code> و positional مثل <code>%2$x</code> پردازش می‌شوند؛ نوشتن واقعی <code>%n</code> مسدود است.</p>
    `,
    init(root) {
      const input = root.querySelector('[data-role="fmt"]');
      const outEl = root.querySelector('[data-role="out"]');
      const consumedEl = root.querySelector('[data-role="consumed"]');
      const bytesEl = root.querySelector('[data-role="bytes"]');
      const writeEl = root.querySelector('[data-role="write"]');
      const status = root.querySelector('[data-role="status"]');
      const STACK = [0x0804a1f0, 0x41414141, 0x0000002a, 0xdeadbeef, 0xbffff3c8, 0x00000000, 0x7ffff7dd, 0x43434343, 0x00414243, 0x000000ff, 0x0804c010, 0x42424242];

      function run() {
        const src = input.value;
        const re = /%(\d+\$)?(0)?(\d+)?([xXpn%])/g;
        let html = "", plain = "", last = 0, cursor = 0, consumed = 0, maxArg = 0, wrote = false, m;
        while ((m = re.exec(src))) {
          const lit = src.slice(last, m.index);
          html += esc(lit);
          plain += lit;
          const spec = m[4];
          if (spec === "%") {
            html += "%"; plain += "%";
          } else if (spec === "n") {
            const count = cursor;
            html += `<span class="fmt-lbl">[%n blocked: would write ${count} to memory]</span>`;
            plain += "[%n blocked]";
            wrote = true;
          } else {
            let idx;
            if (m[1]) idx = parseInt(m[1], 10) - 1;
            else { idx = cursor; cursor++; }
            if (idx < 0) idx = 0;
            const val = idx < STACK.length ? STACK[idx] : 0;
            let text;
            if (spec === "p") {
              text = "0x" + hex(val, 8).toLowerCase();
            } else {
              text = hex(val, 1);
              if (spec === "x") text = text.toLowerCase();
              const width = m[3] ? parseInt(m[3], 10) : 0;
              if (width > text.length) {
                const pad = m[2] ? "0" : " ";
                text = pad.repeat(Math.min(width - text.length, 16)) + text;
              }
            }
            html += `<span class="fmt-arg">${esc(text)}</span>`;
            plain += text;
            consumed++;
            if (idx + 1 > maxArg) maxArg = idx + 1;
          }
          last = re.lastIndex;
        }
        const tail = src.slice(last);
        html += esc(tail);
        plain += tail;

        outEl.innerHTML = html || '<span class="fmt-lbl">(empty)</span>';
        consumedEl.textContent = String(consumed);
        bytesEl.textContent = String(plain.length);
        writeEl.textContent = wrote ? "blocked" : "not used";

        if (wrote) {
          status.className = "lab-status bad";
          status.textContent = "نشانهٔ %n شناسایی شد. در یک برنامهٔ آسیب‌پذیر، %n تعداد بایت‌های نوشته‌شده تا این نقطه را در حافظه ذخیره می‌کند و می‌تواند آغازگر بازنویسی هدفمند باشد. این شبیه‌ساز آن را مسدود کرده است.";
        } else if (consumed > 0) {
          status.className = "lab-status warn";
          status.textContent = `${consumed} تبدیل از پشتهٔ ساختگی خوانده شد (بیشترین اندیس: ${maxArg}). اگر برنامه به‌جای printf("%s", input) از printf(input) استفاده کند، ورودی کاربر شکل خروجی و تعداد خواندن‌ها را کنترل می‌کند؛ این اولین قدم برای نشت آدرس‌هاست.`;
        } else {
          status.className = "lab-status good";
          status.textContent = "هیچ تبدیل معتبری وجود ندارد؛ خروجی فقط همان متن ورودی است. یک preset را انتخاب کن یا %x و %p را امتحان کن.";
        }
      }

      input.addEventListener("input", run);
      root.querySelectorAll("[data-fmt]").forEach(b => b.addEventListener("click", () => {
        input.value = b.dataset.fmt;
        run();
      }));
      run();
    }
  });

  /* ======================================================================
     LAB 0x400 — Simulated port scanner on fictional lab hosts
     ====================================================================== */
  const PORT_PROFILES = {
    "lab-node-07": {
      host: "10.10.7.42", label: "lab-node-07.lab.local",
      ports: [
        { port: 21, service: "ftp", state: "closed" },
        { port: 22, service: "ssh · OpenSSH 8.9", state: "open" },
        { port: 23, service: "telnet · BusyBox", state: "open" },
        { port: 80, service: "http · nginx 1.18", state: "open" },
        { port: 443, service: "https", state: "filtered" },
        { port: 3306, service: "mysql · handshake", state: "open" },
        { port: 445, service: "smb", state: "filtered" },
        { port: 8080, service: "http-alt", state: "closed" }
      ],
      summary: "Telnet با متن آشکار، MySQL در معرض اینترنت و SSH با احتمال گذرواژهٔ پیش‌فرض، وسوسه‌انگیزترین نقاط ورود از دید مهاجم‌اند. قدم بعدی در یک ارزیابی مجاز: بررسی نسخه، سیاست احراز هویت و وصل‌بودن سرویس به داده‌های حساس."
    },
    "fileserver": {
      host: "10.10.7.20", label: "fileserver.lab.local",
      ports: [
        { port: 21, service: "ftp · vsftpd 3.0", state: "open" },
        { port: 22, service: "ssh · OpenSSH 9.3", state: "open" },
        { port: 23, service: "telnet", state: "closed" },
        { port: 80, service: "http", state: "closed" },
        { port: 443, service: "https · internal CA", state: "open" },
        { port: 3306, service: "mysql", state: "filtered" },
        { port: 445, service: "smb · Samba 4.15", state: "open" },
        { port: 8080, service: "http-alt", state: "closed" }
      ],
      summary: "FTP، SMB و پورتال HTTPS داخلی سطح حملهٔ این فایل‌سرور را می‌سازند. از دید مهاجم، SMB و FTP معمولاً برای شمارش اشتراک‌ها و آزمون گذرواژهٔ ضعیف هدف‌اند؛ از دید مدافع، همین سرویس‌ها باید محدود به شبکهٔ مدیریتی باشند."
    }
  };

  register("ports", {
    html: `
      <div class="scan-controls">
        <div class="lab-field">
          <label for="scanTarget">هدف شبیه‌سازی‌شده (هیچ بستهٔ شبکه‌ای ارسال نمی‌شود)</label>
          <select class="lab-select ltr" id="scanTarget" data-role="target">
            <option value="lab-node-07">lab-node-07.lab.local · 10.10.7.42</option>
            <option value="fileserver">fileserver.lab.local · 10.10.7.20</option>
          </select>
        </div>
        <button class="lab-btn primary" type="button" data-role="scan">شروع اسکن</button>
        <button class="lab-btn" type="button" data-role="reset">پاک‌کردن</button>
      </div>
      <div class="progress-track"><i data-role="progress"></i></div>
      <div class="lab-terminal" data-role="log" aria-live="polite"><span class="t-mut">$ awaiting scan... (simulation only)</span></div>
      <div class="port-rows" data-role="rows"></div>
      <div class="lab-status" data-role="summary" style="display:none"></div>
      <p class="lab-note"><b>تفاوت اسکن واقعی:</b> در دنیای واقعی، SYN scan نیمه‌باز می‌فرستد و پاسخ‌ها را تفسیر می‌کند؛ اما حتی همین کار روی هدف بدون مجوز، تهاجم است. اینجا همه‌چیز از یک جدول ثابت و تایمر مرورگر می‌آید.</p>
    `,
    init(root) {
      const target = root.querySelector('[data-role="target"]');
      const scanBtn = root.querySelector('[data-role="scan"]');
      const resetBtn = root.querySelector('[data-role="reset"]');
      const progress = root.querySelector('[data-role="progress"]');
      const logEl = root.querySelector('[data-role="log"]');
      const rowsEl = root.querySelector('[data-role="rows"]');
      const summary = root.querySelector('[data-role="summary"]');
      let scanId = 0;
      let scanning = false;
      const wait = ms => new Promise(resolve => setTimeout(resolve, ms));

      function resetState() {
        scanId++;
        scanning = false;
        scanBtn.disabled = false;
        scanBtn.textContent = "شروع اسکن";
        progress.style.width = "0%";
        logEl.innerHTML = '<span class="t-mut">$ awaiting scan... (simulation only)</span>';
        rowsEl.innerHTML = "";
        summary.style.display = "none";
      }

      function appendLog(html) {
        logEl.insertAdjacentHTML("beforeend", "\n" + html);
        logEl.scrollTop = logEl.scrollHeight;
      }

      async function scan() {
        if (scanning) return;
        const p = PORT_PROFILES[target.value];
        const id = ++scanId;
        scanning = true;
        scanBtn.disabled = true;
        scanBtn.textContent = "در حال اسکن…";
        progress.style.width = "0%";
        logEl.innerHTML = "";
        rowsEl.innerHTML = "";
        summary.style.display = "none";

        appendLog(`<span class="t-mut">$</span> <span class="t-cy">simscan</span> -sS -sV -p ${p.ports.map(x => x.port).join(",")} ${p.host}`);
        appendLog(`<span class="t-mut">[*] target ${esc(p.label)} — simulated profile</span>`);
        await wait(380);
        if (id !== scanId) return;

        for (let i = 0; i < p.ports.length; i++) {
          await wait(280 + Math.random() * 150);
          if (id !== scanId) return;
          const item = p.ports[i];
          const cls = item.state === "open" ? "t-ok" : item.state === "filtered" ? "t-warn" : "t-mut";
          appendLog(`<span class="${cls}">[${item.state.padEnd(8)}]</span> ${String(item.port).padStart(4, " ")}/tcp  ${esc(item.service)}`);
          const row = document.createElement("div");
          row.className = "port-row";
          row.innerHTML = `<span class="pnum">${item.port}/tcp</span><span class="psvc">${esc(item.service)}</span><span class="state-chip ${item.state}">${item.state}</span>`;
          rowsEl.appendChild(row);
          progress.style.width = (((i + 1) / p.ports.length) * 100).toFixed(1) + "%";
        }
        if (id !== scanId) return;
        const open = p.ports.filter(x => x.state === "open");
        appendLog(`<span class="t-cy">[done]</span> ${open.length} open · ${p.ports.filter(x => x.state === "closed").length} closed · ${p.ports.filter(x => x.state === "filtered").length} filtered`);
        summary.style.display = "flex";
        summary.className = "lab-status warn";
        summary.innerHTML = `<span><b>${open.length} سرویس باز</b> روی ${esc(p.label)} پیدا شد. ${esc(p.summary)}</span>`;
        scanning = false;
        scanBtn.disabled = false;
        scanBtn.textContent = "اسکن دوباره";
      }

      scanBtn.addEventListener("click", scan);
      resetBtn.addEventListener("click", resetState);
      target.addEventListener("change", resetState);
    }
  });

  /* ======================================================================
     LAB 0x500 — Byte encoder / forbidden-byte toy
     ====================================================================== */
  register("encode", {
    html: `
      <div class="lab-grid-2">
        <div>
          <div class="lab-field">
            <label for="encText">رشتهٔ ورودی (ASCII، حداکثر ۲۴ بایت)</label>
            <input class="lab-input ltr" id="encText" data-role="text" value="HELLO-LAB" maxlength="24" spellcheck="false" autocomplete="off">
          </div>
          <div class="lab-field">
            <span class="lab-label">بایت‌های ممنوع</span>
            <div class="check-grid">
              <label class="check-item"><input type="checkbox" data-forbid="0" checked> 0x00 · NUL</label>
              <label class="check-item"><input type="checkbox" data-forbid="10" checked> 0x0a · LF</label>
              <label class="check-item"><input type="checkbox" data-forbid="13" checked> 0x0d · CR</label>
              <label class="check-item"><input type="checkbox" data-forbid="32"> 0x20 · SPACE</label>
            </div>
          </div>
        </div>
        <div>
          <div class="lab-field">
            <label for="encKey">کلید XOR: <span data-role="keyLabel" dir="ltr">0x01</span></label>
            <input class="lab-range" id="encKey" type="range" min="1" max="255" value="1" data-role="key">
            <div class="lab-btn-row" style="margin-top:6px">
              <button class="lab-btn" type="button" data-role="auto">پیدا کردن کلید بدون بایت ممنوع</button>
            </div>
          </div>
          <div class="lab-kv">
            <div><small>طول ورودی</small><b class="cy" data-role="len">0</b></div>
            <div><small>بایت ممنوع در خروجی</small><b class="pk" data-role="bad">0</b></div>
            <div><small>وضعیت خروجی</small><b class="acc" data-role="state">—</b></div>
          </div>
        </div>
      </div>
      <div class="hex-table-wrap">
        <table class="hex-table">
          <thead><tr><th>char</th><th>ascii</th><th>key</th><th>out</th><th>out char</th></tr></thead>
          <tbody data-role="rows"></tbody>
        </table>
      </div>
      <div class="lab-status" data-role="status"></div>
      <p class="lab-note"><b>ایدهٔ encoder:</b> وقتی یک بایت در مسیر ورودی مجاز نیست (مثل NUL در رشته‌های C)، مهاجم payload را طوری رمز می‌کند که بایت‌های ممنوع در آن نباشند و یک دیکودر کوچک، پیش از اجرا آن را برمی‌گرداند. این آزمایشگاه فقط ریاضی XOR را نشان می‌دهد و هیچ کد اجرایی تولید نمی‌کند.</p>
    `,
    init(root) {
      const textInput = root.querySelector('[data-role="text"]');
      const keyInput = root.querySelector('[data-role="key"]');
      const keyLabel = root.querySelector('[data-role="keyLabel"]');
      const autoBtn = root.querySelector('[data-role="auto"]');
      const lenEl = root.querySelector('[data-role="len"]');
      const badEl = root.querySelector('[data-role="bad"]');
      const stateEl = root.querySelector('[data-role="state"]');
      const rowsEl = root.querySelector('[data-role="rows"]');
      const status = root.querySelector('[data-role="status"]');
      const forbidBoxes = Array.from(root.querySelectorAll('[data-forbid]'));

      function forbiddenSet() {
        const set = new Set();
        forbidBoxes.forEach(b => { if (b.checked) set.add(parseInt(b.dataset.forbid, 10)); });
        return set;
      }
      function bytes() { return asciiBytes(textInput.value, 24); }
      function findKey(forbidden, list) {
        for (let k = 1; k <= 255; k++) {
          if (forbidden.has(k)) continue;
          let ok = true;
          for (const b of list) { if (forbidden.has(b ^ k)) { ok = false; break; } }
          if (ok) return k;
        }
        return -1;
      }
      function printable(b) { return b >= 0x20 && b <= 0x7e ? String.fromCharCode(b) : "·"; }

      function refresh() {
        const list = bytes();
        const forbidden = forbiddenSet();
        const key = parseInt(keyInput.value, 10) || 1;
        const keyChar = printable(key);
        keyLabel.textContent = "0x" + hex(key, 2) + " · " + key + " (" + keyChar + ")";
        let badCount = 0, rows = "";
        list.forEach(b => {
          const out = b ^ key;
          const bad = forbidden.has(out);
          if (bad) badCount++;
          rows += `<tr><td>${esc(printable(b))}</td><td>${hex(b, 2)}</td><td>${hex(key, 2)}</td><td class="out${bad ? " bad" : ""}">${hex(out, 2)}</td><td class="${bad ? "bad" : "out"}">${esc(printable(out))}</td></tr>`;
        });
        rowsEl.innerHTML = rows || '<tr><td colspan="5" style="color:#8fa3b8">ورودی خالی است؛ یک رشته بنویس.</td></tr>';
        lenEl.textContent = String(list.length);
        badEl.textContent = String(badCount);
        stateEl.textContent = badCount === 0 ? "clean" : badCount + " bad";
        stateEl.className = badCount === 0 ? "acc" : "pk";

        if (!list.length) {
          status.className = "lab-status";
          status.textContent = "یک رشتهٔ ASCII بنویس تا بایت‌هایش با کلید XOR شوند.";
        } else if (badCount > 0) {
          status.className = "lab-status bad";
          status.textContent = `خروجی ${badCount} بایت ممنوع دارد. در یک مسیر واقعی، این بایت‌ها می‌توانند باعث قطع‌شدن رشته، رد شدن ورودی یا شکست decoder stub شوند. کلید را عوض کن یا دکمهٔ پیدا کردن کلید را بزن.`;
        } else {
          status.className = "lab-status good";
          status.textContent = "خروجی هیچ‌کدام از بایت‌های ممنوع انتخاب‌شده را ندارد. همین ایدهٔ ساده پایهٔ encoderهای واقعی است؛ آن‌ها معمولاً چند لایه رمزگذاری و یک دیکودر خودبازگشا اضافه می‌کنند تا محدودیت‌های بایت و طول را دور بزنند.";
        }
      }

      textInput.addEventListener("input", refresh);
      keyInput.addEventListener("input", refresh);
      forbidBoxes.forEach(b => b.addEventListener("change", refresh));
      autoBtn.addEventListener("click", () => {
        const forbidden = forbiddenSet();
        const k = findKey(forbidden, bytes());
        if (k > 0) {
          keyInput.value = String(k);
          refresh();
        } else {
          status.className = "lab-status bad";
          status.textContent = "با این مجموعه بایت ممنوع، هیچ کلید تک‌بایتی پیدا نشد. یکی از بایت‌های ممنوع را بردار یا ورودی را کوتاه‌تر کن.";
        }
      });
      refresh();
    }
  });
