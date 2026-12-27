/* The Art of Exploit Development — Persian study companion (offline, no dependencies) */
(function () {
  "use strict";

  var FA_DIGITS = "۰۱۲۳۴۵۶۷۸۹";
  function fa(n) { return String(n).replace(/\d/g, function (d) { return FA_DIGITS[+d]; }); }
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function $(sel, root) { return (root || document).querySelector(sel); }
  function $all(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  var reduceMotion = !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);

  /* ------------------------------------------------------------------ state */
  var STORE_KEY = "dev-progress-v1";
  var progress = { chapters: {}, quizzes: {}, labs: {} };
  try {
    var raw = localStorage.getItem(STORE_KEY);
    if (raw) {
      var parsed = JSON.parse(raw);
      if (parsed && typeof parsed === "object") {
        progress.chapters = parsed.chapters || {};
        progress.quizzes = parsed.quizzes || {};
        progress.labs = parsed.labs || {};
      }
    }
  } catch (err) { /* storage may be unavailable */ }
  function saveProgress() {
    try { localStorage.setItem(STORE_KEY, JSON.stringify(progress)); } catch (err) { /* ignore */ }
  }

  /* ------------------------------------------------------------------ theme */
  var themeBtn = $("#themeToggle");
  function applyThemeLabel() {
    if (!themeBtn) return;
    var dark = document.documentElement.dataset.theme === "dark";
    var label = dark ? "تغییر به تم روشن" : "تغییر به تم تیره";
    themeBtn.setAttribute("aria-label", label);
    themeBtn.title = label;
  }
  if (themeBtn) {
    applyThemeLabel();
    themeBtn.addEventListener("click", function () {
      var next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
      document.documentElement.dataset.theme = next;
      try { localStorage.setItem("dev-theme", next); } catch (err) { /* ignore */ }
      applyThemeLabel();
    });
  }

  /* -------------------------------------------------------- header + scroll */
  var header = $("#siteHead");
  var nav = $("#siteNav");
  var navToggle = $("#navToggle");
  if (nav && navToggle) {
    navToggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      navToggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
    document.addEventListener("click", function (ev) {
      if (!nav.classList.contains("open")) return;
      if (nav.contains(ev.target) || navToggle.contains(ev.target)) return;
      nav.classList.remove("open");
      navToggle.setAttribute("aria-expanded", "false");
    });
    nav.addEventListener("click", function (ev) {
      if (ev.target.closest("a")) {
        nav.classList.remove("open");
        navToggle.setAttribute("aria-expanded", "false");
      }
    });
  }

  var article = $("article.chapter");
  var readBar = $("#readBar");
  var ticking = false;
  function onScroll() {
    if (ticking) return;
    ticking = true;
    window.requestAnimationFrame(function () {
      ticking = false;
      if (header) header.classList.toggle("scrolled", window.scrollY > 8);
      if (article && readBar) {
        var top = article.getBoundingClientRect().top + window.scrollY;
        var total = article.offsetHeight - window.innerHeight * 0.55;
        var pct = clamp(((window.scrollY - top + window.innerHeight * 0.35) / Math.max(total, 1)) * 100, 0, 100);
        readBar.style.width = pct.toFixed(1) + "%";
      } else if (readBar) {
        var doc = document.documentElement;
        var max = doc.scrollHeight - window.innerHeight;
        readBar.style.width = (max > 0 ? clamp((window.scrollY / max) * 100, 0, 100) : 0).toFixed(1) + "%";
      }
    });
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onScroll, { passive: true });
  onScroll();

  /* ----------------------------------------------------------------- reveal */
  var revealEls = $all(".reveal");
  if ("IntersectionObserver" in window && !reduceMotion) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); }
      });
    }, { threshold: 0.06, rootMargin: "0px 0px -24px 0px" });
    revealEls.forEach(function (el) { io.observe(el); });
    // fail-safe: show everything that is already in the viewport soon after load
    window.setTimeout(function () {
      revealEls.forEach(function (el) {
        var r = el.getBoundingClientRect();
        if (r.top < window.innerHeight && r.bottom > 0) el.classList.add("in");
      });
    }, 450);
  } else {
    revealEls.forEach(function (el) { el.classList.add("in"); });
  }

  /* ------------------------------------------------------------------- tilt */
  if (!reduceMotion && window.matchMedia && window.matchMedia("(hover: hover) and (pointer: fine)").matches) {
    $all("[data-tilt]").forEach(function (el) {
      el.addEventListener("pointermove", function (ev) {
        var r = el.getBoundingClientRect();
        var px = (ev.clientX - r.left) / r.width - 0.5;
        var py = (ev.clientY - r.top) / r.height - 0.5;
        el.style.setProperty("--ry", (px * 16).toFixed(2) + "deg");
        el.style.setProperty("--rx", (-py * 10).toFixed(2) + "deg");
      });
      el.addEventListener("pointerleave", function () {
        el.style.removeProperty("--ry");
        el.style.removeProperty("--rx");
      });
    });
  }

  /* -------------------------------------------------------------- completion */
  function syncCompletion() {
    $all("[data-complete]").forEach(function (btn) {
      var n = btn.getAttribute("data-complete");
      var done = !!progress.chapters[n];
      btn.classList.toggle("is-done", done);
      btn.setAttribute("aria-pressed", done ? "true" : "false");
      btn.textContent = done ? "✓ خوانده‌شده — برای لغو کلیک کن" : "علامت‌گذاری به‌عنوان خوانده‌شده";
    });
    $all(".js-lab-done").forEach(function (btn) {
      var id = btn.getAttribute("data-lab-done");
      var done = !!progress.labs[id];
      btn.classList.toggle("is-done", done);
      btn.setAttribute("aria-pressed", done ? "true" : "false");
      btn.textContent = done ? "✓ انجام شد — برای لغو کلیک کن" : "این آزمایشگاه را انجام دادم";
    });
    $all(".ch-card[data-chapter]").forEach(function (card) {
      card.classList.toggle("is-read", !!progress.chapters[card.getAttribute("data-chapter")]);
    });
    // home progress card + continue button
    var total = 34;
    var readN = 0, nextN = null;
    for (var i = 1; i <= total; i++) {
      if (progress.chapters[String(i)]) readN++;
      else if (nextN === null) nextN = i;
    }
    var countEl = $("[data-progress-count]");
    if (countEl) countEl.textContent = fa(readN);
    var bar = $("[data-progress-bar]");
    if (bar) bar.style.width = ((readN / total) * 100).toFixed(1) + "%";
    var track = $("[data-progress-track]");
    if (track) track.setAttribute("aria-valuenow", String(readN));
    var hint = $("[data-progress-hint]");
    if (hint) {
      if (readN === 0) hint.textContent = "هنوز فصلی را علامت نزده‌ای؛ از فصل ۰۱ شروع کن و هر فصل را که تمام کردی علامت بزن.";
      else if (readN >= total) hint.textContent = "همهٔ ۳۴ فصل را خوانده‌ای! حالا ضمائم و آزمایشگاه‌ها را مرور کن.";
      else hint.textContent = fa(readN) + " فصل خوانده شده؛ ادامهٔ مسیر از فصل " + (nextN < 10 ? "۰" : "") + fa(nextN) + " است.";
    }
    var translated = [];
    var transEl = document.getElementById("translatedUnits");
    if (transEl) {
      try { translated = JSON.parse(transEl.textContent || "[]") || []; } catch (err) { translated = []; }
    }
    $all(".js-continue").forEach(function (a) {
      if (nextN === null) {
        a.hidden = false;
        a.setAttribute("href", "translation/index.html");
        a.textContent = "مرور ترجمهٔ کامل و ضمائم";
      } else if (readN === 0) {
        // The primary hero button already says "شروع از فصل ۰۱"; avoid a duplicate CTA.
        a.hidden = true;
        a.setAttribute("href", "translation/01.html");
        a.textContent = "ادامهٔ مطالعه";
      } else {
        var unit = (nextN < 10 ? "0" : "") + nextN;
        var hasTrans = translated.indexOf(unit) !== -1;
        a.hidden = false;
        a.setAttribute("href", (hasTrans ? "translation/" : "chapters/") + unit + ".html");
        a.textContent = "ادامه از فصل " + (nextN < 10 ? "۰" : "") + fa(nextN) + (hasTrans ? "" : " (راهنما)");
      }
    });
  }
  $all("[data-complete]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var n = btn.getAttribute("data-complete");
      if (progress.chapters[n]) delete progress.chapters[n]; else progress.chapters[n] = true;
      saveProgress();
      syncCompletion();
    });
  });
  $all(".js-lab-done").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var id = btn.getAttribute("data-lab-done");
      if (progress.labs[id]) delete progress.labs[id]; else progress.labs[id] = true;
      saveProgress();
      syncCompletion();
    });
  });
  syncCompletion();

  /* ------------------------------------------------------------ home filters */
  var cards = $all(".ch-card[data-chapter]");
  if (cards.length) {
    var searchInput = $("#chapterSearch");
    var filterChips = $all(".filter-chip");
    var countOut = $("[data-search-count]");
    var emptyOut = $("[data-empty-search]");
    var partBlocks = $all(".part-block");
    var state = { q: "", filter: "all" };

    var applyFilters = function () {
      var visible = 0;
      cards.forEach(function (card) {
        var hay = (card.getAttribute("data-search") || "").toLowerCase();
        var hasLab = card.getAttribute("data-has-lab") === "1";
        var isRead = !!progress.chapters[card.getAttribute("data-chapter")];
        var okQ = !state.q || hay.indexOf(state.q) !== -1;
        var okF = state.filter === "all" || (state.filter === "lab" && hasLab) || (state.filter === "read" && isRead) || (state.filter === "unread" && !isRead);
        var show = okQ && okF;
        card.classList.toggle("is-hidden", !show);
        if (show) { visible++; card.classList.add("in"); }
      });
      partBlocks.forEach(function (block) {
        var any = $all(".ch-card:not(.is-hidden)", block).length > 0;
        block.style.display = any ? "" : "none";
      });
      if (countOut) countOut.textContent = fa(visible) + " فصل";
      if (emptyOut) emptyOut.hidden = visible !== 0;
    };

    if (searchInput) {
      searchInput.addEventListener("input", function () {
        state.q = searchInput.value.trim().toLowerCase();
        applyFilters();
      });
    }
    filterChips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        filterChips.forEach(function (c) { c.classList.remove("active"); c.setAttribute("aria-pressed", "false"); });
        chip.classList.add("active");
        chip.setAttribute("aria-pressed", "true");
        state.filter = chip.getAttribute("data-filter") || "all";
        applyFilters();
      });
    });
    applyFilters();
  }

  /* ------------------------------------------------------------- glossary */
  var gSearch = $("#glossarySearch");
  if (gSearch) {
    var gItems = $all(".gloss-item");
    var gCount = $("[data-glossary-count]");
    var gEmpty = $("[data-glossary-empty]");
    var filterGloss = function () {
      var q = gSearch.value.trim().toLowerCase();
      var visible = 0;
      gItems.forEach(function (item) {
        var ok = !q || (item.getAttribute("data-term") || "").indexOf(q) !== -1;
        item.classList.toggle("is-hidden", !ok);
        if (ok) visible++;
      });
      if (gCount) gCount.textContent = fa(visible) + " اصطلاح";
      if (gEmpty) gEmpty.hidden = visible !== 0;
    };
    gSearch.addEventListener("input", filterGloss);
  }

  /* ---------------------------------------------------------------- quizzes */
  $all(".quiz[data-quiz]").forEach(function (quiz) {
    var key = quiz.getAttribute("data-quiz");
    var opts = $all(".quiz-opt", quiz);
    var status = $("[data-quiz-status]", quiz);
    var explain = $("[data-quiz-explain]", quiz);
    var retry = $("[data-quiz-retry]", quiz);
    function reset() {
      opts.forEach(function (o) { o.disabled = false; o.classList.remove("correct", "wrong"); });
      if (status) { status.textContent = "یک گزینه را انتخاب کن"; status.classList.remove("ok", "bad"); }
      if (explain) explain.hidden = true;
      if (retry) retry.hidden = true;
      quiz.dataset.done = "0";
    }
    opts.forEach(function (opt) {
      opt.addEventListener("click", function () {
        if (quiz.dataset.done === "1") return;
        quiz.dataset.done = "1";
        var correct = opt.getAttribute("data-correct") === "1";
        opts.forEach(function (o) {
          o.disabled = true;
          if (o.getAttribute("data-correct") === "1") o.classList.add("correct");
        });
        if (!correct) opt.classList.add("wrong");
        if (explain) explain.hidden = false;
        if (retry) retry.hidden = false;
        if (status) {
          status.textContent = correct ? "✓ پاسخ درست است" : "✗ پاسخ درست را ببین و دوباره تلاش کن";
          status.classList.toggle("ok", correct);
          status.classList.toggle("bad", !correct);
        }
        if (correct) { progress.quizzes[key] = true; saveProgress(); }
      });
    });
    if (retry) retry.addEventListener("click", reset);
  });

  /* ================================================================== LABS */
  function setOut(el, text, tone) {
    if (!el) return;
    el.textContent = text;
    el.classList.remove("ok", "warn", "bad");
    if (tone) el.classList.add(tone);
  }

  /* -------------------------------------------------------------- 1. chain */
  (function () {
    var root = $('[data-widget="chain"]');
    if (!root) return;
    var STAGES = [
      { t: "ورودی نامنتظر", d: "ورودیای که طراح پیشبینی نکرده بود پردازش را از مسیر مورد انتظار خارج میکند." },
      { t: "حالت تعریفنشده", d: "برنامه به وضعیتی میرسد که در طراحی برای آن قاعدهای تعریف نشده است." },
      { t: "کرش کنترلشده", d: "کرش نشان میدهد ورودی روی دادهٔ حساس اثر گذاشته؛ حالا باید آن را قابلکنترل کنیم." },
      { t: "primitive", d: "قابلیت کوچک و قابلاتکا ساخته میشود: یک بایت نوشتن، یک آدرس خواندن یا تغییر یک مقدار." },
      { t: "کنترل جریان", d: "primitiveها به هم زنجیر میشوند تا هدف نهایی، مثلاً تغییر جریان اجرا، بهدست آید." }
    ];
    // Logical order of a chain (indexes into STAGES). The pickable buttons are
    // shown shuffled so the learner actually has to reason about the order.
    var ORDER = [0, 1, 2, 3, 4];
    var DISPLAY = [2, 4, 0, 3, 1];
    var step = 0;
    var available = $("[data-chain-available]", root);
    var track = $("[data-chain-track]", root);
    var msg = $("[data-chain-msg]", root);
    var resetBtn = $("[data-chain-reset]", root);
    var solveBtn = $("[data-chain-solve]", root);

    function drawAvailable() {
      available.innerHTML = "";
      DISPLAY.forEach(function (idx) {
        var b = document.createElement("button");
        b.type = "button";
        b.className = "chain-pick";
        b.setAttribute("data-stage", String(idx));
        b.textContent = STAGES[idx].t;
        if (ORDER.indexOf(idx) < step) b.classList.add("done");
        b.addEventListener("click", onPick);
        available.appendChild(b);
      });
    }
    function drawTrack() {
      track.innerHTML = "";
      if (step === 0) {
        var empty = document.createElement("span");
        empty.className = "chain-empty";
        empty.textContent = "هنوز مرحله‌ای انتخاب نشده است…";
        track.appendChild(empty);
        return;
      }
      for (var i = 0; i < step; i++) {
        var st = STAGES[ORDER[i]];
        if (i > 0) {
          var arrow = document.createElement("span");
          arrow.className = "chain-arrow";
          arrow.textContent = "←";
          arrow.setAttribute("aria-hidden", "true");
          track.appendChild(arrow);
        }
        var item = document.createElement("span");
        item.className = "chain-item" + (i % 2 ? " alt" : "");
        var num = document.createElement("i");
        num.textContent = fa(i + 1);
        item.appendChild(num);
        item.appendChild(document.createTextNode(st.t));
        track.appendChild(item);
      }
    }
    function onPick(ev) {
      var b = ev.currentTarget;
      var idx = Number(b.getAttribute("data-stage"));
      if (idx === ORDER[step]) {
        step++;
        b.classList.add("done");
        drawTrack();
        var picked = STAGES[ORDER[step - 1]];
        if (step === STAGES.length) {
          setOut(msg, "✓ زنجیره کامل شد: از یک ورودی نامنتظر به primitive و در نهایت کنترل جریان رسیدیم. هر حلقه پیش‌نیاز حلقهٔ بعدی بود.", "ok");
        } else {
          setOut(msg, "مرحلهٔ " + fa(step) + " ثبت شد: «" + picked.t + "» — " + picked.d, "ok");
        }
      } else {
        var want = STAGES[ORDER[step]].t;
        b.classList.remove("shake");
        void b.offsetWidth;
        b.classList.add("shake");
        setOut(msg, "هنوز نوبت این مرحله نیست. قدم بعدی در این زنجیره: «" + want + "».", "warn");
      }
    }
    function reset() {
      step = 0;
      drawAvailable();
      drawTrack();
      setOut(msg, "با کلیک روی «ورودی نامنتظر» شروع کن.");
    }
    if (resetBtn) resetBtn.addEventListener("click", reset);
    if (solveBtn) solveBtn.addEventListener("click", function () {
      step = STAGES.length;
      drawAvailable();
      drawTrack();
      setOut(msg, "✓ ترتیب درست را دیدی. حالا «شروع دوباره» را بزن و خودت زنجیره را بساز.", "ok");
    });
    reset();
  })();

  /* -------------------------------------------------------------- 2. stack */
  (function () {
    var root = $('[data-widget="stack"]');
    if (!root) return;
    var range = $("[data-stack-range]", root);
    var lenOut = $("[data-stack-len]", root);
    var canary = $("[data-stack-canary]", root);
    var frame = $("[data-stack-frame]", root);
    var msg = $("[data-stack-msg]", root);

    function buildRegions(on, len) {
      var base = [
        { key: "buf", name: "بافر محلی", bytes: 32, range: "offset 0–31" },
        { key: "canary", name: "قناری پشته", bytes: 8, range: "offset 32–39" },
        { key: "rbp", name: "قاب ذخیرهشده (RBP)", bytes: 8, range: on ? "offset 40–47" : "offset 32–39" },
        { key: "ret", name: "آدرس بازگشت", bytes: 8, range: on ? "offset 48–55" : "offset 40–47" }
      ];
      if (on) return base;
      return base.filter(function (r) { return r.key !== "canary"; });
    }
    function render() {
      var len = Number(range.value);
      var on = canary.checked;
      lenOut.textContent = fa(len);
      var regions = buildRegions(on, len);
      frame.innerHTML = "";
      var start = 0;
      regions.forEach(function (reg) {
        var bytes = reg.bytes;
        var written = clamp(len - start, 0, bytes);
        start += bytes;
        var el = document.createElement("div");
        el.className = "stack-region region-" + reg.key;
        if (written > 0) el.classList.add("region-hit");
        if (reg.key === "buf" && written === 0) el.classList.add("region-safe");
        var head = document.createElement("div");
        head.className = "stack-region-head";
        var nm = document.createElement("b");
        nm.textContent = reg.name;
        var rg = document.createElement("span");
        rg.textContent = reg.range + " · " + fa(bytes) + " بایت";
        head.appendChild(nm);
        head.appendChild(rg);
        var cells = document.createElement("div");
        cells.className = "stack-cells";
        for (var j = 0; j < bytes; j++) {
          var c = document.createElement("span");
          c.className = "stack-cell" + (j < written ? " on" : "");
          cells.appendChild(c);
        }
        el.appendChild(head);
        el.appendChild(cells);
        frame.appendChild(el);
      });

      var head = "طول ورودی " + fa(len) + " بایت: ";
      if (on) {
        if (len <= 32) setOut(msg, head + "ورودی داخل بافر ۳۲ بایتی جا شده است؛ هیچ دادهای بیرون از بافر نوشته نمیشود.", "ok");
        else if (len <= 40) setOut(msg, head + "بافر سرریز شده و قناری پشته بازنویسی شده است → stack smashing detected پیش از بازگشت از تابع.", "bad");
        else if (len <= 48) setOut(msg, head + "قناری و قاب ذخیرهشده (RBP) بازنویسی شدهاند؛ قناری فعال پیش از بازگشت تابع را متوقف میکند.", "bad");
        else setOut(msg, head + "قناری، RBP و آدرس بازگشت بازنویسی شدهاند؛ در این مدل، تشخیص قناری مانع استفاده از آدرس بازگشت میشود. بدون دور زدن قناری (مثلاً با نشت آن) زنجیره ادامه پیدا نمیکند.", "bad");
      } else {
        if (len <= 32) setOut(msg, head + "ورودی داخل بافر جا شده است.", "ok");
        else if (len <= 40) setOut(msg, head + "قاب ذخیرهشده (RBP) بازنویسی شد؛ هنوز آدرس بازگشت دستنخورده است. قناری خاموش است.", "warn");
        else setOut(msg, head + "آدرس بازگشت بازنویسی شد → در این مدل انتزاعی راه برای کنترل جریان باز است. قناری خاموش است و NX/ASLR در این آزمایشگاه مدل نشدهاند.", "bad");
      }
    }
    range.addEventListener("input", render);
    canary.addEventListener("change", render);
    render();
  })();

  /* --------------------------------------------------------- 3. mitigation */
  (function () {
    var root = $('[data-widget="mitigation"]');
    if (!root) return;
    var inputs = $all("[data-mit]", root);
    var summary = $("[data-mit-summary]", root);
    var grid = $("[data-mit-grid]", root);
    var LABEL = { open: "باز", leak: "نیازمند نشت", detect: "قابل تشخیص", blocked: "مسدود / سخت", off: "موضوعی نیست" };

    function evaluate(m) {
      var list = [];
      // 1
      if (m.nx && m.canary) list.push({ t: "اجرای کد تزریقی روی پشته", s: "blocked", tag: "NX + Canary", d: "NX اجازهٔ اجرای داده را نمیدهد و قناری هم سرریز را پیش از بازگشت تشخیص میدهد." });
      else if (m.nx) list.push({ t: "اجرای کد تزریقی روی پشته", s: "blocked", tag: "NX", d: "صفحهٔ پشته اجرایی نیست؛ کد تزریقی اجرا نمیشود و مهاجم باید سراغ کد موجود (ROP) برود." });
      else if (m.canary) list.push({ t: "اجرای کد تزریقی روی پشته", s: "detect", tag: "Canary", d: "قناری سرریز را تشخیص میدهد، اما اجرای داده روی پشته هنوز مجاز است." });
      else list.push({ t: "اجرای کد تزریقی روی پشته", s: "open", tag: "باز", d: "بدون NX و قناری، نوشتن کد روی پشته و اجرای آن ممکن میشود." });
      // 2
      if (m.cet) list.push({ t: "ROP کلاسیک (بازگشت به gadgetها)", s: "blocked", tag: "CET / Shadow Stack", d: "پشتهٔ سایه تطابق آدرس بازگشت را بررسی میکند؛ اجرای زنجیرهٔ ROP کلاسیک متوقف میشود." });
      else if (m.aslr && m.canary) list.push({ t: "ROP کلاسیک (بازگشت به gadgetها)", s: "leak", tag: "ASLR + Canary", d: "ASLR آدرس gadgetها را نامعلوم کرده و قناری هم باید دور زده شود؛ زنجیره به نشت نیاز دارد." });
      else if (m.aslr) list.push({ t: "ROP کلاسیک (بازگشت به gadgetها)", s: "leak", tag: "ASLR", d: "آدرس پایهٔ کتابخانه تصادفی است؛ بدون نشت اطلاعات هدفگیری gadget ممکن نیست." });
      else if (m.canary) list.push({ t: "ROP کلاسیک (بازگشت به gadgetها)", s: "detect", tag: "Canary", d: "آدرسها ثابتاند، اما سرریز باید قناری را دور بزند یا مقدار آن نشت شود." });
      else list.push({ t: "ROP کلاسیک (بازگشت به gadgetها)", s: "open", tag: "باز", d: "آدرسها ثابت و بازگشت محافظتنشده است؛ ساخت زنجیرهٔ ROP ممکن میشود." });
      // 3
      if (m.relro && m.aslr) list.push({ t: "بازنویسی جدول GOT", s: "blocked", tag: "Full RELRO + ASLR", d: "GOT پس از بارگذاری فقطخواندنی است و آدرس آن هم تصادفی است." });
      else if (m.relro) list.push({ t: "بازنویسی جدول GOT", s: "blocked", tag: "Full RELRO", d: "جدول GOT قفل شده و نوشتن در آن ممکن نیست." });
      else if (m.aslr) list.push({ t: "بازنویسی جدول GOT", s: "leak", tag: "ASLR", d: "GOT نوشتنی است، اما آدرس آن باید ابتدا با یک نشت افشا شود." });
      else list.push({ t: "بازنویسی جدول GOT", s: "open", tag: "باز", d: "GOT نوشتنی و آدرس آن ثابت است؛ تغییر یک ورودی میتواند جریان اجرا را عوض کند." });
      // 4
      if (m.mte) list.push({ t: "سرریز هیپ", s: "detect", tag: "MTE", d: "برچسب تخصیص با دسترسی خارج از مرز تطابق ندارد و پردازنده خطا گزارش میکند." });
      else list.push({ t: "سرریز هیپ", s: "open", tag: "باز", d: "بدون برچسبگذاری حافظه، سرریز هیپ میتواند متادیتای chunk مجاور را تغییر دهد." });
      // 5
      if (m.mte) list.push({ t: "استفادهٔ پس از آزادسازی (UAF)", s: "detect", tag: "MTE", d: "دسترسی به تخصیص آزادشده برچسب اشتباه دارد و همگام یا ناهمگام گزارش میشود." });
      else list.push({ t: "استفادهٔ پس از آزادسازی (UAF)", s: "open", tag: "باز", d: "حافظهٔ آزادشده میتواند بازتخصیص و با دادهٔ جدید پر شود؛ UAF به یک primitive تبدیل میشود." });
      // 6
      if (!m.aslr) list.push({ t: "نشت آدرس برای عبور از ASLR", s: "off", tag: "ASLR خاموش", d: "ASLR فعال نیست؛ نیازی به نشت نیست چون آدرسها ثابتاند." });
      else list.push({ t: "نشت آدرس برای عبور از ASLR", s: "leak", tag: "نیازمند نشت", d: "یک باگ نشت (خواندن خارج از محدوده، قالب رشته یا پیام خطای پرحرف) میتواند پایهٔ تصادفی را افشا کند." });
      return list;
    }

    function renderMit() {
      var m = {};
      inputs.forEach(function (i) { m[i.getAttribute("data-mit")] = i.checked; });
      var list = evaluate(m);
      var counts = { open: 0, leak: 0, detect: 0, blocked: 0, off: 0 };
      grid.innerHTML = "";
      list.forEach(function (it) {
        counts[it.s]++;
        var card = document.createElement("article");
        card.className = "mit-card";
        card.setAttribute("data-state", it.s);
        var head = document.createElement("div");
        head.className = "mit-card-head";
        var h3 = document.createElement("h3");
        h3.textContent = it.t;
        var st = document.createElement("span");
        st.className = "mit-status";
        st.textContent = LABEL[it.s];
        head.appendChild(h3);
        head.appendChild(st);
        var p = document.createElement("p");
        p.textContent = it.tag + " — " + it.d;
        card.appendChild(head);
        card.appendChild(p);
        grid.appendChild(card);
      });
      var active = inputs.filter(function (i) { return i.checked; }).length;
      var parts = [];
      if (counts.blocked) parts.push(fa(counts.blocked) + " مسدود/سخت");
      if (counts.detect) parts.push(fa(counts.detect) + " قابل تشخیص");
      if (counts.leak) parts.push(fa(counts.leak) + " نیازمند نشت");
      if (counts.open) parts.push(fa(counts.open) + " باز");
      if (counts.off) parts.push(fa(counts.off) + " موضوعی نیست");
      summary.textContent = "با " + fa(active) + " دفاع فعال، از ۶ مرحله: " + parts.join("، ") + ". دفاع لایهای یعنی مهاجم باید چند مرحله را همزمان حل کند، نه فقط یکی را.";
    }
    inputs.forEach(function (i) { i.addEventListener("change", renderMit); });
    renderMit();
  })();

  /* ------------------------------------------------------------------ 4. jit */
  (function () {
    var root = $('[data-widget="jit"]');
    if (!root) return;
    var stepsEl = $("[data-jit-steps]", root);
    var stageEl = $("[data-jit-stage]", root);
    var msg = $("[data-jit-msg]", root);
    var nextBtn = $("[data-jit-next]", root);
    var resetBtn = $("[data-jit-reset]", root);

    var STAGES = [
      {
        label: "۱. گرمکردن تابع",
        title: "تابع روی آرایهٔ اعداد اعشاری گرم میشود",
        desc: "تابع خواندن، هزاران بار روی آرایهای از اعداد اعشاری اجرا میشود تا موتور آن را «داغ» تشخیص دهد.",
        cells: [{ v: "1.1", tag: "double" }, { v: "2.2", tag: "double" }, { v: "3.3", tag: "double" }],
        meta: [["وضعیت JIT", "مفسر / baseline"], ["نوع عناصر", "PACKED_DOUBLE_ELEMENTS"]],
        msg: "آرایه با اعداد اعشاری ساخته شده و تابع در حال گرمشدن است."
      },
      {
        label: "۲. بهینهسازی JIT",
        title: "JIT فرض نوع را در کد بهینهشده ثبت میکند",
        desc: "کد بهینهساز بر اساس بازخورد نوع فرض میکند هر عنصر یک عدد اعشاری ۶۴ بیتی است و بررسیهای نوع را حذف میکند.",
        cells: [{ v: "1.1", tag: "double" }, { v: "2.2", tag: "double" }, { v: "3.3", tag: "double" }],
        meta: [["وضعیت JIT", "کد بهینهشده"], ["فرض نوع", "هر عنصر = double"]],
        msg: "کد بهینهشده دیگر در هر دسترسی بررسی نمیکند که عنصر واقعاً double است یا نه."
      },
      {
        label: "۳. تغییر نوع",
        title: "عناصر آرایه در واقع به اشیاء تبدیل میشوند",
        desc: "در یک باگ نوع، عنصر آرایه به اشارهگری به یک شیء تبدیل میشود، در حالی که کد بهینهشده همچنان آن را double میبیند.",
        cells: [{ v: "1.1", tag: "double" }, { v: "{marker: 0x1337}", tag: "object" }, { v: "3.3", tag: "double" }],
        meta: [["نوع واقعی عناصر", "PACKED_ELEMENTS"], ["فرض JIT", "هنوز double"]],
        msg: "کد بهینهشده برای عنصر دوم فرض double دارد؛ سردرگمی نوع شکل گرفته است."
      },
      {
        label: "۴. خواندن addrof",
        title: "بیتهای اشارهگر بهصورت عدد اعشاری خوانده میشوند",
        desc: "کد بهینهشده ۶۴ بیت عنصر را بهعنوان یک double برمیگرداند؛ در واقع همان بیتهای آدرس شیء است. این یعنی primitive به نام addrof.",
        cells: [{ v: "1.1", tag: "double" }, { v: "4.905e-310", tag: "leak" }, { v: "3.3", tag: "double" }],
        meta: [["addrof (آدرس ساختگی)", "0x00007f3a2c001337"], ["خواندهشده بهعنوان double", "≈ 4.905e-310"], ["مسیر معکوس", "fakeobj: عدد → ارجاع جعلی"]],
        msg: "addrof ساخته شد! حالا با مسیر معکوس (fakeobj) میتوان از یک عدد، ارجاعی به آدرس دلخواه ساخت. این نمایش کاملاً انتزاعی است."
      }
    ];
    var idx = 0;

    function renderJit() {
      stepsEl.innerHTML = "";
      STAGES.forEach(function (st, i) {
        var b = document.createElement("button");
        b.type = "button";
        b.className = "jit-step" + (i === idx ? " active" : "") + (i < idx ? " done" : "");
        b.textContent = st.label;
        b.addEventListener("click", function () { idx = i; renderJit(); });
        stepsEl.appendChild(b);
      });
      var st = STAGES[idx];
      var html = "<h3>" + st.title + "</h3><p>" + st.desc + "</p><div class=\"jit-array\">";
      st.cells.forEach(function (c) {
        html += "<div class=\"jit-cell " + c.tag + "\"><span>" + c.v + "</span><small>" + (c.tag === "double" ? "عدد اعشاری" : c.tag === "object" ? "شیء (اشارهگر)" : "بیتهای آدرس") + "</small></div>";
      });
      html += "</div><div class=\"jit-meta\">";
      st.meta.forEach(function (m) { html += "<div><span>" + m[0] + "</span><b>" + m[1] + "</b></div>"; });
      html += "</div>";
      if (idx === 3) html += "<span class=\"jit-badge\">addrof فعال شد</span>";
      stageEl.innerHTML = html;
      setOut(msg, st.msg, idx === 3 ? "ok" : undefined);
      if (nextBtn) nextBtn.disabled = idx >= STAGES.length - 1;
    }
    if (nextBtn) nextBtn.addEventListener("click", function () {
      if (idx < STAGES.length - 1) { idx++; renderJit(); }
    });
    if (resetBtn) resetBtn.addEventListener("click", function () { idx = 0; renderJit(); });
    renderJit();
  })();

  /* ----------------------------------------------------------------- 5. fuzz */
  (function () {
    var root = $('[data-widget="fuzz"]');
    if (!root) return;
    var TOTAL = 24;
    var runsEl = $("[data-fuzz-runs]", root);
    var covEl = $("[data-fuzz-cov]", root);
    var corpusEl = $("[data-fuzz-corpus]", root);
    var crashEl = $("[data-fuzz-crashes]", root);
    var grid = $("[data-fuzz-grid]", root);
    var logEl = $("[data-fuzz-log]", root);
    var runBtn = $("[data-fuzz-run]", root);
    var stepBtn = $("[data-fuzz-step]", root);
    var resetBtn = $("[data-fuzz-reset]", root);
    var st;

    function init() {
      st = { runs: 0, cov: [0, 1], corpus: 1, crashes: 0, found: false, crashCell: 23, log: ["هدف شبیهسازیشده با ۲۴ لبهٔ کد آماده است. «اجرای ۱۰۰ جهش» را بزن."] };
      grid.innerHTML = "";
      for (var i = 0; i < TOTAL; i++) {
        var c = document.createElement("span");
        c.className = "fuzz-cell";
        c.setAttribute("data-cell", String(i));
        grid.appendChild(c);
      }
      renderFuzz();
    }
    function addLog(text, cls) {
      st.log.unshift({ text: text, cls: cls || "" });
      if (st.log.length > 6) st.log.length = 6;
    }
    function step() {
      st.runs++;
      if (st.cov.length < TOTAL - 1) {
        var pNew = 0.58 - st.cov.length * 0.022;
        if (Math.random() < pNew) {
          var candidates = [];
          for (var i = 0; i < TOTAL; i++) if (st.cov.indexOf(i) === -1 && i !== st.crashCell) candidates.push(i);
          if (candidates.length) {
            var edge = candidates[Math.floor(Math.random() * candidates.length)];
            st.cov.push(edge);
            st.corpus++;
            addLog("اجرای #" + fa(st.runs) + " — لبهٔ جدید " + fa(edge + 1) + " پوشش داده شد؛ ورودی به corpus اضافه شد (corpus: " + fa(st.corpus) + ").", "new");
          }
        }
      }
      if (!st.found && st.runs >= 55 && st.cov.length >= 8) {
        var chance = st.runs >= 220 ? 1 : 0.085;
        if (Math.random() < chance) {
          st.found = true;
          st.crashes = 1;
          addLog("کرش یکتا در اجرای #" + fa(st.runs) + " ثبت شد (پوشش " + fa(Math.round((st.cov.length / TOTAL) * 100)) + "٪). ورودی باید کمینه و ریشهیابی شود.", "crash");
        }
      }
    }
    function renderFuzz() {
      runsEl.textContent = fa(st.runs);
      covEl.textContent = fa(Math.round((st.cov.length / TOTAL) * 100)) + "٪";
      corpusEl.textContent = fa(st.corpus);
      crashEl.textContent = fa(st.crashes);
      $all(".fuzz-cell", grid).forEach(function (c, i) {
        c.classList.toggle("on", st.cov.indexOf(i) !== -1);
        c.classList.toggle("crash", st.found && i === st.crashCell);
      });
      logEl.innerHTML = "";
      st.log.forEach(function (entry) {
        var p = document.createElement("p");
        if (entry.cls) p.className = entry.cls;
        p.textContent = typeof entry === "string" ? entry : entry.text;
        logEl.appendChild(p);
      });
    }
    function runBatch(n) {
      for (var i = 0; i < n; i++) step();
      if (st.runs > 0 && !st.found) addLog("پس از " + fa(st.runs) + " اجرا: پوشش " + fa(Math.round((st.cov.length / TOTAL) * 100)) + "٪، corpus " + fa(st.corpus) + "؛ هنوز کرشی دیده نشده است. جهشها را ادامه بده.", "muted");
      renderFuzz();
    }
    runBtn.addEventListener("click", function () { runBatch(100); });
    stepBtn.addEventListener("click", function () { runBatch(1); });
    resetBtn.addEventListener("click", init);
    init();
  })();

  /* ------------------------------------------------------------- 6. symbolic */
  (function () {
    var root = $('[data-widget="symbolic"]');
    if (!root) return;
    var CONDS = [
      { code: "len(input) == 8", short: "طول ورودی برابر ۸" },
      { code: "input[0] == 'g'", short: "کاراکتر اول 'g'" },
      { code: "input[7] == '!'", short: "کاراکتر آخر '!'" }
    ];
    var state = [true, true, true];
    var condsEl = $("[data-sym-conds]", root);
    var constraintEl = $("[data-sym-constraint]", root);
    var resultEl = $("[data-sym-result]", root);
    var solveBtn = $("[data-sym-solve]", root);
    var resetBtn = $("[data-sym-reset]", root);

    function renderSym(resetResult) {
      condsEl.innerHTML = "";
      CONDS.forEach(function (c, i) {
        var b = document.createElement("button");
        b.type = "button";
        b.className = "sym-cond" + (state[i] ? " on" : "");
        b.setAttribute("aria-pressed", state[i] ? "true" : "false");
        var code = document.createElement("code");
        code.textContent = c.code;
        code.setAttribute("dir", "ltr");
        var pill = document.createElement("span");
        pill.className = "sym-state";
        pill.textContent = state[i] ? "درست" : "نقض";
        b.appendChild(code);
        b.appendChild(pill);
        b.addEventListener("click", function () {
          state[i] = !state[i];
          renderSym(true);
        });
        condsEl.appendChild(b);
      });
      constraintEl.textContent = CONDS.map(function (c, i) { return state[i] ? c.code : "!(" + c.code + ")"; }).join(" && ");
      if (resetResult) {
        resultEl.className = "sym-result";
        resultEl.textContent = "قیدها تغییر کردند؛ دوباره «حل قیدها با SMT» را بزن.";
      }
    }
    solveBtn.addEventListener("click", function () {
      var bad = [];
      CONDS.forEach(function (c, i) { if (!state[i]) bad.push(c.short); });
      if (bad.length === 0) {
        resultEl.className = "sym-result ok";
        resultEl.innerHTML = "مسیر SAT است؛ solver ورودی <code dir=\"ltr\">gray-de!</code> را ساخت (۸ کاراکتر، با g شروع و با ! تمام میشود) که هر سه شرط را برآورده میکند.";
      } else {
        resultEl.className = "sym-result bad";
        resultEl.textContent = "برای رسیدن به شاخهٔ هدف UNSAT است؛ قیدهای نقضشده: " + bad.join("، ") + ". solver میتواند برای مسیر جایگزین ورودی بسازد، اما آن مسیر به هدف نمیرسد.";
      }
    });
    resetBtn.addEventListener("click", function () {
      state = [true, true, true];
      renderSym(true);
    });
    renderSym(false);
    resultEl.textContent = "هنوز حل نشده است؛ دکمهٔ «حل قیدها با SMT» را بزن.";
  })();

  /* ---------------------------------------------------------------- 7. patch */
  (function () {
    var root = $('[data-widget="patch"]');
    if (!root) return;
    var revealBtn = $("[data-patch-reveal]", root);
    var hintBtn = $("[data-patch-hint]", root);
    var msg = $("[data-patch-msg]", root);
    var quiz = $("[data-patch-quiz]", root);
    var opts = $all("[data-patch-answer]", root);
    var explain = $("[data-patch-explain]", root);
    var retry = $("[data-patch-retry]", root);
    var quizDone = false;
    if (revealBtn) revealBtn.addEventListener("click", function () {
      quiz.hidden = false;
      setOut(msg, "تفاوت اصلی در یک شرط مرزی است: نسخهٔ ۱.۲ اجازهٔ n = 64 را میداد، اما نسخهٔ ۱.۳ آن را رد میکند. حالا بگو کدام ورودی نسخهٔ قدیمی را میشکند.", "warn");
    });
    if (hintBtn) hintBtn.addEventListener("click", function () {
      setOut(msg, "به sizeof(buf) نگاه کن: بافر ۶۴ بایتی است و کد بعد از کپی، خانهٔ buf[n] را صفر میکند. اگر n = 64 باشد، نوشتن در buf[64] یک بایت بیرون از بافر است (off-by-one). شرط جدید n >= sizeof(buf) دقیقاً همین حالت مرزی را میبندد.");
    });
    function resetPatchQuiz() {
      quizDone = false;
      opts.forEach(function (o) { o.disabled = false; o.classList.remove("correct", "wrong"); });
      if (explain) explain.hidden = true;
      if (retry) retry.hidden = true;
    }
    opts.forEach(function (o) {
      o.addEventListener("click", function () {
        if (quizDone) return;
        quizDone = true;
        var correct = o.getAttribute("data-patch-answer") === "1";
        opts.forEach(function (x) {
          x.disabled = true;
          if (x.getAttribute("data-patch-answer") === "1") x.classList.add("correct");
        });
        if (!correct) o.classList.add("wrong");
        if (explain) explain.hidden = false;
        if (retry) retry.hidden = false;
        setOut(msg, correct ? "✓ درست است: n = 64 باعث نوشتن یک بایت صفر بیرون از بافر میشود؛ وصله همین مرز را میبندد." : "پاسخ درست را کنار گزینهٔ درست ببین و توضیح زیر آن را بخوان؛ بعد دوباره تلاش کن.", correct ? "ok" : "bad");
      });
    });
    if (retry) retry.addEventListener("click", resetPatchQuiz);
    setOut(msg, "دو نسخه را مقایسه کن؛ دکمهٔ «بررسی تفاوت» را بزن.");
  })();
})();
