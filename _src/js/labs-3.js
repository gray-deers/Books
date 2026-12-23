
  /* ======================================================================
     LAB 0x600 — Defense matrix / attacker cost estimator
     ====================================================================== */
  register("matrix", {
    html: `
      <div class="defense-grid" data-role="defenses"></div>
      <div class="lab-grid-2">
        <div>
          <div class="gauge-block">
            <div class="gauge-label"><span>هزینهٔ تخمینی حمله (۰ = آسان، ۱۰۰ = دشوار)</span><b data-role="costVal">0</b></div>
            <div class="gauge"><i data-role="costBar"></i></div>
          </div>
          <div class="gauge-block">
            <div class="gauge-label"><span>سیگنال تشخیص برای تیم آبی</span><b data-role="detectVal">0</b></div>
            <div class="gauge"><i data-role="detectBar"></i></div>
          </div>
          <div class="lab-status" data-role="verdict"></div>
        </div>
        <div class="scope-card" data-role="missing"></div>
      </div>
      <p class="lab-note"><b>این یک مدل آموزشی است، نه فرمول دقیق:</b> هدف این است که ببینی دفاع‌ها چگونه «هزینهٔ مهاجم» و «احتمال دیده‌شدن» را هم‌زمان جابه‌جا می‌کنند. هیچ لایه‌ای به‌تنهایی کافی نیست.</p>
    `,
    init(root) {
      const DEFENSES = [
        { id: "canary", name: "Stack Canary", desc: "تشخیص بازنویسی آدرس بازگشت", cost: 10, detect: 10, on: false },
        { id: "nx", name: "NX / DEP", desc: "غیرقابل‌اجرا کردن حافظهٔ داده", cost: 14, detect: 4, on: true },
        { id: "aslr", name: "ASLR", desc: "تصادفی‌سازی آدرس‌ها در هر اجرا", cost: 13, detect: 4, on: true },
        { id: "relro", name: "PIE + Full RELRO", desc: "سخت‌تر کردن GOT و آدرس‌های کد", cost: 9, detect: 2, on: false },
        { id: "edr", name: "EDR + Logging", desc: "پایش رفتار و تولید سیگنال", cost: 10, detect: 26, on: false },
        { id: "patch", name: "Patch Management", desc: "بستن آسیب‌پذیری‌های شناخته‌شده", cost: 15, detect: 8, on: true },
        { id: "mfa", name: "MFA", desc: "بی‌اثر کردن گذرواژهٔ لو رفته", cost: 13, detect: 10, on: false },
        { id: "seg", name: "Segmentation + Egress", desc: "محدودکردن حرکت جانبی و خروج داده", cost: 10, detect: 12, on: false }
      ];
      const grid = root.querySelector('[data-role="defenses"]');
      const costVal = root.querySelector('[data-role="costVal"]');
      const detectVal = root.querySelector('[data-role="detectVal"]');
      const costBar = root.querySelector('[data-role="costBar"]');
      const detectBar = root.querySelector('[data-role="detectBar"]');
      const verdict = root.querySelector('[data-role="verdict"]');
      const missing = root.querySelector('[data-role="missing"]');

      grid.innerHTML = DEFENSES.map(d => `
        <label class="defense-item">
          <input type="checkbox" data-def="${d.id}"${d.on ? " checked" : ""}>
          <span><b>${esc(d.name)}</b><small>${esc(d.desc)}</small></span>
        </label>`).join("");

      function update() {
        let saved = 0, detect = 6, onCount = 0;
        const off = [], onNames = [];
        DEFENSES.forEach(d => {
          const box = grid.querySelector('[data-def="' + d.id + '"]');
          if (box.checked) { saved += d.cost; detect += d.detect; onCount++; onNames.push(d.name); }
          else off.push(d.name);
        });
        const cost = clamp(100 - saved, 6, 100);
        detect = clamp(detect, 0, 100);
        costVal.textContent = String(cost);
        detectVal.textContent = String(detect);
        costBar.style.width = cost + "%";
        detectBar.style.width = detect + "%";

        if (cost >= 70) {
          verdict.className = "lab-status bad";
          verdict.textContent = "هدف نرم به نظر می‌رسد: مهاجم می‌تواند با یک آسیب‌پذیری شناخته‌شده یا گذرواژهٔ ضعیف به‌سرعت جلو برود. حداقل دو لایهٔ مستقل را روشن کن.";
        } else if (cost >= 38) {
          verdict.className = "lab-status warn";
          verdict.textContent = "مقاومت متوسط: مهاجم باید یک یا دو لایه را دور بزند یا برای شکار سیگنال هزینه کند. ترکیب «حافظهٔ امن + احراز هویت قوی + پایش» هزینه را جهش می‌دهد.";
        } else {
          verdict.className = "lab-status good";
          verdict.textContent = "هدف سخت: چند لایهٔ مستقل هزینهٔ حمله را بالا و احتمال شناسایی را زیاد می‌کنند. بااین‌حال فرض کن یکی از لایه‌ها روزی خراب می‌شود؛ لایه‌های بعدی باید جلودار باشند.";
        }

        missing.innerHTML = `
          <h4>لایه‌های روشن: ${onCount} از ${DEFENSES.length}</h4>
          <div style="font-size:.78rem;color:#8fa3b8;line-height:1.9">${onNames.length ? esc(onNames.join(" · ")) : "هیچ لایه‌ای فعال نیست."}</div>
          <h4 style="margin-top:14px">لایه‌های خاموش</h4>
          <ul class="scope-list">${off.length ? off.map(n => `<li style="color:#ffcf9a">${esc(n)}</li>`).join("") : "<li>همهٔ لایه‌ها فعال‌اند؛ حالا به کیفیت پیکربندی و به‌روزرسانی آن‌ها فکر کن.</li>"}</ul>
        `;
      }
      grid.addEventListener("change", update);
      update();
    }
  });

  /* ======================================================================
     LAB 0x700 — WEP-style keystream reuse toy
     ====================================================================== */
  register("wep", {
    html: `
      <div class="lab-grid-2">
        <div class="lab-field">
          <label for="wepP1">پیام اول (P1) — حداکثر ۱۲ بایت</label>
          <input class="lab-input ltr" id="wepP1" data-role="p1" value="HELLO-LAB!!!" maxlength="12" spellcheck="false" autocomplete="off">
        </div>
        <div class="lab-field">
          <label for="wepP2">پیام دوم (P2) — حداکثر ۱۲ بایت</label>
          <input class="lab-input ltr" id="wepP2" data-role="p2" value="ATTACK-AT-9!" maxlength="12" spellcheck="false" autocomplete="off">
        </div>
      </div>
      <div class="xor-grid">
        <div class="xor-box"><small>C1 = P1 ⊕ KS &nbsp;(IV = 0x1A2B3C)</small><code data-role="c1"></code></div>
        <div class="xor-box"><small>C2 = P2 ⊕ KS &nbsp;(IV = 0x1A2B3C)</small><code data-role="c2"></code></div>
      </div>
      <div class="lab-btn-row" style="margin-top:14px">
        <button class="lab-btn primary" type="button" data-role="run">اجرای حمله با IV تکراری</button>
        <button class="lab-btn" type="button" data-role="reset">بازنشانی</button>
      </div>
      <div class="xor-grid" data-role="attack" hidden>
        <div class="xor-box"><small>گام ۱: C1 ⊕ C2 = P1 ⊕ P2</small><code data-role="x12"></code></div>
        <div class="xor-box recovered"><small>گام ۲: P2 = (C1 ⊕ C2) ⊕ P1</small><code data-role="p2rec"></code></div>
      </div>
      <ol class="xor-steps" data-role="steps" hidden>
        <li><b>1</b><span>هر دو بسته با IV یکسان و در نتیجه یک <em>keystream</em> یکسان رمز شده‌اند.</span></li>
        <li><b>2</b><span>XOR دو ciphertext، keystream را حذف می‌کند: <code>C1 ⊕ C2 = P1 ⊕ P2</code>.</span></li>
        <li><b>3</b><span>مهاجم P1 را حدس می‌زند یا می‌داند (مثلاً یک هدر شناخته‌شده) و P2 را بازیابی می‌کند: <code>P2 = (C1 ⊕ C2) ⊕ P1</code>.</span></li>
      </ol>
      <div class="lab-status" data-role="status"></div>
      <p class="lab-note"><b>مدل ساده‌شده:</b> در WEP واقعی، IV کوچک ۲۴ بیتی با RC4 ترکیب می‌شود و تکرار IV باعث استفادهٔ دوبارهٔ keystream می‌شود. اینجا فقط یک بستهٔ ۱۲ بایتی با keystream ثابت مدل شده تا خودِ ایدهٔ «بازاستفاده» را ببینی؛ هیچ رمزنگاری واقعی یا ابزار شکستن کلید در کار نیست.</p>
    `,
    init(root) {
      const p1Input = root.querySelector('[data-role="p1"]');
      const p2Input = root.querySelector('[data-role="p2"]');
      const c1El = root.querySelector('[data-role="c1"]');
      const c2El = root.querySelector('[data-role="c2"]');
      const runBtn = root.querySelector('[data-role="run"]');
      const resetBtn = root.querySelector('[data-role="reset"]');
      const attackEl = root.querySelector('[data-role="attack"]');
      const stepsEl = root.querySelector('[data-role="steps"]');
      const x12El = root.querySelector('[data-role="x12"]');
      const recEl = root.querySelector('[data-role="p2rec"]');
      const status = root.querySelector('[data-role="status"]');
      const KS = [0x5a, 0x13, 0xc7, 0x44, 0x9e, 0x2b, 0xf1, 0x08, 0x6d, 0xa2, 0x37, 0xdc];
      const D1 = "HELLO-LAB!!!", D2 = "ATTACK-AT-9!";

      function compute() {
        const p1 = asciiBytes(p1Input.value, 12, 0x2e);
        const p2 = asciiBytes(p2Input.value, 12, 0x2e);
        const c1 = p1.map((b, i) => b ^ KS[i]);
        const c2 = p2.map((b, i) => b ^ KS[i]);
        const x12 = c1.map((b, i) => b ^ c2[i]);
        const rec = x12.map((b, i) => b ^ p1[i]);
        return { p1, p2, c1, c2, x12, rec };
      }
      function before() {
        const d = compute();
        c1El.textContent = hexBytes(d.c1);
        c2El.textContent = hexBytes(d.c2);
        attackEl.hidden = true;
        stepsEl.hidden = true;
        status.className = "lab-status";
        status.textContent = "دو پیام با IV یکسان و keystream یکسان رمز شده‌اند. C1 و C2 را ببین؛ حالا «اجرای حمله با IV تکراری» را بزن.";
      }
      runBtn.addEventListener("click", () => {
        const d = compute();
        c1El.textContent = hexBytes(d.c1);
        c2El.textContent = hexBytes(d.c2);
        attackEl.hidden = false;
        stepsEl.hidden = false;
        x12El.textContent = hexBytes(d.x12) + "\n= " + bytesToText(d.x12);
        recEl.textContent = hexBytes(d.rec) + "\n= " + bytesToText(d.rec);
        status.className = "lab-status bad";
        status.textContent = "حمله در شبیه‌ساز موفق بود: P2 بدون دانستن کلید اصلی بازسازی شد. این ضعف «بازاستفادهٔ keystream» است، نه شکستن RC4؛ در WEP واقعی همین ایده با تحلیل IVها و FMS مقیاس می‌گیرد. راه‌حل: WPA2/WPA3 و هرگز استفادهٔ دوباره از nonce/IV.";
      });
      function reset() {
        p1Input.value = D1;
        p2Input.value = D2;
        before();
      }
      resetBtn.addEventListener("click", reset);
      [p1Input, p2Input].forEach(el => el.addEventListener("input", before));
      before();
    }
  });

  /* ======================================================================
     LAB 0x800 — Capstone: safe attack-chain decisions
     ====================================================================== */
  register("chain", {
    html: `
      <div class="chain-progress" data-role="progress" aria-hidden="true"></div>
      <div data-role="stage"></div>
    `,
    init(root) {
      const STAGES = [
        {
          kicker: "STAGE 01 / RECON",
          question: "اولین قدم در قبال دامنهٔ «lab.arcad.local» چیست؟",
          choices: [
            { ok: true, text: "جمع‌آوری اطلاعات عمومی و نقشه‌برداری سرویس‌ها فقط در محدودهٔ مجوز، همراه با ثبت زمان و منبع.", fb: "شناسایی خوب، تصمیم را کم‌هزینه می‌کند؛ محدوده هم از ابتدا مشخص است." },
            { ok: false, text: "اسکن کل فضای آدرس اینترنتی برای پیدا کردن هدف‌های احتمالی.", fb: "خارج از محدوده و پرصدا؛ بدون مجوز، حتی «فقط اسکن» هم می‌تواند غیرقانونی باشد." },
            { ok: false, text: "شروع حدس گذرواژه روی سرویس ایمیل شرکت.", fb: "بدون شناسایی و خارج از دامنه؛ ریسک حقوقی و عملیاتی بالا." }
          ]
        },
        {
          kicker: "STAGE 02 / INITIAL ACCESS",
          question: "در نقشهٔ سرویس‌ها، یک نسخهٔ قدیمی و آسیب‌پذیر در محدوده دیده می‌شود. چه می‌کنی؟",
          choices: [
            { ok: true, text: "آزمون کنترل‌شدهٔ آسیب‌پذیری را در محیط ایزوله تکرار می‌کنم و شواهد را ثبت می‌کنم.", fb: "دسترسی اولیه باید قابل بازتولید و مستند باشد؛ نه یک اتفاق یک‌باره روی تولید." },
            { ok: false, text: "همان آسیب‌پذیری را روی سرور تولید و بدون هماهنگی اجرا می‌کنم.", fb: "تولید جای کشف نیست؛ اگر سرویس از دست برود، عملیات واقعی آسیب می‌بیند." },
            { ok: false, text: "به‌جای بررسی فنی، برای کارمند ایمیل فیشینگ می‌فرستم.", fb: "فیشینگ خارج از توافق و بدون مجوز، هم غیرحرفه‌ای است و هم ممکن است جرم باشد." }
          ]
        },
        {
          kicker: "STAGE 03 / EXECUTION",
          question: "هدف اثبات اجرای کد است. کدام مسیر حرفه‌ای‌تر است؟",
          choices: [
            { ok: true, text: "یک محمولهٔ آزمایشی و بی‌خطر اجرا می‌کنم که فقط یک نشانگر در محیط ایزوله می‌نویسد.", fb: "اثبات اجرا با کمترین اثر جانبی؛ دقیقاً همان چیزی که گزارش و تیم دفاع لازم دارند." },
            { ok: false, text: "یک backdoor ماندگار روی سیستم نصب می‌کنم تا بعداً راحت‌تر برگردم.", fb: "ماندگاری بدون هماهنگی، ریسک را بالا می‌برد و می‌تواند به یک رخداد واقعی تبدیل شود." },
            { ok: false, text: "رمزنگاری دیسک را فعال می‌کنم تا تیم فناوری اطلاعات باج بدهد.", fb: "این دیگر ارزیابی امنیتی نیست؛ خرابکاری و اخاذی است." }
          ]
        },
        {
          kicker: "STAGE 04 / PERSISTENCE",
          question: "تیم آبی می‌خواهد بداند آیا می‌تواند ماندگاری را تشخیص دهد. چه می‌کنی؟",
          choices: [
            { ok: true, text: "با هماهنگی، یک artifact خوش‌خیم برای تست پایش ایجاد می‌کنم و زمان و روش آن را مستند می‌کنم.", fb: "تست تشخیص باید کنترل‌شده باشد؛ artifact باید قابل حذف و قابل توضیح باشد." },
            { ok: false, text: "چند حساب مخفی می‌سازم و نامشان را شبیه حساب‌های سرویس می‌گذارم.", fb: "بدون هماهنگی، این می‌شود یک درِ پشتی پنهان؛ نه یک تست قابل دفاع." },
            { ok: false, text: "زمان فایل‌ها را دستکاری می‌کنم تا بررسی‌ها گمراه شوند.", fb: "دستکاری شواهد، اعتماد گزارش را نابود می‌کند و می‌تواند پاک‌کردن ادله محسوب شود." }
          ]
        },
        {
          kicker: "STAGE 05 / EVASION",
          question: "در مرحلهٔ تست دور زدن دفاع، کدام اقدام مناسب است؟",
          choices: [
            { ok: true, text: "بررسی می‌کنم کدام سیگنال‌ها در EDR/لاگ ثبت می‌شوند و یافته را به تیم دفاع گزارش می‌دهم.", fb: "هدف red team این است که دیده شود و شکاف‌های پایش را نشان دهد؛ نه اینکه نامرئی بماند." },
            { ok: false, text: "همهٔ لاگ‌های میزبان را پاک می‌کنم تا ردی نماند.", fb: "پاک‌کردن لاگ، توان تشخیص تیم آبی را از بین می‌برد و معمولاً خودش یک نشانهٔ هشدار است." },
            { ok: false, text: "ترافیک را روی یک کانال مخفی به بیرون می‌فرستم و کسی را مطلع نمی‌کنم.", fb: "خروج دادهٔ واقعی بدون توافق، نقض دامنه و حریم خصوصی است." }
          ]
        },
        {
          kicker: "STAGE 06 / REPORT",
          question: "آخرین قدم یک عملیات تهاجمی مسئولانه چیست؟",
          choices: [
            { ok: true, text: "گزارش با زنجیرهٔ شواهد، اثر واقعی، بازتولید و اولویت‌بندی رفع.", fb: "ارزش کار تهاجمی در گزارشی است که تیم دفاع بتواند فردا صبح از آن استفاده کند." },
            { ok: false, text: "انتشار عمومی یافته‌ها پیش از اطلاع تیم و بدون فرصت رفع.", fb: "افشای بدون هماهنگی، کاربران را در معرض خطر قرار می‌دهد و اعتماد را از بین می‌برد." },
            { ok: false, text: "فروش دسترسی‌های به‌دست‌آمده به بالاترین پیشنهاد.", fb: "این باج‌گیری سایبری است، نه امنیت تهاجمی." }
          ]
        }
      ];
      const progress = root.querySelector('[data-role="progress"]');
      const stageEl = root.querySelector('[data-role="stage"]');
      let current = 0, score = 0, answered = false;

      function renderProgress() {
        progress.innerHTML = STAGES.map((s, i) => {
          let cls = "";
          if (current >= STAGES.length || i < current) cls = "done";
          else if (i === current) cls = "now";
          return `<i class="${cls}"></i>`;
        }).join("");
      }
      function renderStage() {
        answered = false;
        renderProgress();
        const st = STAGES[current];
        stageEl.innerHTML = `
          <div class="chain-kicker">${esc(st.kicker)}</div>
          <p class="chain-question">${esc(st.question)}</p>
          <div class="chain-choices">
            ${st.choices.map((c, i) => `<button type="button" class="choice-btn" data-choice="${i}"><span class="choice-key">${String.fromCharCode(65 + i)}</span><span>${esc(c.text)}</span></button>`).join("")}
          </div>
          <div data-role="fb"></div>
        `;
        stageEl.querySelectorAll("[data-choice]").forEach(btn => btn.addEventListener("click", () => choose(parseInt(btn.dataset.choice, 10))));
      }
      function choose(idx) {
        if (answered) return;
        answered = true;
        const st = STAGES[current];
        const choice = st.choices[idx];
        if (choice.ok) score++;
        stageEl.querySelectorAll("[data-choice]").forEach((btn, i) => {
          btn.disabled = true;
          if (i === idx) btn.classList.add(st.choices[i].ok ? "correct" : "wrong");
          else if (st.choices[i].ok) btn.classList.add("correct");
        });
        const fb = stageEl.querySelector('[data-role="fb"]');
        const isLast = current === STAGES.length - 1;
        fb.className = "chain-feedback " + (choice.ok ? "good" : "bad");
        fb.innerHTML = `<div><b>${choice.ok ? "✓ انتخاب درست." : "✗ انتخاب پرمخاطره."}</b> ${esc(choice.fb)}</div>
          <div style="margin-top:10px"><button type="button" class="lab-btn primary" data-role="next">${isLast ? "دیدن نتیجه" : "مرحلهٔ بعد"}</button></div>`;
        fb.querySelector('[data-role="next"]').addEventListener("click", () => {
          current++;
          if (current >= STAGES.length) showResult();
          else renderStage();
        });
      }
      function showResult() {
        renderProgress();
        let title, text;
        if (score === STAGES.length) {
          title = "ذهن مهاجم منظم";
          text = "همهٔ تصمیم‌ها درست بودند: محدوده، کمترین اثر جانبی، هماهنگی با تیم آبی و گزارش قابل اقدام. این همان تفاوت میان «هکر» و «مجرای حرفه‌ای» است.";
        } else if (score >= 4) {
          title = "مسیر حرفه‌ای، با یک بازبینی";
          text = "پایهٔ تصمیم‌هایت درست است؛ فقط چند نقطه را دوباره ببین: ماندگاری و پنهان‌کاری باید همیشه با هماهنگی و هدف تشخیص انجام شوند، نه برای مخفی‌ماندن.";
        } else {
          title = "برنامه را دوباره مرور کن";
          text = "چند انتخاب، مرز میان «تست» و «رخداد واقعی» را رد کرده‌اند. نکتهٔ مشترک انتخاب‌های درست: محدودهٔ روشن، کمترین اثر، هماهنگی و گزارش‌پذیری.";
        }
        stageEl.innerHTML = `
          <div class="chain-result">
            <div class="score">${score}/${STAGES.length}</div>
            <h4>${title}</h4>
            <p>${text}</p>
            <button type="button" class="lab-btn primary" data-role="restart">اجرای دوباره</button>
          </div>`;
        stageEl.querySelector('[data-role="restart"]').addEventListener("click", () => {
          current = 0; score = 0; renderStage();
        });
      }
      renderStage();
    }
  });

  /* ======================================================================
     Mounting + lab page tab logic
     ====================================================================== */
  function mount(el) {
    if (!el || el.dataset.mounted === "1") return;
    const def = REG[el.dataset.lab];
    if (!def) return;
    el.innerHTML = `<div class="lab-card">${def.html}</div>`;
    el.dataset.mounted = "1";
    try {
      def.init(el);
    } catch (err) {
      if (window.console && console.error) console.error("Lab init failed:", el.dataset.lab, err);
      el.insertAdjacentHTML("beforeend", '<div class="lab-status bad">این آزمایشگاه در مرورگر شما بارگذاری نشد.</div>');
    }
  }

  function initLabPage() {
    const tabs = Array.from(document.querySelectorAll("[data-lab-tab]"));
    if (!tabs.length) return;
    const panes = Array.from(document.querySelectorAll("[data-lab-pane]"));

    function activate(id, updateHash) {
      let tab = tabs.find(t => t.dataset.labTab === id);
      if (!tab) { tab = tabs[0]; id = tab.dataset.labTab; }
      tabs.forEach(t => {
        const on = t === tab;
        t.classList.toggle("active", on);
        t.setAttribute("aria-selected", on ? "true" : "false");
        t.tabIndex = on ? 0 : -1;
      });
      panes.forEach(p => {
        const on = p.dataset.labPane === id;
        p.classList.toggle("active", on);
        p.hidden = !on;
        if (on) {
          const m = p.querySelector(".lab-mount[data-lab]");
          if (m) mount(m);
        }
      });
      if (updateHash && window.history && history.replaceState) {
        history.replaceState(null, "", "#" + id);
      }
    }

    tabs.forEach(t => t.addEventListener("click", () => activate(t.dataset.labTab, true)));
    tabs.forEach((t, i) => t.addEventListener("keydown", (e) => {
      if (e.key !== "ArrowDown" && e.key !== "ArrowUp" && e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
      e.preventDefault();
      const dir = (e.key === "ArrowDown" || e.key === "ArrowLeft") ? 1 : -1;
      const next = tabs[(i + dir + tabs.length) % tabs.length];
      next.focus();
      activate(next.dataset.labTab, true);
    }));
    window.addEventListener("hashchange", () => {
      const id = (location.hash || "").replace(/^#/, "");
      if (tabs.some(t => t.dataset.labTab === id)) activate(id, false);
    });
    const initial = (location.hash || "").replace(/^#/, "");
    activate(initial, false);
  }

  function init() {
    document.querySelectorAll(".lab-mount[data-lab]").forEach(el => {
      const pane = el.closest(".lab-pane");
      if (pane && !pane.classList.contains("active")) return;
      mount(el);
    });
    initLabPage();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
