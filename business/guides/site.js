/* Business pages: header menus, phone menu, "In this guide" highlight, contact sales form. No dependencies. */
(function () {
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* Desktop menus: open on click or hover, close on Escape, outside click or leaving the header. */
  var btns = $$(".sh-nav button.sh-top"), open = null, tClose = 0, shownAt = 0;
  function panelOf(b) { return document.getElementById(b.getAttribute("aria-controls")); }
  function place(b, p) {
    var host = $(".sh-panels").getBoundingClientRect(), r = b.getBoundingClientRect();
    p.style.marginLeft = "0px";
    var w = p.getBoundingClientRect().width || 600;
    var left = Math.max(0, Math.min(r.left - host.left - 24, host.width - w - 28));
    p.style.marginLeft = left + "px";
  }
  function show(b) {
    clearTimeout(tClose);
    if (open === b) return;
    hide();
    var p = panelOf(b); if (!p) return;
    p.hidden = false; b.setAttribute("aria-expanded", "true"); place(b, p); open = b; shownAt = Date.now();
  }
  function hide() {
    if (!open) return;
    var p = panelOf(open); if (p) p.hidden = true;
    open.setAttribute("aria-expanded", "false"); open = null;
  }
  btns.forEach(function (b) {
    b.addEventListener("click", function () { if (open === b && Date.now() - shownAt > 400) hide(); else show(b); });
    b.addEventListener("mouseenter", function () { if (matchMedia("(hover:hover)").matches) show(b); });
  });
  var sh = $(".sh");
  if (sh) {
    sh.addEventListener("mouseleave", function () { tClose = setTimeout(hide, 180); });
    sh.addEventListener("mouseenter", function () { clearTimeout(tClose); });
  }
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && open) { var b = open; hide(); b.focus(); } });
  document.addEventListener("click", function (e) { if (open && !e.target.closest(".sh")) hide(); });
  window.addEventListener("resize", function () { if (open) place(open, panelOf(open)); });

  /* Phone menu */
  var burger = $(".sh-burger"), drawer = $("#sh-drawer");
  if (burger && drawer) burger.addEventListener("click", function () {
    var on = burger.getAttribute("aria-expanded") !== "true";
    burger.setAttribute("aria-expanded", String(on)); drawer.hidden = !on;
    document.documentElement.style.overflow = on ? "hidden" : "";
  });

  /* "In this guide": mark the section in view. */
  var links = $$(".toc ol a");
  if (links.length && "IntersectionObserver" in window) {
    var seen = {};
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { seen[e.target.id] = e.isIntersecting; });
      var first = links.find(function (a) { return seen[a.getAttribute("href").slice(1)]; });
      if (first) links.forEach(function (a) { a.setAttribute("aria-current", String(a === first)); });
    }, { rootMargin: "-90px 0px -55% 0px" });
    links.forEach(function (a) { var s = document.getElementById(a.getAttribute("href").slice(1)); if (s) io.observe(s); });
  }

  /* Guides hub: filter by topic. */
  $$(".tabs button[data-f]").forEach(function (b, _, all) {
    b.addEventListener("click", function () {
      var f = b.getAttribute("data-f");
      all.forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
      $$(".gc[data-c]").forEach(function (c) { c.hidden = !!f && c.getAttribute("data-c") !== f; });
    });
  });

  /* Contact sales form: sends to the same sign-up service as the rest of the site. */
  var f = $("#csform");
  if (f) {
    var AUD = { merchant: "merchant", partner: "partner", developer: "developer", other: "partner" };
    var pre = new URLSearchParams(location.search).get("role");
    if (pre && AUD[pre] && f.role && !f.role.value) f.role.value = pre;
    var ERR = { too_large: "Your message is too long. Please shorten it and try again.", invalid_contact: "Please enter a valid work email.", origin_not_allowed: "Please send the form from foyu.ai.", slow_down: "Please wait a minute, then try again." };
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      var msg = $("#csmsg"), btn = $("button[type=submit]", f);
      msg.textContent = "";
      if (!f.reportValidity()) return;
      var v = function (n) { return (f.elements[n].value || "").trim(); };
      var body = {
        audience: AUD[v("role")] || "partner",
        contact: v("email"),
        consentVersion: "foyu-ai-notice-2026-11-24",
        sourcePage: location.pathname,
        website: v("website"),
        qualifier: { kind: "contact_sales", firstName: v("first").slice(0, 80), lastName: v("last").slice(0, 80), company: v("company").slice(0, 120), companyWebsite: v("site").slice(0, 200), role: v("role"), message: v("message").slice(0, 1500) }
      };
      btn.disabled = true; btn.textContent = "Sending…";
      fetch("/api/signup", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body) })
        .then(function (r) { return r.json().catch(function () { return {}; }); })
        .then(function (j) {
          if (j && j.ok) { f.hidden = true; var t = $("#csthanks"); t.hidden = false; t.focus(); return; }
          msg.textContent = ERR[j && j.error] || "Something went wrong. Please try again.";
          btn.disabled = false; btn.textContent = "Contact sales";
        })
        .catch(function () { msg.textContent = "We could not reach the server. Please try again."; btn.disabled = false; btn.textContent = "Contact sales"; });
    });
  }
  /* Logo link: goes to the business home (Merchants, Partners or Developers) where this visit has spent the most time.
     Time is counted per tab in sessionStorage (no cookies, nothing sent anywhere). Shared with the main site script. */
  var AK = "foyu-aud-time", AUDS = ["merchants", "partners", "developers"];
  function audTime() { try { return JSON.parse(sessionStorage.getItem(AK)) || {}; } catch (e) { return {}; } }
  function pageAud() {
    var m = /\/business\/guides\/(banks-and-wallets|telecommunications)$/.exec(location.pathname);
    if (m) return "partners";
    var n = { merchants: 0, partners: 0, developers: 0 };
    $$('a[href*="role="]').forEach(function (a) { var r = /role=(merchant|partner|developer)\b/.exec(a.getAttribute("href")); if (r) n[r[1] + "s"]++; });
    var best = null, top = 0;
    AUDS.forEach(function (k) { if (n[k] > top) { top = n[k]; best = k; } });
    return best;
  }
  var here = pageAud(), logo = $(".sh-logo");
  function bestAud() {
    var t = audTime(), best = here || "merchants", top = -1;
    AUDS.forEach(function (k) { var v = t[k] || 0; if (v > top || (v === top && k === here)) { top = v; best = k; } });
    return best;
  }
  function setLogo() { if (logo) { logo.href = "/business/" + bestAud(); logo.setAttribute("aria-label", "Business home"); } }
  if (here) setInterval(function () {
    if (document.visibilityState !== "visible") return;
    var t = audTime(); t[here] = (t[here] || 0) + 1;
    try { sessionStorage.setItem(AK, JSON.stringify(t)); } catch (e) {}
    setLogo();
  }, 1000);
  setLogo();
  if (logo) ["pointerdown", "focus", "mouseenter"].forEach(function (e) { logo.addEventListener(e, setLogo); });
})();
