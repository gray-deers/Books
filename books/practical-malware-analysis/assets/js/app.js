/* Practical Malware Analysis — Persian reading interface + offline labs */
(function () {
  "use strict";

  var FA_DIGITS = "۰۱۲۳۴۵۶۷۸۹";
  function fa(n) { return String(n).replace(/\d/g, function (d) { return FA_DIGITS[+d]; }); }
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function $(sel, root) { return (root || document).querySelector(sel); }
  function $all(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  var reduceMotion = !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  var UNITS = ["front", "ch00", "ch01", "ch02", "ch03", "ch04", "ch05", "ch06", "ch07", "ch08", "ch09", "ch10",
    "ch11", "ch12", "ch13", "ch14", "ch15", "ch16", "ch17", "ch18", "ch19", "ch20", "ch21",
    "appendix-a", "appendix-b", "appendix-c", "index"];
  var TOTAL = UNITS.length;

  /* ------------------------------------------------------------------ state */
  var STORE_KEY = "pma-progress-v1";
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
      try { localStorage.setItem("pma-theme", next); } catch (err) { /* ignore */ }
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
    if (u === "front") return "پیش‌گفتار و مقدمه";
    if (u === "index") return "نمایهٔ موضوعی";
    if (u.indexOf("appendix-") === 0) return "پیوست " + u.slice(-1).toUpperCase();
    return "فصل " + fa(parseInt(u.slice(2), 10));
  }
  function unitHref(u) {
    return "translation/" + (u === "index" ? "subject-index.html" : u + ".html");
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
      if (readN === 0) hint.textContent = "هنوز واحدی را علامت نزده‌ای؛ از فصل صفر شروع کن و هر بخش را که تمام کردی علامت بزن.";
      else if (readN >= TOTAL) hint.textContent = "همهٔ ۲۷ واحد را خوانده‌ای! حالا آزمایشگاه‌ها و منابع را مرور کن.";
      else hint.textContent = fa(readN) + " واحد خوانده شده؛ ادامهٔ مسیر: " + unitLabel(nextU) + ".";
    }
    $all(".js-continue").forEach(function (a) {
      if (nextU === null) {
        a.hidden = false;
        a.setAttribute("href", "translation/index.html");
        a.textContent = "مرور فهرست کامل کتاب";
      } else if (readN === 0) {
        a.hidden = true;
      } else {
        a.hidden = false;
        a.setAttribute("href", unitHref(nextU));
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

  /* ---------------------------------------------------------- subject index */
  var indexBody = $("#indexBody");
  var indexSearch = $("#indexSearch");
  if (indexBody && indexSearch) {
    var iCount = $("[data-index-count]");
    var iEmpty = $("[data-index-empty]");
    var directLis = function (ul) {
      return Array.prototype.filter.call(ul.children, function (el) { return el.tagName === "LI"; });
    };
    var unhideAll = function (li) {
      li.classList.remove("is-hidden");
      $all("li", li).forEach(function (x) { x.classList.remove("is-hidden"); });
    };
    var filterLi = function (li, q) {
      if (!q) { unhideAll(li); return true; }
      var ownEl = null, subUl = null;
      for (var i = 0; i < li.children.length; i++) {
        var ch = li.children[i];
        if (ch.classList.contains("li-text") && !ownEl) ownEl = ch;
        if (ch.tagName === "UL" && !subUl) subUl = ch;
      }
      var own = (ownEl ? ownEl.textContent : "").toLowerCase();
      var ownMatch = own.indexOf(q) !== -1;
      var subAny = false;
      if (subUl) {
        var kids = directLis(subUl);
        if (ownMatch) {
          kids.forEach(function (k) { unhideAll(k); subAny = true; });
        } else {
          kids.forEach(function (k) { if (filterLi(k, q)) subAny = true; });
        }
      }
      if (ownMatch || subAny) { li.classList.remove("is-hidden"); return true; }
      li.classList.add("is-hidden");
      return false;
    };
    var applyIndex = function () {
      var q = indexSearch.value.trim().toLowerCase();
      var visible = 0;
      var lastHead = null;
      var children = indexBody.children;
      for (var i = 0; i < children.length; i++) {
        var el = children[i];
        if (el.tagName === "H2") { lastHead = el; continue; }
        if (el.tagName === "UL") {
          var lis = directLis(el);
          var any = false;
          lis.forEach(function (li) { if (filterLi(li, q)) any = true; });
          el.classList.toggle("is-hidden", !any);
          if (lastHead) { lastHead.classList.toggle("is-hidden", !any); lastHead = null; }
          lis.forEach(function (li) { if (!li.classList.contains("is-hidden")) visible++; });
        }
      }
      visible = indexBody.querySelectorAll("li:not(.is-hidden)").length;
      if (iCount) iCount.textContent = fa(visible) + " مدخل";
      if (iEmpty) iEmpty.hidden = visible !== 0;
    };
    indexSearch.addEventListener("input", applyIndex);
    applyIndex();
  }

  /* --------------------------------------------------------- shared helpers */
  function setOut(el, text, tone) {
    if (!el) return;
    el.textContent = text;
    el.classList.remove("ok", "warn", "bad");
    if (tone) el.classList.add(tone);
  }
  function parseHexBytes(str) {
    var s = String(str || "").replace(/0x/gi, " ").replace(/[^0-9a-fA-F]/g, "");
    if (!s.length) return [];
    if (s.length % 2 !== 0) return null;
    var out = [];
    for (var i = 0; i < s.length; i += 2) out.push(parseInt(s.substr(i, 2), 16));
    return out;
  }
  function parseKey(v) {
    var s = String(v || "").trim();
    if (/^0x[0-9a-f]+$/i.test(s)) return parseInt(s, 16);
    if (/^[0-9a-f]+h$/i.test(s)) return parseInt(s.slice(0, -1), 16);
    if (/^-?\d+$/.test(s)) return parseInt(s, 10);
    if (s.length === 1) return s.charCodeAt(0);
    return NaN;
  }
  function bytesToHex(bytes) {
    return bytes.map(function (b) { return ("0" + (b & 0xFF).toString(16).toUpperCase()).slice(-2); }).join(" ");
  }
  function bytesToAscii(bytes) {
    return bytes.map(function (b) { return (b >= 32 && b <= 126) ? String.fromCharCode(b) : "."; }).join("");
  }
  function renderByteChips(container, bytes, hitSet, limit) {
    if (!container) return;
    container.innerHTML = "";
    var max = limit || 128;
    bytes.slice(0, max).forEach(function (b, i) {
      var sp = document.createElement("span");
      sp.className = "pma-byte" + (hitSet && hitSet[i] ? " hit" : "");
      sp.textContent = ("0" + b.toString(16).toUpperCase()).slice(-2);
      container.appendChild(sp);
    });
    if (bytes.length > max) {
      var more = document.createElement("span");
      more.className = "pma-byte dim";
      more.textContent = "… +" + (bytes.length - max);
      container.appendChild(more);
    }
  }

  /* ===================================================================== LABS */
  /* 1. PE header / sections explorer */
  (function () {
    var root = $('[data-widget="lab-pe"]');
    if (!root) return;
    var bar = $("[data-pe-bar]", root);
    var sel = $("[data-pe-section]", root);
    var stats = $("[data-pe-stats]", root);
    var out = $("[data-pe-out]", root);
    var scan = $("[data-pe-scan]", root);
    var showStr = $("[data-pe-strings]", root);
    if (!bar || !sel || !out) return;
    var SECTIONS = [
      { name: ".text", label: "کد اجرایی", raw: 0x6000, rawBytes: "24 KB", vsize: "0x6000", entropy: 6.38, flags: "R-X", color: "#8f1424",
        note: "کد اجرایی — آنتروپی متوسط", strings: [
          { t: "CreateRemoteThread", s: false }, { t: "VirtualAllocEx", s: false }, { t: "WriteProcessMemory", s: false },
          { t: "OpenProcess", s: false }, { t: "IsDebuggerPresent", s: true }
        ] },
      { name: ".rdata", label: "داده‌های فقط‌خواندنی", raw: 0x2000, rawBytes: "8 KB", vsize: "0x2000", entropy: 4.61, flags: "R--", color: "#a67c1e",
        note: "رشته‌ها و ثابت‌ها", strings: [
          { t: "kernel32.dll", s: false }, { t: "user32.dll", s: false }, { t: "advapi32.dll", s: false },
          { t: "http://update-check.example/gate.php", s: true }, { t: "Software\\Microsoft\\Windows\\CurrentVersion\\Run", s: true }
        ] },
      { name: ".data", label: "داده‌های خواندنی/نوشتنی", raw: 0x1000, rawBytes: "4 KB", vsize: "0x1000", entropy: 2.94, flags: "RW-", color: "#3f5f7a",
        note: "متغیرهای سراسری", strings: [
          { t: "svchost32", s: false }, { t: "Global\\PMA_Lab_Mutex", s: true }, { t: "Mozilla/5.0", s: false }
        ] },
      { name: ".rsrc", label: "منابع", raw: 0x4000, rawBytes: "16 KB", vsize: "0x4000", entropy: 7.92, flags: "R--", color: "#5b4636",
        note: "آنتروپی بالا — احتمال دادهٔ فشرده/رمز یا پیکربندی پکر", strings: [
          { t: "MZ (embedded at 0x2140)", s: true }, { t: "[high-entropy blob: 16 KB]", s: true }
        ] }
    ];
    var total = SECTIONS.reduce(function (a, s) { return a + s.raw; }, 0);
    var active = ".text";
    var byName = {};
    var btns = {};
    SECTIONS.forEach(function (s) {
      byName[s.name] = s;
      var b = document.createElement("button");
      b.type = "button";
      b.textContent = s.name;
      b.title = s.label + " — entropy " + s.entropy.toFixed(2);
      b.style.width = ((s.raw / total) * 100).toFixed(1) + "%";
      b.style.background = s.color;
      b.addEventListener("click", function () { active = s.name; sel.value = s.name; render(); });
      bar.appendChild(b);
      btns[s.name] = b;
    });
    function render() {
      var s = byName[active] || SECTIONS[0];
      SECTIONS.forEach(function (x) { if (btns[x.name]) btns[x.name].classList.toggle("active", x.name === active); });
      if (sel.value !== active) sel.value = active;
      var high = s.entropy >= 7.5;
      var mid = s.entropy >= 6.0;
      stats.innerHTML = '<span class="lab-stat">بخش: <b>' + s.name + '</b></span>' +
        '<span class="lab-stat">Virtual Size: <b>' + s.vsize + '</b></span>' +
        '<span class="lab-stat">Raw Size: <b>' + s.rawBytes + '</b></span>' +
        '<span class="lab-stat">Entropy: <b>' + s.entropy.toFixed(2) + '</b></span>' +
        '<span class="lab-stat">دسترسی: <b>' + s.flags + '</b></span>' +
        '<span class="lab-stat">' + (high ? "⚠ آنتروپی بالا" : (mid ? "آنتروپی متوسط" : "آنتروپی پایین")) + '</span>';
      var lines = [];
      lines.push("SECTION " + s.name + " — " + s.label);
      lines.push("Virtual Size " + s.vsize + " | Raw Size " + s.rawBytes + " | Entropy " + s.entropy.toFixed(2) + " | Flags " + s.flags);
      lines.push("وضعیت: " + s.note);
      if (high) lines.push("هشدار: آنتروپی نزدیک به ۸ است؛ این بخش احتمالاً فشرده یا رمزگذاری شده و باید پویا/پس از بسته‌گشایی بررسی شود.");
      if (showStr && showStr.checked) {
        lines.push("");
        lines.push("رشته‌های خوانا:");
        s.strings.forEach(function (st) { lines.push((st.s ? "  [!]  " : "       ") + st.t); });
      }
      setOut(out, lines.join("\n"), high ? "warn" : "");
    }
    sel.addEventListener("change", function () { active = sel.value; render(); });
    if (showStr) showStr.addEventListener("change", render);
    if (scan) {
      scan.addEventListener("click", function () {
        var sorted = SECTIONS.slice().sort(function (a, b) { return b.entropy - a.entropy; });
        var lines = ["ENTROPY SCAN — همهٔ بخش‌ها (نزولی)"];
        sorted.forEach(function (s) {
          var tag = s.entropy >= 7.5 ? "[!] likely packed/encrypted" : (s.entropy >= 6.0 ? "[~] medium" : "[ok] low");
          lines.push("  " + s.name + "  entropy " + s.entropy.toFixed(2) + "  " + tag);
        });
        lines.push("");
        lines.push("بیشترین آنتروپی: " + sorted[0].name + " (" + sorted[0].entropy.toFixed(2) + ") — این بخش را جداگانه و پس از بسته‌گشایی بررسی کن.");
        setOut(out, lines.join("\n"), sorted[0].entropy >= 7.5 ? "warn" : "");
      });
    }
    render();
  })();

  /* 2. x86 step machine */
  (function () {
    var root = $('[data-widget="lab-x86"]');
    if (!root) return;
    var regGrid = $("[data-x86-regs]", root);
    var stepBtn = $("[data-x86-step]", root);
    var resetBtn = $("[data-x86-reset]", root);
    var statusEl = $("[data-x86-status]", root);
    var out = $("[data-x86-out]", root);
    var explainEl = $("[data-x86-explain]", root);
    var stackEl = $("[data-x86-stack]", root);
    if (!regGrid || !stepBtn || !out) return;
    var REGS = ["EAX", "EBX", "ECX", "EDX", "ESI", "EDI", "EBP", "ESP", "EIP", "ZF"];
    var PROG = [
      { addr: "0x00401000", asm: "mov eax, 5", op: "mov", reg: "EAX", val: 5, explain: "مقدار 5 در EAX قرار گرفت." },
      { addr: "0x00401005", asm: "mov ebx, 3", op: "mov", reg: "EBX", val: 3, explain: "مقدار 3 در EBX قرار گرفت." },
      { addr: "0x0040100A", asm: "add eax, ebx", op: "add", explain: "EAX = EAX + EBX = 5 + 3 = 8؛ چون نتیجه صفر نیست، ZF برابر 0 می‌ماند." },
      { addr: "0x0040100C", asm: "cmp eax, 8", op: "cmp", val: 8, explain: "cmp مثل تفریق است ولی نتیجه را ذخیره نمی‌کند؛ چون EAX با 8 برابر است، ZF=1 می‌شود." },
      { addr: "0x0040100F", asm: "jne 0x0040101A", op: "jne", target: "0x0040101A", explain: "jne وقتی می‌پرد که ZF=0 باشد. اینجا ZF=1 است، پس پرش رخ نمی‌دهد و به دستور بعدی می‌رویم." },
      { addr: "0x00401011", asm: "push eax", op: "push", reg: "EAX", explain: "مقدار EAX (یعنی 8) روی پشته گذاشته شد و ESP چهار واحد کم شد." },
      { addr: "0x00401012", asm: "pop ecx", op: "pop", reg: "ECX", explain: "مقدار بالای پشته (8) در ECX ریخته شد و ESP به جای قبل برگشت." },
      { addr: "0x00401013", asm: "mov edx, 0x00401000", op: "mov", reg: "EDX", val: 0x00401000, explain: "آدرس 0x00401000 در EDX قرار گرفت." },
      { addr: "0x00401018", asm: "jmp 0x0040101F", op: "jmp", target: "0x0040101F", explain: "پرش بی‌قید و شرط به 0x0040101F؛ دستورهای میان این دو آدرس اجرا نمی‌شوند." },
      { addr: "0x0040101F", asm: "nop", op: "nop", explain: "دستور nop کاری انجام نمی‌دهد؛ برنامه به پایان می‌رسد و ECX برابر 8 است." }
    ];
    var ADDR = {};
    PROG.forEach(function (ins, i) { ADDR[ins.addr] = i; });
    var state;
    function hex8(v) { return "0x" + ("00000000" + (v >>> 0).toString(16).toUpperCase()).slice(-8); }
    function init() {
      state = {
        pc: 0, halted: false, stack: [],
        regs: { EAX: 0, EBX: 0, ECX: 0, EDX: 0, ESI: 0, EDI: 0, EBP: 0, ESP: 0x0019FF00 },
        zf: 0, changed: [], executed: null
      };
      render("برنامه آماده است؛ «گام بعدی» را بزن تا اولین دستور اجرا شود.", "EIP به اولین دستور (0x00401000) اشاره می‌کند.");
    }
    function currentEip() {
      if (state.halted) return "0x00401020";
      return PROG[state.pc].addr;
    }
    function render(explainText, outText) {
      var eip = currentEip();
      REGS.forEach(function (r) {
        var cell = $('[data-reg="' + r + '"]', regGrid);
        if (!cell) return;
        var b = $("b", cell);
        if (r === "EIP") b.textContent = eip;
        else if (r === "ZF") b.textContent = String(state.zf);
        else b.textContent = hex8(state.regs[r]);
        cell.classList.toggle("changed", state.changed.indexOf(r) !== -1);
        cell.classList.toggle("hot", r === "EIP");
      });
      if (statusEl) statusEl.innerHTML = "EIP: <b>" + eip + "</b>";
      if (out) out.textContent = outText || "";
      if (explainEl) explainEl.textContent = explainText || "";
      if (stackEl) {
        if (!state.stack.length) {
          stackEl.textContent = "STACK  [empty]   ESP=" + hex8(state.regs.ESP);
        } else {
          var lines = [];
          for (var k = state.stack.length - 1; k >= 0; k--) {
            var addr = (state.regs.ESP + (state.stack.length - 1 - k) * 4) >>> 0;
            lines.push(hex8(addr) + "  " + hex8(state.stack[k]) + (k === state.stack.length - 1 ? "   <- ESP (top)" : ""));
          }
          stackEl.textContent = lines.join("\n");
        }
      }
    }
    function paint() {
      regGrid.innerHTML = REGS.map(function (r) {
        return '<div class="reg-cell" data-reg="' + r + '"><span>' + r + '</span><b>—</b></div>';
      }).join("");
    }
    function step() {
      if (state.halted) {
        if (explainEl) explainEl.textContent = "برنامه به پایان رسیده است؛ برای اجرای دوباره «شروع از نو» را بزن.";
        return;
      }
      var ins = PROG[state.pc];
      var before = { EAX: state.regs.EAX, EBX: state.regs.EBX, ECX: state.regs.ECX, EDX: state.regs.EDX,
        ESI: state.regs.ESI, EDI: state.regs.EDI, EBP: state.regs.EBP, ESP: state.regs.ESP, ZF: state.zf };
      var nextPc = state.pc + 1;
      switch (ins.op) {
        case "mov": state.regs[ins.reg] = ins.val >>> 0; break;
        case "add": state.regs.EAX = (state.regs.EAX + state.regs.EBX) >>> 0; state.zf = state.regs.EAX === 0 ? 1 : 0; break;
        case "cmp": state.zf = (state.regs.EAX === ins.val) ? 1 : 0; break;
        case "jne": if (!state.zf) nextPc = (ADDR[ins.target] !== undefined ? ADDR[ins.target] : nextPc); break;
        case "jmp": nextPc = (ADDR[ins.target] !== undefined ? ADDR[ins.target] : nextPc); break;
        case "push": state.regs.ESP = (state.regs.ESP - 4) >>> 0; state.stack.push(state.regs[ins.reg]); break;
        case "pop": state.regs[ins.reg] = state.stack.length ? state.stack.pop() : 0; state.regs.ESP = (state.regs.ESP + 4) >>> 0; break;
        case "nop": default: break;
      }
      state.executed = ins;
      state.changed = [];
      ["EAX", "EBX", "ECX", "EDX", "ESI", "EDI", "EBP", "ESP"].forEach(function (r) {
        if (before[r] !== state.regs[r]) state.changed.push(r);
      });
      if (before.ZF !== state.zf) state.changed.push("ZF");
      if (nextPc >= PROG.length) {
        state.halted = true;
      } else {
        state.pc = nextPc;
      }
      var lines = [];
      lines.push("EXECUTED  " + ins.addr + "   " + ins.asm);
      if (state.halted) {
        lines.push("NEXT      — end of program");
      } else {
        lines.push("NEXT      " + PROG[state.pc].addr + "   " + PROG[state.pc].asm);
      }
      lines.push("EAX=" + hex8(state.regs.EAX) + "  EBX=" + hex8(state.regs.EBX) + "  ECX=" + hex8(state.regs.ECX) + "  EDX=" + hex8(state.regs.EDX) + "  ZF=" + state.zf);
      var ex = ins.explain;
      if (state.halted) ex += " — پایان: ECX=" + state.regs.ECX + " (0x" + state.regs.ECX.toString(16).toUpperCase() + ").";
      render(ex, lines.join("\n"));
    }
    paint();
    init();
    stepBtn.addEventListener("click", step);
    if (resetBtn) resetBtn.addEventListener("click", function () { paint(); init(); });
  })();

  /* 3. encoding lab: XOR / ROT / Base64 */
  (function () {
    var root = $('[data-widget="lab-encoding"]');
    if (!root) return;
    var mode = $("[data-enc-mode]", root);
    var key = $("[data-enc-key]", root);
    var input = $("[data-enc-input]", root);
    var run = $("[data-enc-run]", root);
    var out = $("[data-enc-out]", root);
    var chips = $("[data-enc-bytes]", root);
    var msg = $("[data-enc-msg]", root);
    if (!mode || !key || !input || !run || !out) return;
    var SAMPLES = {
      xor: { key: "0x12", input: "5F 48 42 12 10 12 12 12" },
      rot: { key: "13", input: "55 72 79 79 62 2C 20 50 4D 41 21" },
      b64: { key: "", input: "UE1BIGxhYjogZGVjb2RlZCE=" }
    };
    function rotByte(b, n) {
      if (b >= 65 && b <= 90) return 65 + ((b - 65 + n) % 26);
      if (b >= 97 && b <= 122) return 97 + ((b - 97 + n) % 26);
      return b;
    }
    mode.addEventListener("change", function () {
      var s = SAMPLES[mode.value] || SAMPLES.xor;
      key.value = s.key;
      key.disabled = mode.value === "b64";
      input.value = s.input;
      run.click();
    });
    key.disabled = mode.value === "b64";
    run.addEventListener("click", function () {
      var m = mode.value;
      var tone = "";
      var lines = [];
      var bytes = [];
      var hits = {};
      if (m === "b64") {
        var clean = String(input.value || "").replace(/\s+/g, "");
        try {
          if (!clean) throw new Error("empty");
          if (!/^[A-Za-z0-9+/=_-]+$/.test(clean)) throw new Error("charset");
          var bin = atob(clean.replace(/-/g, "+").replace(/_/g, "/"));
          for (var i = 0; i < bin.length; i++) bytes.push(bin.charCodeAt(i) & 0xFF);
          var txt = "";
          try { txt = new TextDecoder("utf-8").decode(new Uint8Array(bytes)); } catch (e2) { txt = bin; }
          lines.push("MODE: Base64 decode");
          lines.push("IN : " + clean.slice(0, 80));
          lines.push("HEX: " + bytesToHex(bytes));
          lines.push("TXT: " + txt.replace(/\n/g, "\\n"));
          setOut(out, lines.join("\n"), "ok");
          if (msg) msg.textContent = "✓ Base64 با موفقیت برگشت؛ به یاد داشته باش که این کدگذاری است، نه رمزنگاری.";
        } catch (err) {
          setOut(out, "MODE: Base64 decode\nورودی یک رشتهٔ Base64 معتبر نیست.", "bad");
          if (msg) msg.textContent = "رشتهٔ Base64 باید فقط از حروف لاتین، اعداد و + / = تشکیل شود.";
        }
        renderByteChips(chips, bytes, hits, 96);
        return;
      }
      var inBytes = parseHexBytes(input.value);
      if (inBytes === null || !inBytes.length) {
        setOut(out, "ورودی هگز نامعتبر است. بایت‌ها را به شکل 5F 48 42 یا 5F4842 بنویس.", "bad");
        if (msg) msg.textContent = "هر بایت باید دو رقم هگز باشد؛ فاصله‌ها و 0x اختیاری‌اند.";
        renderByteChips(chips, [], hits, 96);
        return;
      }
      var k = parseKey(key.value);
      if (isNaN(k)) {
        setOut(out, "کلید نامعتبر است. مثلاً 0x12 یا 18 یا 13 را امتحان کن.", "bad");
        if (msg) msg.textContent = "کلید XOR می‌تواند هگز (0x12)، ده‌دهی (18) یا یک نویسه باشد.";
        renderByteChips(chips, [], hits, 96);
        return;
      }
      if (m === "xor") {
        var kb = k & 0xFF;
        bytes = inBytes.map(function (b) { return b ^ kb; });
        lines.push("MODE: XOR single-byte   KEY: 0x" + ("0" + kb.toString(16).toUpperCase()).slice(-2) + " (" + kb + ")");
      } else {
        var n = ((k % 26) + 26) % 26;
        bytes = inBytes.map(function (b) { return rotByte(b, n); });
        lines.push("MODE: ROT" + n + "   (ROT" + (26 - n) + " برمی‌گرداند)");
      }
      lines.push("IN : " + bytesToHex(inBytes));
      lines.push("OUT: " + bytesToHex(bytes));
      lines.push("TXT: " + bytesToAscii(bytes));
      if (bytes[0] === 0x4D && bytes[1] === 0x5A) {
        hits[0] = true; hits[1] = true;
        tone = "ok";
        if (msg) msg.textContent = "✓ سرآیند MZ پیدا شد — این خروجی می‌تواند آغاز یک فایل PE رمزگشایی‌شده باشد!";
      } else if (bytesToAscii(bytes).replace(/\./g, "").length / Math.max(bytes.length, 1) > 0.75) {
        tone = "ok";
        if (msg) msg.textContent = "خروجی عمدتاً متن خوانا است.";
      } else {
        tone = m === "xor" ? "warn" : "";
        if (msg) msg.textContent = "خروجی کاملاً خوانا نیست؛ کلید یا حالت را عوض کن و دوباره امتحان کن.";
      }
      setOut(out, lines.join("\n"), tone);
      renderByteChips(chips, bytes, hits, 96);
    });
    run.click();
  })();

  /* 4. behavior timeline */
  (function () {
    var root = $('[data-widget="lab-behavior"]');
    if (!root) return;
    var list = $("[data-beh-list]", root);
    var stats = $("[data-beh-stats]", root);
    var catBoxes = $all("[data-beh-cat]", root);
    var suspBox = $("[data-beh-susp]", root);
    if (!list) return;
    var CAT_LABEL = { proc: "PROC", file: "FILE", reg: "REG", net: "NET", anti: "ANTI" };
    var EVENTS = [
      { t: "00:00:01", cat: "proc", api: "CreateProcessA", d: "اجرای cmd.exe /c net user و بررسی کاربران سیستم", s: true },
      { t: "00:00:02", cat: "file", api: "CreateFileA", d: "ساخت فایل C:\\Users\\Public\\svchost32.exe", s: false },
      { t: "00:00:02", cat: "file", api: "CopyFileA", d: "کپی خود نمونه به C:\\Users\\Public\\svchost32.exe", s: true },
      { t: "00:00:03", cat: "reg", api: "RegSetValueExA", d: "افزودن مقدار Updater در HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run", s: true },
      { t: "00:00:05", cat: "anti", api: "IsDebuggerPresent", d: "بررسی دیباگر؛ خروجی 0 (بدون دیباگر)", s: false },
      { t: "00:00:06", cat: "anti", api: "GetTickCount", d: "اختلاف زمان اجرا طبیعی است؛ نشانه‌ای از single-step دیده نشد", s: false },
      { t: "00:00:09", cat: "net", api: "InternetOpenA", d: "آماده‌سازی Winsock با User-Agent جعلی مرورگر", s: false },
      { t: "00:00:10", cat: "net", api: "InternetConnectA", d: "اتصال به gate.example روی پورت 80", s: true },
      { t: "00:00:11", cat: "net", api: "HttpSendRequestA", d: "POST /gate.php با بدنهٔ رمزگذاری‌شده (دادهٔ سیستم قربانی)", s: true },
      { t: "00:00:14", cat: "proc", api: "CreateRemoteThread", d: "تزریق کد به فرآیند explorer.exe", s: true },
      { t: "00:00:15", cat: "file", api: "DeleteFileA", d: "حذف فایل موقت خود روی دیسک", s: true },
      { t: "00:00:16", cat: "proc", api: "ExitProcess", d: "پایان اجرای نمونه", s: false }
    ];
    var rows = [];
    EVENTS.forEach(function (ev) {
      var row = document.createElement("div");
      row.className = "trace-row" + (ev.s ? " suspicious" : "");
      row.innerHTML = '<span class="t-time">' + ev.t + '</span>' +
        '<span class="t-cat ' + ev.cat + '">' + (CAT_LABEL[ev.cat] || ev.cat) + '</span>' +
        '<div><div class="t-api">' + ev.api + '</div><div class="t-detail">' + ev.d + '</div></div>';
      list.appendChild(row);
      rows.push({ el: row, data: ev });
    });
    function apply() {
      var on = {};
      catBoxes.forEach(function (c) { if (c.checked) on[c.value] = true; });
      var onlySusp = !!(suspBox && suspBox.checked);
      var visible = 0, suspVisible = 0;
      rows.forEach(function (r) {
        var show = !!on[r.data.cat] && (!onlySusp || r.data.s);
        r.el.classList.toggle("is-hidden", !show);
        if (show) { visible++; if (r.data.s) suspVisible++; }
      });
      if (stats) {
        stats.innerHTML = '<span class="lab-stat">نمایش <b>' + fa(visible) + '</b> از ' + fa(EVENTS.length) + ' رویداد</span>' +
          '<span class="lab-stat">رویدادهای مشکوک: <b>' + fa(suspVisible) + '</b></span>';
      }
    }
    catBoxes.forEach(function (c) { c.addEventListener("change", apply); });
    if (suspBox) suspBox.addEventListener("change", apply);
    apply();
  })();

  /* 5. anti-debugging checks */
  (function () {
    var root = $('[data-widget="lab-antidebug"]');
    if (!root) return;
    var checks = $all("[data-ad-check]", root);
    var bypass = $("[data-ad-bypass]", root);
    var run = $("[data-ad-run]", root);
    var out = $("[data-ad-out]", root);
    var list = $("[data-ad-list]", root);
    if (!out || !run) return;
    var INFO = {
      peb: { name: "PEB.BeingDebugged", view: "مقدار PEB.BeingDebugged برابر 0x01 است." },
      window: { name: "FindWindow / پنجرهٔ دیباگر", view: "پنجره‌ای با عنوان OLLYDBG پیدا شد (hwnd=0x0012A4)." },
      ntglobal: { name: "NtGlobalFlag", view: "مقدار NtGlobalFlag برابر 0x70 است (پرچم‌های heap debugging)." },
      int3: { name: "Int 3 / SEH", view: "دستور Int 3 اجرا شد و استثنا به دیباگر تحویل داده شد." },
      rdtsc: { name: "RDTSC timing", view: "اختلاف زمان اجرا 2,480,000 سیکل بود (بسیار بیشتر از حالت عادی)." }
    };
    run.addEventListener("click", function () {
      var enabled = [];
      checks.forEach(function (c) { if (c.checked) enabled.push(c.value); });
      var lines = [];
      var chips = [];
      if (enabled.length === 0) {
        setOut(out, "نتیجه: هیچ بررسی ضد دیباگی فعال نیست.\nنمونه بدون مانع اجرا شد و محمولهٔ اصلی خود را باز کرد.", "ok");
      } else if (bypass && bypass.checked) {
        lines.push("نتیجه: بررسی‌های ضد دیباگ پچ شدند و بی‌اثر شدند.");
        lines.push("نمونه با وجود فعال‌بودن " + enabled.length + " بررسی، به اجرای عادی ادامه داد.");
        lines.push("در عمل: شرط پرش پس از هر بررسی معکوس/حذف می‌شود یا مقدار برگشتی طوری تغییر می‌کند که «بدون دیباگر» گزارش شود.");
        setOut(out, lines.join("\n"), "ok");
      } else {
        lines.push("! دیباگر شناسایی شد — نمونه اجرا را متوقف کرد و محمولهٔ اصلی را باز نکرد.");
        lines.push("بررسی‌های فعال: " + enabled.length);
        enabled.forEach(function (k, i) { lines.push((i + 1) + ". " + INFO[k].name + " → " + INFO[k].view); });
        lines.push("راهکار تحلیلگر: این بررسی‌ها را پیدا کن، شرط‌ها را پچ کن یا دیباگر را پنهان کن (مثلاً با نقطهٔ توقف سخت‌افزاری و تغییر PEB).");
        setOut(out, lines.join("\n"), "bad");
      }
      checks.forEach(function (c) {
        var k = c.value;
        var chip = '<span class="lab-stat">' + INFO[k].name + ': <b>';
        if (!c.checked) chip += 'خاموش</b></span>';
        else if (bypass && bypass.checked) chip += 'پچ‌شده</b></span>';
        else chip += 'شناسایی شد</b></span>';
        chips.push(chip);
      });
      if (list) list.innerHTML = chips.join("");
    });
    run.click();
  })();

  /* 6. shellcode decoder + pattern hints */
  (function () {
    var root = $('[data-widget="lab-shellcode"]');
    if (!root) return;
    var input = $("[data-sc-input]", root);
    var keyIn = $("[data-sc-key]", root);
    var run = $("[data-sc-run]", root);
    var out = $("[data-sc-out]", root);
    var chips = $("[data-sc-bytes]", root);
    var stats = $("[data-sc-stats]", root);
    var patternsEl = $("[data-sc-patterns]", root);
    if (!input || !run || !out) return;
    var REGS = ["EAX", "ECX", "EDX", "EBX", "ESP", "EBP", "ESI", "EDI"];
    function analyze(bytes) {
      var hits = [], i = 0;
      while (i < bytes.length) {
        if (bytes[i] === 0x90) {
          var j = i;
          while (j < bytes.length && bytes[j] === 0x90) j++;
          if (j - i >= 2) {
            hits.push({ off: i, len: j - i, type: "NOP", cls: "file", label: "NOP sled (" + (j - i) + " بایت) — بزرگ‌کردن محدودهٔ فرود اجرا" });
            i = j; continue;
          }
        }
        if (i + 6 <= bytes.length && bytes[i] === 0xE8 && bytes[i + 1] === 0 && bytes[i + 2] === 0 && bytes[i + 3] === 0 && bytes[i + 4] === 0 && bytes[i + 5] >= 0x58 && bytes[i + 5] <= 0x5F) {
          var rn = REGS[bytes[i + 5] - 0x58];
          hits.push({ off: i, len: 6, type: "GETPC", cls: "proc", label: "call $+5 ; pop " + rn + " — یافتن آدرس فعلی اجرا (GetPC)" });
          i += 6; continue;
        }
        if (i + 2 <= bytes.length && (bytes[i] === 0x31 || bytes[i] === 0x33) && (bytes[i + 1] === 0xC0 || bytes[i + 1] === 0xC9 || bytes[i + 1] === 0xD2)) {
          var r2 = bytes[i + 1] === 0xC0 ? "EAX" : (bytes[i + 1] === 0xC9 ? "ECX" : "EDX");
          hits.push({ off: i, len: 2, type: "XOR", cls: "anti", label: "xor " + r2 + ", " + r2 + " — صفرکردن رجیستر (مثلاً قبل از push/ساخت رشته)" });
          i += 2; continue;
        }
        if (bytes[i] === 0x68 && i + 5 <= bytes.length) {
          var imm = (bytes[i + 1] | (bytes[i + 2] << 8) | (bytes[i + 3] << 16) | (bytes[i + 4] << 24)) >>> 0;
          hits.push({ off: i, len: 5, type: "PUSH", cls: "reg", label: "push 0x" + ("00000000" + imm.toString(16).toUpperCase()).slice(-8) + " — قراردادن یک مقدار/رشته روی پشته" });
          i += 5; continue;
        }
        if (bytes[i] >= 0x50 && bytes[i] <= 0x57) {
          hits.push({ off: i, len: 1, type: "PUSH", cls: "reg", label: "push " + REGS[bytes[i] - 0x50] });
          i++; continue;
        }
        if (i + 2 <= bytes.length && bytes[i] === 0xFF && bytes[i + 1] >= 0xD0 && bytes[i + 1] <= 0xD7) {
          hits.push({ off: i, len: 2, type: "CALL", cls: "net", label: "call " + REGS[bytes[i + 1] - 0xD0] + " — فراخوانی غیرمستقیم (احتمالاً محمولهٔ بعدی)" });
          i += 2; continue;
        }
        if (bytes[i] === 0xC3) {
          hits.push({ off: i, len: 1, type: "RET", cls: "proc", label: "ret — بازگشت از شل‌کد" });
          i++; continue;
        }
        i++;
      }
      return hits;
    }
    run.addEventListener("click", function () {
      var enc = parseHexBytes(input.value);
      if (enc === null || !enc.length) {
        setOut(out, "ورودی هگز نامعتبر است؛ بایت‌ها را به شکل 82 82 FA ... بنویس.", "bad");
        renderByteChips(chips, [], {}, 128);
        if (stats) stats.innerHTML = "";
        if (patternsEl) patternsEl.innerHTML = "";
        return;
      }
      var k = parseKey(keyIn ? keyIn.value : "0");
      if (isNaN(k)) {
        setOut(out, "کلید XOR نامعتبر است؛ مثلاً 0x12 را امتحان کن.", "bad");
        return;
      }
      var kb = k & 0xFF;
      var bytes = enc.map(function (b) { return b ^ kb; });
      var hits = analyze(bytes);
      var lines = [];
      lines.push("KEY: 0x" + ("0" + kb.toString(16).toUpperCase()).slice(-2));
      lines.push("HEX: " + bytesToHex(bytes));
      lines.push("TXT: " + bytesToAscii(bytes));
      lines.push("PATTERNS: " + hits.length);
      setOut(out, lines.join("\n"), hits.length ? "ok" : "warn");
      var hitBytes = {};
      hits.forEach(function (h) { for (var x = 0; x < h.len; x++) hitBytes[h.off + x] = true; });
      renderByteChips(chips, bytes, hitBytes, 128);
      var nopBytes = 0;
      hits.forEach(function (h) { if (h.type === "NOP") nopBytes += h.len; });
      if (stats) {
        stats.innerHTML = '<span class="lab-stat">طول: <b>' + bytes.length + '</b> بایت</span>' +
          '<span class="lab-stat">الگوها: <b>' + hits.length + '</b></span>' +
          '<span class="lab-stat">NOP: <b>' + nopBytes + '</b> بایت</span>' +
          '<span class="lab-stat">وضعیت: <b>' + (hits.length ? "قابل تحلیل" : "الگوی آشنا یافت نشد") + '</b></span>';
      }
      if (patternsEl) {
        patternsEl.innerHTML = "";
        hits.forEach(function (h) {
          var row = document.createElement("div");
          row.className = "trace-row";
          row.innerHTML = '<span class="t-time">0x' + ("00" + h.off.toString(16).toUpperCase()).slice(-2) + '</span>' +
            '<span class="t-cat ' + h.cls + '">' + h.type + '</span>' +
            '<div><div class="t-api">' + h.label + '</div></div>';
          patternsEl.appendChild(row);
        });
        if (!hits.length) {
          var none = document.createElement("div");
          none.className = "trace-row";
          none.innerHTML = '<span class="t-time">—</span><span class="t-cat anti">—</span><div><div class="t-detail">الگوی شناخته‌شده‌ای پیدا نشد؛ شاید کلید اشتباه است یا دادهٔ رمزگذاری‌شده کد نیست.</div></div>';
          patternsEl.appendChild(none);
        }
      }
    });
    run.click();
  })();
})();
