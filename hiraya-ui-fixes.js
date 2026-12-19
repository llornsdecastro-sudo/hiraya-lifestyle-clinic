/* HIRAYA UI fixes v5 (Dec 2026). Added by hiraya-ui.py. Safe to remove: delete this file and its <script> tag. */
(function () {
  "use strict";
  var CSS = [
    /* 1. carousel arrows hidden on Men's Health and Weight Wellness */
    ".hy-hide{display:none!important}",
    /* 2. "Don't know what to get?" band: keep text and buttons from overlapping */
    ".hy-callband{display:flex!important;flex-wrap:wrap!important;align-items:center!important;column-gap:20px!important;row-gap:14px!important}",
    ".hy-callband>.hy-callband-text{flex:1 1 360px!important;min-width:0!important;max-width:100%!important}",
    ".hy-callband>.hy-callband-text,.hy-callband>.hy-callband-text *{min-width:0!important}",
    ".hy-callband>.hy-callband-text p{white-space:normal!important}",
    ".hy-callband>a{flex:0 0 auto!important;position:static!important;transform:none!important;margin:0!important}",
    ".hy-callband-2>.hy-callband-text{flex-basis:100%!important}",
    /* 3. homepage menu bar: step down spacing until it fits inside the page */
    "nav.hy-nav-1{column-gap:20px!important;gap:20px!important;min-width:0!important;max-width:100%!important;box-sizing:border-box!important}",
    "nav.hy-nav-1>div{column-gap:24px!important;gap:24px!important}",
    "nav.hy-nav-2>div{column-gap:16px!important;gap:16px!important}",
    "nav.hy-nav-2>div>*{margin-left:0!important;margin-right:0!important}",
    "nav.hy-nav-2>div a{font-size:15px!important;padding-left:6px!important;padding-right:6px!important}",
    "nav.hy-nav-3 a[href^='tel:']{display:none!important}",
    "nav.hy-nav-4>div a{font-size:14px!important;padding-left:4px!important;padding-right:4px!important}",
    "nav.hy-nav-4>a:first-child img{max-height:52px!important;width:auto!important}",
    /* 5. doctor cards without a page link: whole card opens the doctor's page */
    "article.hy-card{position:relative!important;cursor:pointer}",
    "a.hy-card-link{position:absolute!important;inset:0!important;z-index:5!important;border-radius:inherit;background:transparent}",
    "a.hy-card-link:focus-visible{outline:3px solid #427d8f;outline-offset:3px}",
    /* 7. space between the Season's greetings band and "Our Framework" */
    ".hy-xmas{margin-bottom:64px!important}",
    "@media (max-width:767px){.hy-xmas{margin-bottom:36px!important}}"
  ].join("\n");

  var EMAIL = "wellness@hirayalifestyle.com";
  var EMAIL_RE = /[A-Za-z0-9._%+-]+@hirayalifestyle\.(?:com\.ph|com|clinic|ph)\b/gi;
  var BOOK_DR = /^\s*book\s+with\s+dr\b/i;
  var BOOK_LABEL = "Book a Consultation";
  // Quezon City is by appointment only, no walk-ins yet (TAL, Dec 19 2026). Clark is unchanged.
  var QC_RULES = [
    [/Walk-ins welcome by appointment at either clinic\./,
      "Our Quezon City clinic is by appointment only for now, with no walk-ins yet. At Angeles Clark, walk-ins are welcome by appointment."],
    [/Walk in or book ahead at either HIRAYA clinic/,
      "Book ahead at either HIRAYA clinic (Quezon City is by appointment only for now, no walk-ins yet)"],
    [/Mon\u2013Sat, 9 AM \u2013 7 PM \u00b7 Sun by appt/,
      "By appointment only \u00b7 Mon\u2013Sat, 9 AM \u2013 7 PM \u00b7 Sun by appt"],
    [/^(\s*)Drop by, or(\s*)$/, "$1Book a visit, or$2"]
  ];

  var DOCTOR_PAGES = [
    { name: /urcia/i, href: "/dr-clharize-urcia/", label: "Dr. Clharize Anne C. Urcia, MD: read profile" },
    { name: /platon/i, href: "/dr-christian-platon/", label: "Dr. Christian Jason T. Platon, MD: read profile" }
  ];

  var ARROW_PAGES = /(^|\/)(mens-health|weight-wellness)(\.html)?\/?$/i;
  var ARROW_LABEL = /^(next|previous|prev|next slide|previous slide|\u203a|\u2039|>|<|\u2192|\u2190)$/i;
  var NAV_LEVELS = ["hy-nav-1", "hy-nav-2", "hy-nav-3", "hy-nav-4"];

  function addStyle() {
    if (document.getElementById("hy-ui-fixes-css")) return;
    var s = document.createElement("style");
    s.id = "hy-ui-fixes-css";
    s.textContent = CSS;
    (document.head || document.documentElement).appendChild(s);
  }

  function label(el) {
    return (el.getAttribute("aria-label") || el.getAttribute("title") || el.textContent || "").trim();
  }

  function hasSlideDots(el) {
    var bs = el.querySelectorAll("button");
    for (var i = 0; i < bs.length; i++) if (/^slide \d+$/i.test(label(bs[i]))) return true;
    return false;
  }

  // 1. Remove the round Next/Previous arrow on the hero carousel (dots stay).
  function hideArrows() {
    if (!ARROW_PAGES.test(location.pathname)) return;
    var bs = document.querySelectorAll("button:not(.hy-hide)");
    for (var i = 0; i < bs.length; i++) {
      var b = bs[i];
      if (!ARROW_LABEL.test(label(b))) continue;
      var p = b.parentElement;
      for (var d = 0; d < 4 && p; d++, p = p.parentElement) {
        if (hasSlideDots(p)) { b.classList.add("hy-hide"); b.setAttribute("aria-hidden", "true"); b.tabIndex = -1; break; }
      }
    }
  }

  // 2. Remove stray "tton>" text (left over from a broken </button> tag).
  function removeStrayText() {
    if (!document.body) return;
    var w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null);
    var n, hits = [];
    while ((n = w.nextNode())) {
      if (n.nodeValue.indexOf("tton>") === -1) continue;
      var t = n.parentNode && n.parentNode.nodeName;
      if (t === "SCRIPT" || t === "STYLE" || t === "TEXTAREA") continue;
      hits.push(n);
    }
    for (var i = 0; i < hits.length; i++) hits[i].nodeValue = hits[i].nodeValue.replace(/(?:<\/?bu)?tton>/g, "");
  }

  function overlap(a, b) {
    if (!a || !b) return false;
    var r1 = a.getBoundingClientRect(), r2 = b.getBoundingClientRect();
    if (!r1.width || !r2.width) return false;
    return r1.left < r2.right - 2 && r2.left < r1.right - 2 && r1.top < r2.bottom - 2 && r2.top < r1.bottom - 2;
  }

  // 3. "Call 0905..." button over the paragraph: make the band wrap instead.
  function fixCallBands() {
    var links = document.querySelectorAll("a[href^='tel:']");
    for (var i = 0; i < links.length; i++) {
      var call = links[i];
      if (!/^\s*call\b/i.test(call.textContent || "")) continue;
      var band = call.parentElement;
      if (!band || !band.querySelector("h2,h3")) continue;
      var text = null, kids = band.children;
      for (var k = 0; k < kids.length; k++) if (kids[k].tagName !== "A" && kids[k].querySelector("h2,h3,p")) { text = kids[k]; break; }
      if (!text) continue;
      band.classList.remove("hy-callband", "hy-callband-2");
      text.classList.remove("hy-callband-text");
      var btns = band.querySelectorAll(":scope > a");
      var para = text.querySelector("p") || text, bad = false;
      for (var j = 0; j < btns.length; j++) if (overlap(para, btns[j]) || overlap(text.querySelector("h2,h3"), btns[j])) bad = true;
      if (!bad) continue;
      band.classList.add("hy-callband");
      text.classList.add("hy-callband-text");
      for (j = 0; j < btns.length; j++) if (overlap(para, btns[j])) { band.classList.add("hy-callband-2"); break; }
    }
  }

  // 4. Menu bar wider than the page: tighten it one step at a time until it fits.
  function navOverflows(nav, book) {
    var vw = document.documentElement.clientWidth;
    var r = book.getBoundingClientRect(), nr = nav.getBoundingClientRect();
    if (!r.width) return false;
    return r.right > vw - 12 || r.right > nr.right + 1 || nav.scrollWidth > nav.clientWidth + 1;
  }
  function fitNav() {
    var navs = document.querySelectorAll("nav");
    for (var i = 0; i < navs.length; i++) {
      var nav = navs[i];
      var book = nav.querySelector("a[href$='#book']");
      if (!book || !nav.querySelector("a[href^='tel:']")) continue;
      for (var k = 0; k < NAV_LEVELS.length; k++) nav.classList.remove(NAV_LEVELS[k]);
      for (k = 0; k < NAV_LEVELS.length && navOverflows(nav, book); k++) nav.classList.add(NAV_LEVELS[k]);
    }
  }

  // 5. Dr. Urcia and Dr. Platon cards: link the whole card to their page, like the others.
  function linkDoctorCards() {
    var hs = document.querySelectorAll("article h3");
    for (var i = 0; i < hs.length; i++) {
      var h = hs[i], t = h.textContent || "";
      for (var k = 0; k < DOCTOR_PAGES.length; k++) {
        var d = DOCTOR_PAGES[k];
        if (!d.name.test(t)) continue;
        var card = h.closest("article");
        if (!card || card.querySelector("a[href]")) break; // already linked (by the export or by us)
        var a = document.createElement("a");
        a.className = "hy-card-link";
        a.href = d.href;
        a.setAttribute("aria-label", d.label);
        card.classList.add("hy-card");
        card.appendChild(a);
        break;
      }
    }
  }

  // 6. One email address everywhere: any other @hirayalifestyle address becomes wellness@.
  function fixEmails() {
    if (!document.body) return;
    function swap(s) { return s.replace(EMAIL_RE, function (m) { return m.toLowerCase() === EMAIL ? m : EMAIL; }); }
    var as = document.querySelectorAll("a[href]");
    for (var i = 0; i < as.length; i++) {
      var h = as[i].getAttribute("href");
      if (!/^\s*mailto:/i.test(h)) continue;
      var nh = swap(h);
      if (nh !== h) as[i].setAttribute("href", nh);
    }
    var w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null);
    var n, hits = [];
    while ((n = w.nextNode())) {
      if (n.nodeValue.toLowerCase().indexOf("@hirayalifestyle") === -1) continue;
      var t = n.parentNode && n.parentNode.nodeName;
      if (t === "SCRIPT" || t === "STYLE") continue;
      hits.push(n);
    }
    for (i = 0; i < hits.length; i++) {
      var v = swap(hits[i].nodeValue);
      if (v !== hits[i].nodeValue) hits[i].nodeValue = v;
    }
    var fs = document.querySelectorAll("input[placeholder*='@hirayalifestyle'], input[value*='@hirayalifestyle']");
    for (i = 0; i < fs.length; i++) {
      var ph = fs[i].getAttribute("placeholder");
      if (ph) fs[i].setAttribute("placeholder", swap(ph));
      if (fs[i].type === "hidden" && fs[i].value) fs[i].value = swap(fs[i].value);
    }
  }

  // 7. Season's greetings band sits right on top of "Our Framework": add space under it.
  function spaceGreeting() {
    var els = document.querySelectorAll("[aria-label]");
    for (var i = 0; i < els.length; i++) {
      if (/christmas greeting|season'?s greeting|holiday greeting/i.test(els[i].getAttribute("aria-label"))) els[i].classList.add("hy-xmas");
    }
  }

  // 8. "Book with Dr. ..." buttons: off the homepage doctor cards; "Book a Consultation" on the doctors' pages.
  function isHome() { return /^\/(index\.html?)?$/i.test(location.pathname); }
  function fixBookButtons() {
    var as = document.querySelectorAll("a");
    for (var i = 0; i < as.length; i++) {
      var a = as[i];
      if (!BOOK_DR.test(a.textContent || "")) continue;
      if (isHome() && a.closest("article")) {
        a.classList.add("hy-hide");
        a.setAttribute("aria-hidden", "true");
        a.tabIndex = -1;
        continue;
      }
      var w = document.createTreeWalker(a, NodeFilter.SHOW_TEXT, null), n, first = true;
      while ((n = w.nextNode())) {
        if (!n.nodeValue.trim()) continue;
        if (first) { n.nodeValue = n.nodeValue.replace(/\S[\s\S]*\S|\S/, BOOK_LABEL); first = false; }
        else n.nodeValue = "";
      }
      if (a.getAttribute("aria-label") && BOOK_DR.test(a.getAttribute("aria-label"))) a.setAttribute("aria-label", BOOK_LABEL);
    }
  }

  // 9. Quezon City: by appointment only.
  function qcAppointmentOnly() {
    if (!document.body) return;
    var w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null), n, hits = [];
    while ((n = w.nextNode())) {
      var v = n.nodeValue;
      if (!/Walk|Sun by appt|Drop by/.test(v) || /By appointment only|by appointment only for now/.test(v)) continue;
      var t = n.parentNode && n.parentNode.nodeName;
      if (t === "SCRIPT" || t === "STYLE" || t === "TEXTAREA") continue;
      hits.push(n);
    }
    for (var i = 0; i < hits.length; i++) {
      var s = hits[i].nodeValue;
      for (var k = 0; k < QC_RULES.length; k++) s = s.replace(QC_RULES[k][0], QC_RULES[k][1]);
      if (s !== hits[i].nodeValue) hits[i].nodeValue = s;
    }
  }

  function run() {
    try { addStyle(); } catch (e) {}
    try { hideArrows(); } catch (e) {}
    try { removeStrayText(); } catch (e) {}
    try { fixCallBands(); } catch (e) {}
    try { fitNav(); } catch (e) {}
    try { linkDoctorCards(); } catch (e) {}
    try { fixEmails(); } catch (e) {}
    try { spaceGreeting(); } catch (e) {}
    try { fixBookButtons(); } catch (e) {}
    try { qcAppointmentOnly(); } catch (e) {}
  }

  var timer = null;
  function later(ms) { clearTimeout(timer); timer = setTimeout(run, ms || 120); }

  run();
  document.addEventListener("DOMContentLoaded", function () { later(0); });
  window.addEventListener("load", function () { later(0); });
  window.addEventListener("resize", function () { later(150); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { later(0); });
  // The page is drawn by script after load, so watch it for the first 15 seconds.
  if (window.MutationObserver) {
    var mo = new MutationObserver(function () { later(200); });
    mo.observe(document.documentElement, { childList: true, subtree: true });
    setTimeout(function () { mo.disconnect(); }, 15000);
  }
})();
