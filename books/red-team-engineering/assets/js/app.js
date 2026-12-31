/* Red Team Engineering — Persian reading interface + offline labs */
(function () {
  "use strict";

  var FA_DIGITS = "۰۱۲۳۴۵۶۷۸۹";
  function fa(n) { return String(n).replace(/\d/g, function (d) { return FA_DIGITS[+d]; }); }
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function $(sel, root) { return (root || document).querySelector(sel); }
  function $all(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  function esc(s) {
    return String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }
  var reduceMotion = !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  var UNITS = ["front", "ch00", "ch01", "ch02", "ch03", "ch04", "ch05", "ch06", "ch07", "ch08",
    "ch09", "ch10", "ch11", "resources", "index"];
  var TOTAL = UNITS.length;

  /* ------------------------------------------------------------------ state */
  var STORE_KEY = "rte-progress-v1";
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
      try { localStorage.setItem("rte-theme", next); } catch (err) { /* ignore */ }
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
    if (u === "resources") return "منابع";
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
      else if (readN >= TOTAL) hint.textContent = "همهٔ ۱۵ واحد را خوانده‌ای! حالا آزمایشگاه‌ها و منابع را مرور کن.";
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
  function addRow(container, cat, catText, detail) {
    if (!container) return;
    var row = document.createElement("div");
    row.className = "trace-row";
    row.innerHTML = '<span class="t-cat ' + esc(cat) + '">' + esc(catText) + '</span>' +
      '<span class="t-detail">' + esc(detail) + '</span>';
    container.appendChild(row);
  }
  function clear(el) { if (el) el.innerHTML = ""; }

  /* ---------------------------------------------------------- lab: phishing */
  (function () {
    var root = $('[data-widget="lab-phish"]');
    if (!root) return;
    var run = $("[data-ph-run]", root);
    var out = $("[data-ph-out]", root);
    var http = $("[data-ph-http]", root);
    run.addEventListener("click", function () {
      var method = $("[data-ph-method]", root).value;
      var action = $("[data-ph-action]", root).value.trim() || "/";
      var user = $("[data-ph-user]", root).value.trim() || "username";
      var pass = $("[data-ph-pass]", root).value.trim() || "password";
      var send = $("[data-ph-send]", root).checked;
      var payload = encodeURIComponent(user) + "=" + encodeURIComponent("S3cret-Demo!") + "&" +
        encodeURIComponent(pass) + "=" + encodeURIComponent("Demo-Pass-1404");
      if (!send) {
        setOut(out, "ارسال به سرور خاموش است: فرم فقط در مرورگر پر می‌شود و هیچ درخواستی ساخته نمی‌شود. برای دیدن درخواست، گزینه را روشن کن.", "warn");
        clear(http);
        return;
      }
      var notes = [];
      var req;
      if (method === "GET") {
        req = "GET " + action + "?" + payload + " HTTP/1.1\nHost: training.example\nAccept: text/html";
        notes.push("در متد GET، نام کاربری و گذرواژه داخل URL قرار می‌گیرند و در تاریخچهٔ مرورگر، لاگ سرور و پراکسی دیده می‌شوند.");
      } else {
        req = "POST " + action + " HTTP/1.1\nHost: training.example\nContent-Type: application/x-www-form-urlencoded\nContent-Length: " + payload.length + "\n\n" + payload;
        notes.push("در متد POST، داده در بدنهٔ درخواست می‌رود؛ اما بدون HTTPS هنوز قابل خواندن است.");
      }
      if (/^https?:\/\//i.test(action)) notes.push("مقصد یک دامنهٔ بیرونی است؛ مرورگر داده را به همان دامنه می‌فرستد.");
      else notes.push("مقصد یک مسیر نسبی روی همان دامنه است؛ در صفحهٔ واقعی همیشه دامنه و مسیر را با هم بررسی کن.");
      notes.push("نام فیلدهای فعلی: " + user + " و " + pass + "؛ سرور مقصد باید دقیقاً همین نام‌ها را بخواند.");
      if (method === "GET") notes.push("برای دادهٔ حساس، GET انتخاب ضعیفی است.");
      http.textContent = req;
      setOut(out, notes.join(" "), method === "GET" ? "warn" : "ok");
    });
  })();

  /* ---------------------------------------------------- lab: auth attacks */
  (function () {
    var root = $('[data-widget="lab-auth"]');
    if (!root) return;
    var run = $("[data-au-run]", root);
    var out = $("[data-au-out]", root);
    var stats = $("[data-au-stats]", root);
    var list = $("[data-au-list]", root);
    var commonPass = "Winter2026!";
    var bruteList = ["password", "123456", "qwerty", "letmein", commonPass, "admin123", "iloveyou", "welcome1"];
    run.addEventListener("click", function () {
      var mode = $("[data-au-mode]", root).value;
      var n = clamp(parseInt($("[data-au-accounts]", root).value, 10) || 1, 1, 12);
      var lock = parseInt($("[data-au-lock]", root).value, 10) || 0;
      clear(stats); clear(list);
      var attempts = 0, success = 0, locked = 0, msgs = [];
      if (mode === "brute") {
        var target = "user1";
        var i;
        for (i = 0; i < bruteList.length; i++) {
          if (lock > 0 && i >= lock) {
            locked++;
            addRow(list, "risk", "قفل", target + " پس از " + lock + " تلاش ناموفق قفل شد؛ حدس‌های بعدی رد می‌شوند.");
            msgs.push("Brute-Force روی " + target + " پس از " + lock + " تلاش به قفل حساب خورد.");
            break;
          }
          attempts++;
          if (bruteList[i] === commonPass) {
            success++;
            addRow(list, "ok", "موفق", target + " در تلاش " + attempts + " با رمز رایج «" + commonPass + "» وارد شد.");
            msgs.push("Brute-Force با " + attempts + " تلاش موفق شد؛ بدون قفل حساب، حمله ارزان‌تر است.");
            break;
          }
          addRow(list, "info", "تلاش", target + " تلاش " + attempts + " با «" + bruteList[i] + "» ناموفق.");
        }
        if (!msgs.length) msgs.push("با " + attempts + " تلاش نتیجه‌ای گرفته نشد.");
      } else {
        for (var j = 0; j < n; j++) {
          var acct = "user" + (j + 1);
          attempts++;
          if (j === 2) {
            success++;
            addRow(list, "ok", "موفق", acct + " با یک تلاش و رمز مشترک «" + commonPass + "» وارد شد.");
          } else {
            addRow(list, "info", "ناموفق", acct + " یک تلاش ناموفق؛ چون فقط یک تلاش بود، قفل حساب فعال نشد.");
          }
        }
        msgs.push("Password Spraying یک رمز رایج را روی " + n + " حساب امتحان کرد: " + success + " ورود موفق، بدون رسیدن به آستانهٔ قفل.");
        if (lock > 0) msgs.push("قفل حساب اینجا فقط با آستانهٔ " + lock + " تلاش ناموفق روی یک حساب فعال می‌شود، نه یک تلاش در هر حساب.");
      }
      var s1 = document.createElement("span"); s1.className = "lab-stat"; s1.innerHTML = "تلاش‌ها: <b>" + fa(attempts) + "</b>";
      var s2 = document.createElement("span"); s2.className = "lab-stat"; s2.innerHTML = "ورود موفق: <b>" + fa(success) + "</b>";
      var s3 = document.createElement("span"); s3.className = "lab-stat"; s3.innerHTML = "قفل‌شده: <b>" + fa(locked) + "</b>";
      stats.appendChild(s1); stats.appendChild(s2); stats.appendChild(s3);
      setOut(out, msgs.join(" "), success > 0 ? "ok" : "warn");
    });
  })();

  /* ------------------------------------------------------- lab: crypto/C2 */
  (function () {
    var root = $('[data-widget="lab-crypto"]');
    if (!root) return;
    var keyEl = $("[data-cr-key]", root), nonceEl = $("[data-cr-nonce]", root);
    var input = $("[data-cr-input]", root), out = $("[data-cr-out]", root), msg = $("[data-cr-msg]", root);
    var beacon = $("[data-cr-beacon]", root), bout = $("[data-cr-bout]", root);

    function hash32(str) {
      var h = 2166136261;
      for (var i = 0; i < str.length; i++) {
        h ^= str.charCodeAt(i);
        h = Math.imul(h, 16777619) >>> 0;
      }
      return h >>> 0;
    }
    function stream(key, nonce, len) {
      var s = hash32(key + "|" + nonce);
      var arr = [];
      for (var i = 0; i < len; i++) {
        s ^= s << 13; s >>>= 0;
        s ^= s >>> 17;
        s ^= s << 5; s >>>= 0;
        arr.push(s & 0xFF);
      }
      return arr;
    }
    function utf8(s) {
      var enc = unescape(encodeURIComponent(s));
      var arr = [];
      for (var i = 0; i < enc.length; i++) arr.push(enc.charCodeAt(i));
      return arr;
    }
    function fromUtf8(bytes) {
      var s = "";
      for (var i = 0; i < bytes.length; i++) s += String.fromCharCode(bytes[i]);
      try { return decodeURIComponent(escape(s)); } catch (e) { return "[دادهٔ غیرمتنی]"; }
    }
    function b64(bytes) {
      var s = "";
      for (var i = 0; i < bytes.length; i++) s += String.fromCharCode(bytes[i]);
      return btoa(s);
    }
    function unb64(str) {
      var s = atob(String(str).trim());
      var arr = [];
      for (var i = 0; i < s.length; i++) arr.push(s.charCodeAt(i));
      return arr;
    }
    function tagBytes(key, nonce) {
      var h = hash32(key + "::" + nonce);
      return [h & 0xFF, (h >>> 8) & 0xFF, (h >>> 16) & 0xFF, (h >>> 24) & 0xFF];
    }
    $("[data-cr-enc]", root).addEventListener("click", function () {
      var key = keyEl.value, nonce = nonceEl.value;
      var data = utf8(input.value);
      var ks = stream(key, nonce, data.length);
      var enc = data.map(function (b, i) { return b ^ ks[i]; });
      var tag = tagBytes(key, nonce);
      out.textContent = b64(tag.concat(enc));
      setOut(msg, "رمزگذاری انجام شد (شبیه‌سازی آموزشی). Base64 فقط نمایش است؛ برای برگرداندن متن، همین کلید و Nonce لازم است.", "ok");
    });
    $("[data-cr-dec]", root).addEventListener("click", function () {
      var key = keyEl.value, nonce = nonceEl.value;
      var raw;
      try { raw = unb64(out.textContent); } catch (e) {
        setOut(msg, "خروجی Base64 معتبر نیست. ابتدا «رمزگذاری» را بزن یا یک خروجی معتبر وارد کن.", "bad");
        return;
      }
      if (raw.length < 5) { setOut(msg, "دادهٔ رمز خیلی کوتاه است.", "bad"); return; }
      var tag = raw.slice(0, 4), data = raw.slice(4);
      var expect = tagBytes(key, nonce);
      for (var i = 0; i < 4; i++) {
        if (tag[i] !== expect[i]) {
          setOut(msg, "رمزگشایی ناموفق: کلید یا Nonce با زمان رمزگذاری یکسان نیست. برچسب صحت داده رد شد.", "bad");
          return;
        }
      }
      var ks = stream(key, nonce, data.length);
      var dec = data.map(function (b, j) { return b ^ ks[j]; });
      input.value = fromUtf8(dec);
      setOut(msg, "رمزگشایی موفق. Nonce تکراری با یک کلید در دنیای واقعی امنیت را می‌شکند؛ هر پیام باید Nonce یکتا داشته باشد.", "ok");
    });
    $("[data-cr-bdec]", root).addEventListener("click", function () {
      try {
        var bytes = unb64(beacon.value);
        var text = fromUtf8(bytes);
        bout.textContent = text;
        setOut(bout, "", "ok");
      } catch (e) {
        bout.textContent = "Base64 نامعتبر است.";
        setOut(bout, "", "bad");
      }
    });
  })();

  /* ---------------------------------------------------------- lab: IaC plan */
  (function () {
    var root = $('[data-widget="lab-iac"]');
    if (!root) return;
    var run = $("[data-iac-run]", root), out = $("[data-iac-out]", root), list = $("[data-iac-list]", root);
    run.addEventListener("click", function () {
      var res = $("[data-iac-resource]", root).value;
      var cidr = $("[data-iac-cidr]", root).value;
      var ports = $all("[data-iac-port]:checked", root).map(function (c) { return c.value; });
      clear(list);
      var risky = cidr === "0.0.0.0/0" && ports.some(function (p) { return p === "22" || p === "3389" || p === "1194"; });
      var openWeb = cidr === "0.0.0.0/0" && ports.some(function (p) { return p === "443" || p === "80"; });
      addRow(list, "add", "plan", "aws_security_group.rte — ingress: " + (ports.length ? ports.join(", ") : "هیچ پورتی") + " از " + cidr);
      if (res === "ec2" || res === "both") {
        addRow(list, "add", "plan", "aws_instance.c2 — t3.micro در us-east-2 با کلید SSH");
        addRow(list, "info", "note", "منبع aws_instance.c2 بعد از plan ساخته می‌شود؛ خروجی public_ip در state ذخیره می‌شود.");
      }
      if (res === "lambda" || res === "both") {
        addRow(list, "add", "plan", "aws_lambda_function.redirector — Python 3.12 با نقش IAM محدود");
        addRow(list, "add", "plan", "aws_apigatewayv2_api.rte — مسیرهای /login و /api/beacon");
      }
      if (risky) addRow(list, "risk", "ریسک", "پورت مدیریتی روی 0.0.0.0/0 باز است؛ این قاعده باید به CIDR امن یا Bastion محدود شود.");
      if (openWeb) addRow(list, "ok", "نکته", "پورت‌های وب روی اینترنت برای صفحهٔ فرود و Callback طبیعی‌اند؛ لاگ و محدودیت نرخ را فراموش نکن.");
      if (cidr !== "0.0.0.0/0") addRow(list, "ok", "امن", "محدودکردن CIDR به " + cidr + " سطح حمله را کم می‌کند.");
      var tone = risky ? "bad" : (ports.length ? "warn" : "ok");
      var count = (res === "both" ? 4 : (res === "ec2" ? 2 : 2));
      setOut(out, "Plan: " + fa(count) + " منبع برای ساخت، ۰ تغییر، ۰ حذف. " +
        (risky ? "یک یا چند قاعدهٔ پرخطر در Security Group وجود دارد." :
          (ports.length ? "پیکربندی قابل قبول است؛ قبل از apply خروجی plan را بازبینی کن." : "هیچ پورتی انتخاب نشده؛ سرور عملاً از بیرون در دسترس نخواهد بود.")), tone);
    });
  })();

  /* -------------------------------------------------------- lab: C2 flow */
  (function () {
    var root = $('[data-widget="lab-c2flow"]');
    if (!root) return;
    var run = $("[data-c2-run]", root), out = $("[data-c2-out]", root), steps = $("[data-c2-steps]", root);
    run.addEventListener("click", function () {
      var mode = $("[data-c2-mode]", root).value;
      var inClosed = $("[data-c2-inbound]", root).checked;
      var outOpen = $("[data-c2-outbound]", root).checked;
      clear(steps);
      if (mode === "bind") {
        addRow(steps, "info", "هدف", "Implant روی هدف پورت 4444 را باز می‌کند و منتظر اتصال می‌ماند.");
        addRow(steps, "info", "مسیر", "مهاجم تلاش می‌کند از بیرون به target:4444 وصل شود.");
        if (inClosed) {
          addRow(steps, "bad", "مسدود", "فایروال ورودی هدف اتصال را رد می‌کند؛ Session برقرار نمی‌شود.");
          setOut(out, "نتیجه: Bind Shell شکست خورد. NAT و فایروال ورودی معمولاً مانع اتصال مستقیم به هدف هستند.", "bad");
        } else {
          addRow(steps, "ok", "موفق", "اتصال ورودی پذیرفته شد و Session تعاملی برقرار شد.");
          setOut(out, "نتیجه: Bind Shell برقرار شد. این حالت قابل پیش‌بینی است و به‌راحتی با قاعدهٔ ورودی بسته می‌شود.", "ok");
        }
      } else {
        addRow(steps, "info", "هدف", "Implant روی هدف به listener سرور C2 روی پورت 443 اتصال خروجی می‌گیرد.");
        addRow(steps, "info", "مسیر", "درخواست از داخل شبکه به سمت اینترنت ارسال می‌شود.");
        if (!outOpen) {
          addRow(steps, "bad", "مسدود", "سیاست خروجی شبکه پورت 443 را مسدود می‌کند؛ اتصال برقرار نمی‌شود.");
          setOut(out, "نتیجه: Reverse Shell شکست خورد. خروجی محدود، مانع اصلی C2 است.", "bad");
        } else {
          addRow(steps, "ok", "موفق", "فایروال خروجی به 443 اجازه داد؛ سرور C2 اتصال را پذیرفت و Session Reverse ساخته شد.");
          setOut(out, "نتیجه: Reverse Shell برقرار شد، حتی با فایروال ورودی بسته. ترافیک به HTTPS معمولی شبیه است.", "ok");
        }
      }
    });
  })();

  /* ---------------------------------------------------------- lab: VPN */
  (function () {
    var root = $('[data-widget="lab-vpn"]');
    if (!root) return;
    var run = $("[data-vpn-run]", root), out = $("[data-vpn-out]", root), steps = $("[data-vpn-steps]", root);
    run.addEventListener("click", function () {
      var drop = $("[data-vpn-drop]", root).value;
      var server = $("[data-vpn-server]", root).value;
      var egress = $("[data-vpn-egress]", root).checked;
      clear(steps);
      addRow(steps, "info", "Dropbox", drop === "internal" ? "دستگاه داخل شبکهٔ داخلی مشتری قرار دارد." :
        (drop === "dmz" ? "دستگاه در DMZ قرار دارد؛ به بخش‌هایی از شبکهٔ داخلی دسترسی محدود دارد." :
          "دستگاه بیرون از شبکهٔ مشتری است و مسیری به شبکهٔ داخلی ندارد."));
      addRow(steps, "info", "VPN", server === "none" ? "هیچ سرور VPNی وجود ندارد." :
        ("کلاینت VPN به " + (server === "vpn" ? "vpn-gateway" : "c2-server") + " درخواست تونل می‌دهد."));
      if (server === "none" || drop === "external") {
        addRow(steps, "bad", "شکست", server === "none" ? "بدون سرور VPN تونلی ساخته نمی‌شود." : "دستگاه بیرون از شبکه هیچ مسیر داخلی برای پیوت ندارد.");
        setOut(out, "نتیجه: تونل معکوس VPN برقرار نشد. Dropbox باید داخل شبکه یا DMZ باشد و سرور VPN در دسترس باشد.", "bad");
        return;
      }
      if (!egress) {
        addRow(steps, "bad", "شکست", "خروجی پورت 1194 بسته است؛ درخواست تونل از شبکه خارج نمی‌شود.");
        setOut(out, "نتیجه: بدون خروجی مجاز برای پورت VPN، تونل معکوس برقرار نمی‌شود.", "bad");
        return;
      }
      addRow(steps, "ok", "تونل", "دستگاه داخل شبکه اتصال خروجی UDP/1194 به سرور VPN برقرار کرد.");
      addRow(steps, "ok", "پیوت", "اپراتور از آدرس تونل به شبکهٔ داخلی مسیر پیدا کرد و به هدف رسید.");
      setOut(out, "نتیجه: تونل معکوس VPN برقرار شد. دستگاه داخلی به بیرون وصل شد و اپراتور از مسیر تونل وارد شبکهٔ داخلی شد.", "ok");
    });
  })();

  /* ---------------------------------------------------------- lab: Salt */
  (function () {
    var root = $('[data-widget="lab-salt"]');
    if (!root) return;
    var run = $("[data-salt-run]", root), reset = $("[data-salt-reset]", root);
    var out = $("[data-salt-out]", root), list = $("[data-salt-list]", root), yaml = $("[data-salt-yaml]", root);
    var stateSel = $("[data-salt-state]", root), drift = $("[data-salt-drift]", root);
    var applied = {};
    var YAML = {
      pkg: "install_agent:\n  pkg.installed:\n    - name: rte-agent",
      service: "agent_service:\n  service.running:\n    - name: rte-agent\n    - enable: True",
      config: "agent_conf:\n  file.managed:\n    - name: /etc/rte/agent.conf\n    - source: salt://rte/agent.conf\n    - mode: '0644'"
    };
    var LABELS = { pkg: "نصب بستهٔ rte-agent", service: "روشن‌بودن سرویس rte-agent", config: "فایل /etc/rte/agent.conf" };
    function updateYaml() { yaml.textContent = YAML[stateSel.value]; }
    stateSel.addEventListener("change", updateYaml);
    updateYaml();
    run.addEventListener("click", function () {
      var st = stateSel.value;
      var minions = $all("[data-salt-minion]:checked", root).map(function (c) { return c.value; });
      clear(list);
      if (!minions.length) {
        setOut(out, "هیچ Minionی انتخاب نشده؛ حداقل یک میزبان را انتخاب کن.", "warn");
        return;
      }
      var changed = 0, unchanged = 0;
      var wasDrift = drift.checked;
      minions.forEach(function (m) {
        var key = st + "|" + m;
        if (!applied[key] || wasDrift) {
          changed++;
          applied[key] = true;
          addRow(list, "ok", "changed", m + ": " + LABELS[st] + " اعمال شد" + (wasDrift && applied[key] ? " (اصلاح انحراف)" : "") + ".");
        } else {
          unchanged++;
          addRow(list, "info", "unchanged", m + ": از قبل در حالت مطلوب بود؛ State تغییری اعمال نکرد.");
        }
      });
      if (wasDrift) drift.checked = false;
      setOut(out, "Salt State «" + st + "» روی " + minions.length + " Minion اجرا شد: " +
        changed + " تغییر، " + unchanged + " بدون تغییر." +
        (changed === 0 ? " اجرای دوم idempotent است؛ چون وضعیت مطلوب برقرار است، تغییری ایجاد نشد." : ""),
        changed ? "ok" : "info");
    });
    reset.addEventListener("click", function () {
      applied = {};
      drift.checked = false;
      clear(list);
      setOut(out, "وضعیت شبیه‌ساز بازنشانی شد. دوباره «اعمال حالت» را بزن.", "info");
    });
  })();

  /* ------------------------------------------------------ lab: redirector */
  (function () {
    var root = $('[data-widget="lab-redirector"]');
    if (!root) return;
    var run = $("[data-rd-run]", root), out = $("[data-rd-out]", root), steps = $("[data-rd-steps]", root);
    run.addEventListener("click", function () {
      var path = $("[data-rd-path]", root).value;
      var ua = $("[data-rd-ua]", root).value;
      var token = $("[data-rd-token]", root).value.trim();
      var onlyLogin = $("[data-rd-rule]", root).checked;
      clear(steps);
      addRow(steps, "info", "درخواست", "GET " + path + " · User-Agent: " +
        (ua === "browser" ? "Chrome/۱۲۴ (مرورگر)" : (ua === "beacon" ? "Go-http-client/1.1" : "curl/8.x")));
      if (onlyLogin && path !== "/login") {
        addRow(steps, "bad", "بلاک", "قاعدهٔ فیلتر فقط /login را مجاز می‌داند؛ درخواست با پاسخ 403 رد شد.");
        setOut(out, "نتیجه: درخواست مسدود شد. تغییردهنده مسیر درخواست‌های غیرمجاز را قبل از رسیدن به C2 حذف می‌کند.", "bad");
        return;
      }
      if (path === "/login") {
        addRow(steps, "warn", "طعمه", "درخواست به صفحهٔ ورود ساختگی (Landing Page) هدایت شد.");
        setOut(out, "نتیجه: مرورگر یک صفحهٔ بی‌خطر می‌بیند. کاربر هدف باید لینک را باز کند، اما تحلیلگر نباید به C2 برسد.", "warn");
        return;
      }
      if (path === "/api/beacon") {
        if (ua === "browser") {
          addRow(steps, "warn", "طعمه", "User-Agent مرورگری است؛ تغییردهنده آن را به صفحهٔ فرود هدایت کرد.");
          setOut(out, "نتیجه: بازدیدکنندهٔ مرورگری طعمه دید. فیلتر User-Agent از لو رفتن سرور C2 جلوگیری می‌کند.", "warn");
        } else if (token === "rte-demo-token") {
          addRow(steps, "ok", "C2", "توکن درست است؛ درخواست به سرور C2 اصلی پروکسی شد (204 No Content).");
          setOut(out, "نتیجه: Beacon به C2 واقعی رسید. توکن و User-Agent هر دو با پروفایل Implant هماهنگ‌اند.", "ok");
        } else {
          addRow(steps, "bad", "بلاک", "توکن نامعتبر است؛ تغییردهنده درخواست را با 403 رد کرد.");
          setOut(out, "نتیجه: درخواست مسدود شد. توکن نامعتبر نشانهٔ تلاش برای شناسایی یا خطای پیکربندی است.", "bad");
        }
        return;
      }
      addRow(steps, "bad", "بلاک", "مسیر " + path + " برای تغییردهنده تعریف نشده است؛ پاسخ 404 برگشت.");
      setOut(out, "نتیجه: مسیر ناشناخته مسدود شد. تغییردهنده فقط مسیرهای مشخص را به C2 یا صفحهٔ طعمه می‌فرستد.", "bad");
    });
  })();
})();
