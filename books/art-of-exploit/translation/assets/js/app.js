/* Hacking: The Art of Exploitation — Persian reading interface (offline) */
(function () {
  "use strict";

  var FA_DIGITS = "۰۱۲۳۴۵۶۷۸۹";
  function fa(n) { return String(n).replace(/\d/g, function (d) { return FA_DIGITS[+d]; }); }
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function $(sel, root) { return (root || document).querySelector(sel); }
  function $all(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  var reduceMotion = !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  var UNITS = ["front","0x100","0x200","0x300","0x400","0x500","0x600","0x700","0x800","references"];
  var TOTAL = UNITS.length;

  /* ------------------------------------------------------------------ state */
  var STORE_KEY = "tao-progress-v1";
  var progress = { chapters: {}, labs: {} };
  try {
    var raw = localStorage.getItem(STORE_KEY);
    if (raw) {
      var parsed = JSON.parse(raw);
      if (parsed && typeof parsed === "object") {
        progress.chapters = parsed.chapters || {};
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
    var dark = document.documentElement.dataset.theme !== "light";
    var label = dark ? "تغییر به تم روشن" : "تغییر به تم تیره";
    themeBtn.setAttribute("aria-label", label);
    themeBtn.title = label;
  }
  if (themeBtn) {
    applyThemeLabel();
    themeBtn.addEventListener("click", function () {
      var next = document.documentElement.dataset.theme === "light" ? "dark" : "light";
      document.documentElement.dataset.theme = next;
      try { localStorage.setItem("tao-theme", next); } catch (err) { /* ignore */ }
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
        el.style.setProperty("--ry", (px * 12).toFixed(2) + "deg");
        el.style.setProperty("--rx", (-py * 8).toFixed(2) + "deg");
      });
      el.addEventListener("pointerleave", function () {
        el.style.removeProperty("--ry");
        el.style.removeProperty("--rx");
      });
    });
  }

  /* -------------------------------------------------------------- completion */
  function unitLabel(u) {
    if (u === "front") return "پیشگفتار";
    if (u === "references") return "منابع";
    return "فصل " + u;
  }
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
    var readN = 0, nextU = null;
    UNITS.forEach(function (u) {
      if (progress.chapters[u]) readN++;
      else if (nextU === null) nextU = u;
    });
    var countEl = $("[data-progress-count]");
    if (countEl) countEl.textContent = fa(readN);
    var bar = $("[data-progress-bar]");
    if (bar) bar.style.width = ((readN / TOTAL) * 100).toFixed(1) + "%";
    var track = $("[data-progress-track]");
    if (track) track.setAttribute("aria-valuenow", String(readN));
    var hint = $("[data-progress-hint]");
    if (hint) {
      if (readN === 0) hint.textContent = "هنوز واحدی را علامت نزده‌ای؛ با مقدمه شروع کن و هر بخش را که تمام کردی علامت بزن.";
      else if (readN >= TOTAL) hint.textContent = "همهٔ ۸ فصل، پیشگفتار و منابع را خوانده‌ای! حالا راهنمای مطالعه و آزمایشگاه‌ها را مرور کن.";
      else hint.textContent = fa(readN) + " واحد خوانده شده؛ ادامهٔ مسیر: " + unitLabel(nextU) + ".";
    }
    $all(".js-continue").forEach(function (a) {
      if (nextU === null) {
        a.hidden = false;
        a.setAttribute("href", "index.html");
        a.textContent = "مرور فهرست کامل کتاب";
      } else if (readN === 0) {
        a.hidden = true;
      } else {
        a.hidden = false;
        a.setAttribute("href", nextU + ".html");
        a.textContent = "ادامه از " + unitLabel(nextU);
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
      if (countOut) countOut.textContent = fa(visible) + " واحد";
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
    gSearch.addEventListener("input", function () {
      var q = gSearch.value.trim().toLowerCase();
      var visible = 0;
      gItems.forEach(function (item) {
        var ok = !q || (item.getAttribute("data-term") || "").indexOf(q) !== -1;
        item.classList.toggle("is-hidden", !ok);
        if (ok) visible++;
      });
      if (gCount) gCount.textContent = fa(visible) + " اصطلاح";
      if (gEmpty) gEmpty.hidden = visible !== 0;
    });
  }

  /* --------------------------------------------------------- toc search */
  var tocSearch = $("#tocSearch");
  if (tocSearch) {
    var tocItems = $all(".toc-item");
    var tocEmpty = $("[data-toc-empty]");
    var tocParts = $all(".toc-part");
    tocSearch.addEventListener("input", function () {
      var q = tocSearch.value.trim().toLowerCase();
      var shown = 0;
      tocItems.forEach(function (it) {
        var hay = (it.getAttribute("data-search") || it.textContent || "").toLowerCase();
        var ok = !q || hay.indexOf(q) !== -1;
        it.classList.toggle("is-hidden", !ok);
        if (ok) shown++;
      });
      tocParts.forEach(function (p) {
        var any = $all(".toc-item:not(.is-hidden)", p).length > 0;
        p.style.display = any ? "" : "none";
      });
      if (tocEmpty) tocEmpty.hidden = shown !== 0;
    });
  }

  /* ------------------------------------------------------------------ labs */
  function setOut(el, text, tone) {
    if (!el) return;
    el.textContent = text;
    el.classList.remove("ok", "warn", "bad");
    if (tone) el.classList.add(tone);
  }

  /* 1. client-side price tampering */
  (function () {
    var root = $('[data-widget="lab-client"]');
    if (!root) return;
    var price = $("[data-client-price]", root);
    var validate = $("[data-client-validate]", root);
    var run = $("[data-client-run]", root);
    var out = $("[data-client-out]", root);
    if (!run) return;
    run.addEventListener("click", function () {
      var p = Number(price.value);
      if (!isFinite(p) || p < 0) { setOut(out, "قیمت نامعتبر است."); return; }
      if (validate.checked && p !== 249000) {
        setOut(out, "POST /cart/add\nprice=249000\n\nپاسخ سرور: 400 Bad Request — قیمت با کاتالوگ سرور مطابقت ندارد.\n✓ اعتبارسنجی سمت سرور جلوی دستکاری را گرفت.", "ok");
      } else if (p !== 249000) {
        setOut(out, "POST /cart/add\nprice=" + p + "\n\nپاسخ سرور: 200 OK — «هدف امن» به سبد اضافه شد.\n✗ سرور به فیلد مخفی price اعتماد کرد؛ مهاجم می‌تواند قیمت را کاهش دهد.", "bad");
      } else {
        setOut(out, "POST /cart/add\nprice=249000\n\nپاسخ سرور: 200 OK — سفارش با قیمت درست ثبت شد.", "warn");
      }
    });
  })();

  /* 2. username enumeration */
  (function () {
    var root = $('[data-widget="lab-auth"]');
    if (!root) return;
    var user = $("[data-auth-user]", root);
    var pass = $("[data-auth-pass]", root);
    var unified = $("[data-auth-unified]", root);
    var run = $("[data-auth-run]", root);
    var out = $("[data-auth-out]", root);
    if (!run) return;
    var USERS = { admin: "letmein", alice: "spring2024" };
    run.addEventListener("click", function () {
      var u = (user.value || "").trim().toLowerCase();
      var p = (pass.value || "").trim();
      var exists = Object.prototype.hasOwnProperty.call(USERS, u);
      var ok = exists && USERS[u] === p;
      var body = ok ? "ورود موفق: نشست برای کاربر " + u + " ساخته شد." :
        (unified.checked ? "نام کاربری یا رمز عبور نادرست است." :
          (exists ? "رمز عبور برای این نام کاربری نادرست است." : "کاربری با این نام کاربری یافت نشد."));
      setOut(out, "POST /login\nusername=" + (u || "…") + "\n\nپاسخ سرور: " + body, ok ? "ok" : (exists && !unified.checked ? "warn" : "bad"));
      if (!ok && exists && !unified.checked) out.textContent += "\n✗ پیام متفاوت، وجود نام کاربری «" + u + "» را افشا کرد.";
    });
  })();

  /* 3. IDOR */
  (function () {
    var root = $('[data-widget="lab-idor"]');
    if (!root) return;
    var id = $("[data-idor-id]", root);
    var check = $("[data-idor-check]", root);
    var run = $("[data-idor-run]", root);
    var out = $("[data-idor-out]", root);
    if (!run) return;
    var INVOICES = {
      "1001": "فاکتور 1001 — مشتری: سارا — مبلغ: ۱٬۲۰۰٬۰۰۰ ریال",
      "1002": "فاکتور 1002 — مشتری: مهدی — مبلغ: ۸۵۰٬۰۰۰ ریال",
      "1003": "فاکتور 1003 — مشتری: gray-deer — مبلغ: ۳٬۴۰۰٬۰۰۰ ریال",
      "1004": "فاکتور 1004 — مشتری: مدیر سیستم — مبلغ: ۱۹٬۰۰۰٬۰۰۰ ریال — یادداشت: کد تخفیف داخلی ADMIN-2026",
      "1005": "فاکتور 1005 — مشتری: نگار — مبلغ: ۴۱۰٬۰۰۰ ریال"
    };
    run.addEventListener("click", function () {
      var k = (id.value || "").trim();
      if (!INVOICES[k]) { setOut(out, "GET /invoice?id=" + k + "\n\nپاسخ سرور: 404 Not Found — فاکتوری با این شناسه وجود ندارد.", "warn"); return; }
      var own = k === "1003";
      var authorized = own || !check.checked;
      if (!authorized) {
        setOut(out, "GET /invoice?id=" + k + "\n\nپاسخ سرور: 403 Forbidden — این فاکتور متعلق به شما نیست.\n✓ سرور مالکیت منبع را بررسی کرد.", "ok");
      } else {
        setOut(out, "GET /invoice?id=" + k + "\n\n" + INVOICES[k] + (own ? "" : "\n✗ سرور فقط شناسه را بررسی کرد و مالکیت را نه؛ IDOR!"), own ? "warn" : "bad");
      }
    });
  })();

  /* 4. SQL injection mock */
  (function () {
    var root = $('[data-widget="lab-sqli"]');
    if (!root) return;
    var user = $("[data-sqli-user]", root);
    var run = $("[data-sqli-run]", root);
    var out = $("[data-sqli-out]", root);
    if (!run) return;
    var ROWS = [
      { id: 1, name: "admin", role: "administrator" },
      { id: 2, name: "alice", role: "customer" },
      { id: 3, name: "bob", role: "customer" }
    ];
    run.addEventListener("click", function () {
      var v = user.value || "";
      var query = "SELECT id, name, role FROM users WHERE name = '" + v + "'";
      var lower = v.toLowerCase();
      var bypass = /'\s*or\s*'?1'?\s*=\s*'?1/.test(lower) || /'\s*or\s+1\s*=\s*1/.test(lower) || /'\s*or\s+true/.test(lower) || lower.indexOf("' or '1'='1") !== -1;
      var rows = [];
      if (bypass) rows = ROWS;
      else {
        var exact = ROWS.filter(function (r) { return r.name === v; });
        if (exact.length) rows = exact;
      }
      var text = "پرس‌وجوی ساخته‌شده:\n" + query + "\n\n";
      if (bypass) text += "نتیجه: همهٔ ردیف‌ها برگشتند!\n" + rows.map(function (r) { return r.id + " | " + r.name + " | " + r.role; }).join("\n") + "\n✗ شرط WHERE با ورودی مهاجم دور زده شد (شبیه‌سازی آموزشی).";
      else if (rows.length) text += "نتیجه:\n" + rows.map(function (r) { return r.id + " | " + r.name + " | " + r.role; }).join("\n");
      else text += "نتیجه: ردیفی یافت نشد.";
      setOut(out, text, bypass ? "bad" : "ok");
    });
  })();

  /* 5. XSS encoder */
  (function () {
    var root = $('[data-widget="lab-xss"]');
    if (!root) return;
    var payload = $("[data-xss-payload]", root);
    var ctx = $("[data-xss-context]", root);
    var run = $("[data-xss-run]", root);
    var out = $("[data-xss-out]", root);
    if (!run) return;
    function enc(s) {
      return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#39;");
    }
    run.addEventListener("click", function () {
      var p = payload.value || "";
      var c = ctx.value;
      var dangerous = /<\s*script|onerror\s*=|onload\s*=|javascript:/i.test(p);
      var raw, safe;
      if (c === "body") { raw = "<div>" + p + "</div>"; safe = "<div>" + enc(p) + "</div>"; }
      else if (c === "attr") { raw = '<input value="' + p + '">'; safe = '<input value="' + enc(p) + '">'; }
      else if (c === "js") { raw = 'var msg = "' + p.replace(/\\/g, "\\\\").replace(/"/g, '\\"') + '";'; safe = 'var msg = "' + p.replace(/\\/g, "\\\\").replace(/"/g, '\\"').replace(/</g, "\\u003c").replace(/>/g, "\\u003e") + '";'; }
      else { raw = '<a href="' + p + '">link</a>'; safe = '<a href="' + enc(p).replace(/javascript:/gi, "") + '">link</a>'; }
      setOut(out, "خروجی بدون کدگذاری (اگر برنامه encode نکند):\n" + raw + "\n\nخروجی امن پس از کدگذاری متناسب با بافت:\n" + safe + (dangerous ? "\n\n⚠ payload شامل نشانه‌های اجرای اسکریپت است؛ در برنامهٔ واقعی باید در بافت درست کدگذاری یا رد شود." : ""), dangerous ? "warn" : "ok");
    });
  })();
})();
