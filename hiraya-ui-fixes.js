/* HIRAYA UI fixes v2 (Dec 2026). Added by hiraya-ui.py. Safe to remove: delete this file and its <script> tag. */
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
    "a.hy-card-link:focus-visible{outline:3px solid #427d8f;outline-offset:3px}"
  ].join("\n");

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

  function run() {
    try { addStyle(); } catch (e) {}
    try { hideArrows(); } catch (e) {}
    try { removeStrayText(); } catch (e) {}
    try { fixCallBands(); } catch (e) {}
    try { fitNav(); } catch (e) {}
    try { linkDoctorCards(); } catch (e) {}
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
