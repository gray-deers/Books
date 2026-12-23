/* gray-deer — homepage interactions (no dependencies, fully offline) */
(function () {
  "use strict";

  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- Header state + active section in menu ---------- */
  var header = document.getElementById("siteHeader");
  var nav = document.getElementById("mainNav");
  var navToggle = document.getElementById("navToggle");
  var navLinks = nav ? Array.prototype.slice.call(nav.querySelectorAll('a[href^="#"]')) : [];
  var sections = ["home", "books", "about"]
    .map(function (id) { return document.getElementById(id); })
    .filter(Boolean);

  function setActive(id) {
    navLinks.forEach(function (link) {
      var on = link.getAttribute("href") === "#" + id;
      link.classList.toggle("active", on);
      if (on) link.setAttribute("aria-current", "true");
      else link.removeAttribute("aria-current");
    });
  }

  var ticking = false;
  function onScroll() {
    if (ticking) return;
    ticking = true;
    window.requestAnimationFrame(function () {
      ticking = false;
      if (header) header.classList.toggle("scrolled", window.scrollY > 12);
      var pos = window.scrollY + 170;
      var current = "home";
      for (var i = 0; i < sections.length; i++) {
        if (sections[i].offsetTop <= pos) current = sections[i].id;
      }
      if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4) {
        current = sections.length ? sections[sections.length - 1].id : current;
      }
      setActive(current);
    });
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* ---------- Mobile menu ---------- */
  function closeMenu() {
    if (!nav || !navToggle) return;
    nav.classList.remove("open");
    navToggle.setAttribute("aria-expanded", "false");
  }
  if (nav && navToggle) {
    navToggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      navToggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
    nav.addEventListener("click", function (e) {
      if (e.target.closest("a")) closeMenu();
    });
    document.addEventListener("click", function (e) {
      if (!nav.classList.contains("open")) return;
      if (!nav.contains(e.target) && !navToggle.contains(e.target)) closeMenu();
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("open")) {
        closeMenu();
        navToggle.focus();
      }
    });
    window.addEventListener("resize", function () {
      if (window.innerWidth > 900) closeMenu();
    });
  }

  /* ---------- Reveal on scroll ---------- */
  var revealEls = Array.prototype.slice.call(document.querySelectorAll(".reveal"));
  function showAll() {
    revealEls.forEach(function (el) { el.classList.add("in"); });
  }
  if (!("IntersectionObserver" in window) || reduceMotion) {
    showAll();
  } else {
    // Make sure anything already on screen is visible right away.
    revealEls.forEach(function (el) {
      var r = el.getBoundingClientRect();
      if (r.top < window.innerHeight * 0.95 && r.bottom > 0) el.classList.add("in");
    });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("in");
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.1, rootMargin: "0px 0px -36px 0px" });
    revealEls.forEach(function (el) {
      if (!el.classList.contains("in")) io.observe(el);
    });
  }

  /* ---------- Subtle 3D tilt ---------- */
  var finePointer = window.matchMedia && window.matchMedia("(hover: hover) and (pointer: fine)").matches;
  if (!reduceMotion && finePointer) {
    Array.prototype.forEach.call(document.querySelectorAll(".tilt"), function (card) {
      var raf = 0;
      var lastEvent = null;
      function apply() {
        raf = 0;
        if (!lastEvent) return;
        var r = card.getBoundingClientRect();
        var x = (lastEvent.clientX - r.left) / r.width - 0.5;
        var y = (lastEvent.clientY - r.top) / r.height - 0.5;
        var max = 5;
        card.style.setProperty("--ry", (x * max * 2).toFixed(2) + "deg");
        card.style.setProperty("--rx", (-y * max * 2).toFixed(2) + "deg");
      }
      card.addEventListener("pointermove", function (e) {
        if (e.pointerType === "touch") return;
        lastEvent = e;
        if (!raf) raf = window.requestAnimationFrame(apply);
      });
      card.addEventListener("pointerleave", function () {
        lastEvent = null;
        card.style.setProperty("--ry", "0deg");
        card.style.setProperty("--rx", "0deg");
      });
    });
  }

  /* ---------- Ambient particle field ---------- */
  var canvas = document.getElementById("bgCanvas");
  if (canvas && canvas.getContext && !reduceMotion) {
    var ctx = canvas.getContext("2d");
    var particles = [];
    var width = 0, height = 0, dpr = 1;
    var palette = [
      "200, 255, 77",
      "89, 225, 255",
      "89, 225, 255",
      "255, 79, 154",
      "220, 235, 255"
    ];
    var pointer = { x: -9999, y: -9999 };

    function resize() {
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      width = window.innerWidth;
      height = window.innerHeight;
      canvas.width = Math.floor(width * dpr);
      canvas.height = Math.floor(height * dpr);
      canvas.style.width = width + "px";
      canvas.style.height = height + "px";
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

      var target = Math.round(Math.min(78, Math.max(34, (width * height) / 24000)));
      while (particles.length < target) particles.push(makeParticle());
      if (particles.length > target) particles.length = target;
    }

    function makeParticle() {
      return {
        x: Math.random() * width,
        y: Math.random() * height,
        vx: (Math.random() - 0.5) * 0.28,
        vy: (Math.random() - 0.5) * 0.28,
        r: 0.8 + Math.random() * 1.8,
        a: 0.25 + Math.random() * 0.55,
        c: palette[Math.floor(Math.random() * palette.length)]
      };
    }

    function draw() {
      ctx.clearRect(0, 0, width, height);
      var linkDist = width < 700 ? 95 : 135;
      for (var i = 0; i < particles.length; i++) {
        var p = particles[i];
        p.x += p.vx;
        p.y += p.vy;
        if (p.x < -12) p.x = width + 12;
        if (p.x > width + 12) p.x = -12;
        if (p.y < -12) p.y = height + 12;
        if (p.y > height + 12) p.y = -12;

        // gentle attraction towards the pointer
        var dxm = pointer.x - p.x;
        var dym = pointer.y - p.y;
        var dm2 = dxm * dxm + dym * dym;
        if (dm2 > 1 && dm2 < 30000) {
          p.x += dxm * 0.0009;
          p.y += dym * 0.0009;
        }

        for (var j = i + 1; j < particles.length; j++) {
          var q = particles[j];
          var dx = p.x - q.x;
          var dy = p.y - q.y;
          var d2 = dx * dx + dy * dy;
          if (d2 < linkDist * linkDist) {
            var alpha = (1 - Math.sqrt(d2) / linkDist) * 0.13;
            ctx.strokeStyle = "rgba(120, 190, 235, " + alpha.toFixed(3) + ")";
            ctx.lineWidth = 1;
            ctx.beginPath();
            ctx.moveTo(p.x, p.y);
            ctx.lineTo(q.x, q.y);
            ctx.stroke();
          }
        }

        ctx.fillStyle = "rgba(" + p.c + ", " + p.a.toFixed(2) + ")";
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.fill();
      }
      window.requestAnimationFrame(draw);
    }

    window.addEventListener("pointermove", function (e) {
      if (e.pointerType === "touch") return;
      pointer.x = e.clientX;
      pointer.y = e.clientY;
    }, { passive: true });
    window.addEventListener("pointerleave", function () {
      pointer.x = -9999;
      pointer.y = -9999;
    });
    window.addEventListener("resize", resize);
    resize();
    draw();
  }
})();
