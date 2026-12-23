/* ==========================================================================
   ART OF EXPLOITATION / FA — virtual lab engine (browser-only simulations)
   Every lab is a local toy model: no network calls, no binaries, no live target.
   ========================================================================== */
(function () {
  "use strict";

  const REG = {};

  function esc(s) {
    return String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }
  function hex(n, width) {
    return (n >>> 0).toString(16).toUpperCase().padStart(width || 2, "0");
  }
  function hexBytes(arr) {
    return arr.map(b => hex(b & 0xff, 2)).join(" ");
  }
  function asciiBytes(str, max, padByte) {
    const out = [];
    for (const ch of String(str)) {
      let c = ch.codePointAt(0);
      if (c < 0x20 || c > 0x7e) c = 0x3f;
      out.push(c);
      if (max && out.length >= max) break;
    }
    if (padByte != null && max) {
      while (out.length < max) out.push(padByte);
    }
    return out;
  }
  function bytesToText(arr) {
    return arr.map(b => (b >= 0x20 && b <= 0x7e) ? String.fromCharCode(b) : "·").join("");
  }
  function clamp(n, a, b) { return Math.max(a, Math.min(b, n)); }

  function register(id, def) { REG[id] = def; }

  /* ======================================================================
     LAB 0x100 — Rules of engagement / scope builder
     ====================================================================== */
  register("roe", {
    html: `
      <div class="lab-grid-2">
        <div>
          <div class="lab-field">
            <label for="roeTarget">هدف تمرین</label>
            <select class="lab-select" id="roeTarget" data-role="target">
              <option value="local">آزمایشگاه محلی ایزوله (VM / کانتینر)</option>
              <option value="owned">سرور شخصی خودم (محیط تولید)</option>
              <option value="third">سرویس شخص ثالث / اینترنت</option>
            </select>
          </div>
          <div class="check-grid" data-role="checks">
            <label class="check-item"><input type="checkbox" data-check="auth" checked> مجوز کتبی و امضاشده</label>
            <label class="check-item"><input type="checkbox" data-check="scope" checked> دامنهٔ دقیق (IP / دامنه / URL)</label>
            <label class="check-item"><input type="checkbox" data-check="window" checked> پنجرهٔ زمانی مشخص</label>
            <label class="check-item"><input type="checkbox" data-check="stop" checked> شرط توقف و راه تماس اضطراری</label>
            <label class="check-item"><input type="checkbox" data-check="data" checked> قواعد نگهداری و حذف داده</label>
            <label class="check-item"><input type="checkbox" data-check="report" checked> تعهد گزارش مسئولانه</label>
          </div>
        </div>
        <div class="scope-card" data-role="scopeCard"></div>
      </div>
      <div class="lab-status" data-role="status"></div>
      <p class="lab-note"><b>قاعدهٔ ساده:</b> اگر نمی‌توانی در یک جمله بگویی «چه چیزی، تا کِی، با چه مجوزی»، هنوز اجازهٔ شروع نداری.</p>
    `,
    init(root) {
      const target = root.querySelector('[data-role="target"]');
      const checks = Array.from(root.querySelectorAll('[data-check]'));
      const card = root.querySelector('[data-role="scopeCard"]');
      const status = root.querySelector('[data-role="status"]');
      const labels = { auth: "مجوز کتبی", scope: "دامنهٔ دقیق", window: "پنجرهٔ زمانی", stop: "شرط توقف", data: "قواعد داده", report: "گزارش مسئولانه" };

      function update() {
        const t = target.value;
        const missing = checks.filter(c => !c.checked).map(c => labels[c.dataset.check]);
        const scopeMap = {
          local: "lab-node-07.lab.local (10.10.7.42)",
          owned: "my-server.example (owned asset)",
          third: "third-party.example (NO CONTRACT)"
        };
        let state = "good";
        let msg = "";
        if (t === "third") {
          state = "bad";
          msg = "توقف. سرویس شخص ثالث بدون قرارداد رسمی و مجوز کتبی، هدف تمرین نیست؛ حتی اسکن سبک هم می‌تواند غیرقانونی باشد.";
        } else if (missing.length) {
          const critical = missing.includes("مجوز کتبی") || missing.includes("دامنهٔ دقیق");
          state = critical ? "bad" : "warn";
          msg = "توقف تا تکمیل موارد زیر: " + missing.join("، ") + ". بدون این کنترل‌ها، «آزمایش» به رفتار پرخطر تبدیل می‌شود.";
        } else if (t === "owned") {
          state = "warn";
          msg = "هدف متعلق به خودت است، اما محیط تولید است: دادهٔ واقعی کاربران را جدا کن، از شبکهٔ اصلی ایزوله کن و قبل از شروع snapshot بگیر.";
        } else {
          state = "good";
          msg = "دامنهٔ مجاز است. حالا می‌توانی وارد گام شناسایی شوی؛ هر یافته را با زمان و منبع ثبت کن و به محدوده پایبند بمان.";
        }
        status.className = "lab-status " + state;
        status.textContent = msg;

        const checkRows = Object.keys(labels).map(k => {
          const on = checks.find(c => c.dataset.check === k).checked;
          return `<li style="color:${on ? "#dbe8f4" : "#ffb454"}">${on ? "✓" : "✗"} ${labels[k]}</li>`;
        }).join("");
        card.innerHTML = `
          <h4>برگهٔ دامنهٔ آزمایش</h4>
          <ul class="scope-list">
            <li>هدف: ${esc(scopeMap[t])}</li>
            <li>پنجره: ۹۰ دقیقه · snapshot قبل و بعد</li>
            <li>توقف: نشت داده، ناپایداری سرویس یا خروج از دامنه</li>
          </ul>
          <span class="scope-code">scope  = ${t === "third" ? "OUT OF SCOPE — DO NOT TEST" : esc(scopeMap[t])}
window = 90m · snapshot = required
stop   = data exposure | instability | scope escape</span>
          <ul class="scope-list" style="margin-top:12px">${checkRows}</ul>
        `;
      }
      target.addEventListener("change", update);
      checks.forEach(c => c.addEventListener("change", update));
      update();
    }
  });

  /* ======================================================================
     LAB 0x200 — 32-bit bits / signedness / endianness viewer
     ====================================================================== */
  register("bits", {
    html: `
      <div class="bits-top">
        <div class="lab-field">
          <label for="bitsHex">مقدار ۳۲ بیتی (هگز)</label>
          <input class="lab-input ltr" id="bitsHex" data-role="hex" value="41424344" maxlength="10" spellcheck="false" autocomplete="off" inputmode="text">
        </div>
        <div class="lab-btn-row" data-role="presets" style="margin-bottom:2px">
          <button class="lab-preset" data-preset="41424344">0x41424344</button>
          <button class="lab-preset" data-preset="ffffffff">0xffffffff</button>
          <button class="lab-preset" data-preset="80000000">0x80000000</button>
          <button class="lab-preset" data-preset="7fffffff">0x7fffffff</button>
          <button class="lab-preset" data-preset="00000001">0x00000001</button>
        </div>
      </div>
      <div class="bit-grid" data-role="bits" role="group" aria-label="بیت‌های ۳۱ تا ۰"></div>
      <div class="bit-scale"><span>bit 31 · MSB</span><span>bit 0 · LSB</span></div>
      <div class="lab-kv">
        <div><small>signed int32 (two's complement)</small><b class="pk" data-role="signed"></b></div>
        <div><small>unsigned uint32</small><b class="acc" data-role="unsigned"></b></div>
        <div><small>hex</small><b class="cy" data-role="hexout"></b></div>
        <div><small>بایت‌های عدد (big-endian / network order)</small><b data-role="be"></b></div>
        <div><small>چیدمان در حافظهٔ x86 (little-endian)</small><b data-role="le"></b></div>
        <div><small>تفسیر signed 8-bit از کم‌ارزش‌ترین بایت</small><b class="pk" data-role="i8"></b></div>
      </div>
      <div class="lab-status" data-role="note"></div>
      <p class="lab-hint">روی هر بیت کلیک کن تا خاموش/روشن شود؛ یا یک مقدار هگز ۱ تا ۸ رقمی بنویس. بیت ۳۱ (قرمز) بیت علامت است.</p>
    `,
    init(root) {
      let value = 0x41424344;
      const hexInput = root.querySelector('[data-role="hex"]');
      const bitsEl = root.querySelector('[data-role="bits"]');
      const out = {
        signed: root.querySelector('[data-role="signed"]'),
        unsigned: root.querySelector('[data-role="unsigned"]'),
        hexout: root.querySelector('[data-role="hexout"]'),
        be: root.querySelector('[data-role="be"]'),
        le: root.querySelector('[data-role="le"]'),
        i8: root.querySelector('[data-role="i8"]'),
        note: root.querySelector('[data-role="note"]')
      };
      const note = out.note;

      function renderBits() {
        let html = "";
        for (let i = 31; i >= 0; i--) {
          const on = ((value >>> i) & 1) === 1;
          html += `<button type="button" class="bit-btn${on ? " on" : ""}${i === 31 ? " msb" : ""}" data-bit="${i}" aria-label="bit ${i}" aria-pressed="${on}">${on ? "1" : "0"}</button>`;
        }
        bitsEl.innerHTML = html;
      }
      function refresh(fromInput) {
        const h = hex(value, 8);
        if (!fromInput) hexInput.value = h;
        const bytes = h.match(/../g);
        renderBits();
        out.signed.textContent = String(value | 0);
        out.unsigned.textContent = String(value >>> 0);
        out.hexout.textContent = "0x" + h;
        out.be.textContent = bytes.join(" ");
        out.le.textContent = bytes.slice().reverse().join(" ");
        const low = value & 0xff;
        out.i8.textContent = String(low > 127 ? low - 256 : low) + "  (0x" + hex(low, 2) + ")";
        if (value & 0x80000000) {
          note.className = "lab-status warn";
          note.textContent = "بیت علامت ۱ است: همین بیت‌ها در signed int32 منفی و در uint32 یک عدد بزرگ مثبت تفسیر می‌شوند. یکسان بودن بایت‌ها، یکسان بودن معنا را تضمین نمی‌کند.";
        } else {
          note.className = "lab-status good";
          note.textContent = "بیت علامت ۰ است. حالا 0xffffffff یا 0x80000000 را امتحان کن و ببین مرز signed/unsigned کجا عوض می‌شود.";
        }
      }

      hexInput.addEventListener("input", () => {
        let raw = hexInput.value.replace(/^0x/i, "").replace(/[^0-9a-fA-F]/g, "").slice(0, 8);
        if (raw !== hexInput.value.replace(/^0x/i, "")) hexInput.value = raw;
        if (!raw.length) { value = 0; refresh(true); return; }
        value = (parseInt(raw, 16) >>> 0);
        refresh(true);
      });
      hexInput.addEventListener("blur", () => {
        value = (parseInt(hexInput.value.replace(/^0x/i, "") || "0", 16) >>> 0);
        refresh(false);
      });
      bitsEl.addEventListener("click", (e) => {
        const btn = e.target.closest(".bit-btn");
        if (!btn) return;
        const bit = parseInt(btn.dataset.bit, 10);
        value = (value ^ (1 << bit)) >>> 0;
        refresh(false);
      });
      root.querySelectorAll("[data-preset]").forEach(b => b.addEventListener("click", () => {
        value = (parseInt(b.dataset.preset, 16) >>> 0);
        refresh(false);
      }));
      refresh(false);
    }
  });
