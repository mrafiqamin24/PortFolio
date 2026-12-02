/* Portofolio Muhammad Rafiq Amin: menu HP, deret proyek, tab cara kerja, saringan proyek. */
(function () {
  "use strict";

  var doc = document;
  var all = function (sel, root) { return Array.prototype.slice.call((root || doc).querySelectorAll(sel)); };

  var moving = !window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  var year = doc.getElementById("year");
  if (year) year.textContent = String(new Date().getFullYear());

  /* Kepala halaman dan menu HP */
  var bar = doc.getElementById("topbar");
  var toggle = doc.querySelector(".nav-toggle");
  if (bar) {
    var onScroll = function () { bar.classList.toggle("scrolled", window.scrollY > 4); };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }
  if (bar && toggle) {
    var setOpen = function (open) {
      bar.classList.toggle("open", open);
      toggle.setAttribute("aria-expanded", String(open));
      toggle.setAttribute("aria-label", open ? "Tutup menu" : "Buka menu");
    };
    toggle.addEventListener("click", function () { setOpen(!bar.classList.contains("open")); });
    doc.addEventListener("keydown", function (e) { if (e.key === "Escape") setOpen(false); });
    doc.addEventListener("click", function (e) { if (!bar.contains(e.target)) setOpen(false); });
  }

  /* Deret proyek: tombol geser kiri dan kanan */
  var rail = doc.querySelector(".rail");
  if (rail) {
    var prev = doc.querySelector("[data-rail='prev']");
    var next = doc.querySelector("[data-rail='next']");
    var step = function () { return rail.firstElementChild.getBoundingClientRect().width + 14; };
    var sync = function () {
      prev.disabled = rail.scrollLeft < 8;
      next.disabled = rail.scrollLeft > rail.scrollWidth - rail.clientWidth - 8;
    };
    var go = function (dir) { rail.scrollBy({ left: dir * step(), behavior: moving ? "smooth" : "auto" }); };
    prev.addEventListener("click", function () { go(-1); });
    next.addEventListener("click", function () { go(1); });
    rail.addEventListener("scroll", sync, { passive: true });
    window.addEventListener("resize", sync);
    sync();
  }

  /* Angka berhitung naik */
  var countUp = function (el) {
    var goal = Number(el.getAttribute("data-count"));
    var start = performance.now();
    var tick = function (now) {
      var t = Math.min(1, (now - start) / 1300);
      el.textContent = Math.round(goal * (1 - Math.pow(1 - t, 4))).toLocaleString("id-ID");
      if (t < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  };

  /* Tab cara kerja: klik atau tombol panah. Tanpa JavaScript semua panel tampil. */
  var tabs = all(".tabs [role='tab']");
  if (tabs.length) {
    var choose = function (tab, focus) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute("aria-selected", String(on));
        t.tabIndex = on ? 0 : -1;
        doc.getElementById(t.getAttribute("aria-controls")).hidden = !on;
      });
      if (moving) all("[data-count]", doc.getElementById(tab.getAttribute("aria-controls"))).forEach(countUp);
      if (focus) tab.focus();
    };
    /* Tab berganti sendiri tiap 6 detik. Berhenti saat disentuh atau di luar layar. */
    var list = tabs[0].parentNode;
    var section = list.closest("section");
    var hold = section.querySelector(".jeda");
    var timer = 0;
    var manual = false;
    var stop = function () { clearInterval(timer); timer = 0; list.classList.remove("jalan"); };
    var play = function () {
      if (!moving || manual || timer) return;
      list.classList.add("jalan");
      timer = setInterval(function () {
        var now = tabs.findIndex(function (t) { return t.getAttribute("aria-selected") === "true"; });
        choose(tabs[(now + 1) % tabs.length]);
      }, 6000);
    };
    var seen = false;
    var over = false;
    var focused = false;
    var update = function () { if (seen && !over && !focused) play(); else stop(); };
    var take = function (on) {
      manual = on;
      hold.setAttribute("aria-pressed", String(on));
      if (!on) over = focused = false;
      update();
      if (on) stop();
    };
    hold.hidden = !moving;
    hold.addEventListener("click", function () { take(!manual); });
    section.addEventListener("pointerenter", function (e) { over = e.pointerType === "mouse"; update(); });
    section.addEventListener("pointerleave", function () { over = false; update(); });
    section.addEventListener("focusin", function (e) { focused = e.target !== hold; update(); });
    section.addEventListener("focusout", function (e) { focused = section.contains(e.relatedTarget) && e.relatedTarget !== hold; update(); });
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (e) { seen = e[e.length - 1].isIntersecting; update(); }, { threshold: 0.35 }).observe(section);
    }
    tabs.forEach(function (t, i) {
      t.addEventListener("click", function () { take(true); choose(t); });
      t.addEventListener("keydown", function (e) {
        var move = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
        if (!move) return;
        e.preventDefault();
        take(true);
        choose(tabs[(i + move + tabs.length) % tabs.length], true);
      });
    });
    choose(tabs[0]);
  }

  /* Saringan proyek */
  var chips = all(".chip[data-filter]");
  var projects = all(".project[data-status]");
  var empty = doc.querySelector(".empty");
  var applyFilter = function (filter) {
    var shown = 0;
    projects.forEach(function (p) {
      p.hidden = !(filter === "all" || p.getAttribute("data-status") === filter);
      if (!p.hidden) shown += 1;
    });
    if (empty) empty.hidden = shown > 0;
    chips.forEach(function (c) { c.setAttribute("aria-pressed", String(c.getAttribute("data-filter") === filter)); });
  };
  chips.forEach(function (c) {
    c.addEventListener("click", function () {
      var run = function () { applyFilter(c.getAttribute("data-filter")); };
      if (moving && doc.startViewTransition) doc.startViewTransition(run); else run();
    });
  });

  /* Tautan seperti rilis.html#mr-hotel harus tetap sampai walau proyeknya sedang disaring. */
  var revealTarget = function () {
    var id = location.hash.slice(1);
    var target = id && doc.getElementById(id);
    var project = target && target.closest(".project");
    if (project && project.hidden) {
      applyFilter("all");
      target.scrollIntoView();
    }
  };
  window.addEventListener("hashchange", revealTarget);
  revealTarget();

  /* Urutan anak, untuk jeda bertahap */
  all("[data-rv='list'], [data-rv='rail'], [data-rv='mark'], .badges, .sheet-b, .sheet pre").forEach(function (box) {
    Array.prototype.forEach.call(box.children, function (el, n) { el.style.setProperty("--n", n); });
  });

  if (!moving || !("IntersectionObserver" in window)) return;

  /* Muncul saat digulir. Yang sudah terlihat langsung ditandai, jadi tidak berkedip. */
  var targets = all("[data-rv]");
  targets.forEach(function (el) { if (el.getBoundingClientRect().top < window.innerHeight * 0.92) el.classList.add("lihat"); });
  doc.documentElement.classList.add("gerak");
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (!e.isIntersecting) return;
      e.target.classList.add("lihat");
      io.unobserve(e.target);
    });
  }, { rootMargin: "0px 0px -40px 0px" });
  targets.forEach(function (el) { if (!el.classList.contains("lihat")) io.observe(el); });

  /* Kartu bercahaya di bawah kursor */
  if (window.matchMedia("(hover: hover)").matches) {
    all(".four > *, .contact-grid a").forEach(function (el) {
      el.addEventListener("pointermove", function (e) {
        var b = el.getBoundingClientRect();
        el.style.setProperty("--mx", (e.clientX - b.left) + "px");
        el.style.setProperty("--my", (e.clientY - b.top) + "px");
      });
    });
  }
})();
