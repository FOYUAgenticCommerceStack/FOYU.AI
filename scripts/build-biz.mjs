// Writes the site header and footer into the static business pages (business/guides/*.html, business/contact-sales.html),
// from the same menu data the home page uses (D.NAV in index.html), so the menus never drift apart.
// Run: node scripts/build-biz.mjs          (rewrites the pages)
//      node scripts/build-biz.mjs --check  (fails if a page is out of date; used in CI)
// No dependencies, Node 22.
import { readFileSync, writeFileSync, readdirSync, existsSync } from "node:fs";
import { join } from "node:path";

const root = process.cwd();
const check = process.argv.includes("--check");
const src = readFileSync(join(root, "index.html"), "utf8");
const m = src.match(/<script>const D=(\{.*?\});<\/script>/s);
if (!m) throw new Error("index.html: menu data (const D=...) not found");
const D = JSON.parse(m[1]);

const PATHS = { con: "/", mer: "/business/merchants", par: "/business/partners", dev: "/business/developers", any: "/" };
const SLUG = {
  con: { film: "how-it-works", story: "why-agentic-shopping", mocks: "use-cases", faq: "faq", form: "join" },
  any: { film: "how-it-works", story: "why-agentic-shopping", mocks: "use-cases", faq: "faq", form: "join" },
  mer: { film: "how-it-works", story: "why-sell-to-agents", mocks: "agentic-mini-store", faq: "faq", form: "join" },
  par: { film: "how-it-works", story: "keep-your-customers", mocks: "agentic-mini-program", faq: "faq", form: "contact" },
  dev: { film: "how-it-works", story: "why-build", mocks: "agentic-dev-platform", devhub: "tools", faq: "faq", form: "register-interest" },
};
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

/** The address a menu item opens, as a plain link that works from any page. */
export function hrefOf(aud, hash) {
  if (aud === "page") return hash;
  const base = PATHS[aud] ?? "/";
  if (!hash || hash === "#top") return base;
  if (hash.includes(":")) return (base === "/" ? "/" : base) + hash; // a tab inside a section, opened by the page's own deep-link code
  const id = hash.slice(1);
  const slug = (SLUG[aud] ?? {})[id];
  if (slug) return (base === "/" ? "" : base) + "/" + slug;
  return (base === "/" ? "/" : base) + hash;
}
const ext = (h) => /^https?:/.test(h) ? ' rel="noopener"' : "";
const item = ([n, s, a, h]) => { const u = hrefOf(a, h); return `<li><a href="${esc(u)}"${ext(u)}><b>${esc(n)}</b>${s ? `<span>${esc(s)}</span>` : ""}</a></li>`; };
const metaLink = (mt) => mt ? `<a class="sh-meta" href="${esc(hrefOf(mt[2], mt[3]))}"><b>${esc(mt[0])}</b><i>Discover more ›</i></a>` : "";
const groupHead = (g, hl) => hl ? `<a class="sh-gh" href="${esc(hrefOf(hl[0], hl[1]))}">${esc(g)}</a>` : `<p class="sh-gh">${esc(g)}</p>`;

function header() {
  const menus = D.NAV.filter((M) => !M.link);
  const btns = D.NAV.map((M) => M.link
    ? `<a class="sh-top" href="${esc(hrefOf(M.link[0], M.link[1]))}">${esc(M.t)}</a>`
    : `<button type="button" class="sh-top" aria-expanded="false" aria-controls="sh-p-${M.id}">${esc(M.t)}</button>`).join("");
  const panels = menus.map((M) => `<div class="sh-panel${M.tint ? " tint" : ""}" id="sh-p-${M.id}" hidden style="--w:${M.w}px;--n:${M.groups.length}">${M.groups.map(([g, its, hl, mt]) => `<div class="sh-col">${groupHead(g, hl)}${metaLink(mt)}<ul>${its.map(item).join("")}</ul></div>`).join("")}</div>`).join("");
  const drawer = D.NAV.map((M) => M.link
    ? `<a class="sh-dl" href="${esc(hrefOf(M.link[0], M.link[1]))}">${esc(M.t)}</a>`
    : `<details class="sh-dd"><summary>${esc(M.t)}</summary>${M.groups.map(([g, its, hl, mt]) => `<div class="sh-col">${groupHead(g, hl)}${metaLink(mt)}<ul>${its.map(item).join("")}</ul></div>`).join("")}</details>`).join("");
  return `<a class="skip" href="#main">Skip to content</a><header class="sh"><div class="sh-in"><a class="sh-logo" href="/" aria-label="Home"><img src="/media/brand/foyu-gradient.png" alt="FOYU" width="100" height="27"></a>` +
    `<nav class="sh-nav" aria-label="Main">${btns}</nav><div class="sh-r"><a class="sh-sign" href="/app/signin">Sign in</a><a class="pill" href="/business/merchants/join">Join Now</a></div>` +
    `<button type="button" class="sh-burger" aria-expanded="false" aria-controls="sh-drawer" aria-label="Menu"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button></div>` +
    `<div class="sh-panels">${panels}</div><div class="sh-drawer" id="sh-drawer" hidden>${drawer}<div class="sh-dcta"><a class="pill" href="/business/merchants/join">Join Now</a><a class="pill lt" href="/app/signin">Sign in</a></div></div></header>`;
}

const GH = "https://github.com/FOYUAgenticCommerceStack";
const FOOT = [
  ["Products", [["Agentic Mini-Store", "/business/products/agentic-mini-store"], ["Agentic Mini-Program", "/business/products/agentic-mini-program"], ["Agentic Dev Platform", "/business/products/agentic-dev-platform"]]],
  ["Solutions", [["Startups", "/business/solutions/startups"], ["Enterprises", "/business/solutions/enterprises"], ["Independent developers", "/business/solutions/independent-developers"], ["Agent labs", "/business/solutions/agent-labs"], ["Agentic commerce", "/business/guides/agentic-commerce"]]],
  ["Developers", [["Documentation", "/docs/"], ["API reference", "/docs/api/"], ["MCP servers", "/docs/mcp/"], ["SDKs", "/docs/#sdks"], ["Changelog", GH + "/foyu.ai/blob/main/CHANGELOG.md"]]],
  ["Resources", [["Guides", "/business/guides"], ["FAQs", "/business/merchants/faq"], ["Open source", GH], ["Privacy and terms", "/business/privacy"]]],
  ["Contact", [["Contact sales", "/business/contact-sales"], ["Partner with FOYU", "/business/partners/contact"], ["Join Now", "/business/merchants/join"]]],
];
function footer() {
  return `<footer class="sf"><div class="sf-in"><div class="sf-cols"><div class="sf-brand"><img src="/media/brand/foyu-white.png" alt="FOYU" width="97" height="26"><p class="sf-tag">The Agentic Commerce Stack</p><p class="sf-sub">Powering your business</p></div>` +
    FOOT.map(([h, ls]) => `<nav aria-label="${esc(h)}"><p class="sf-h">${esc(h)}</p>${ls.map(([t, u]) => `<a href="${esc(u)}"${ext(u)}>${esc(t)}</a>`).join("")}</nav>`).join("") +
    `</div><div class="sf-bot"><span>© 2026</span><nav aria-label="Legal"><a href="/business/privacy">Privacy Policy</a><a href="/business/cookies">Cookie Policy</a><a href="/business/terms">Terms</a></nav></div></div></footer>`;
}

const pages = [
  ...(existsSync(join(root, "business/guides")) ? readdirSync(join(root, "business/guides")).filter((f) => f.endsWith(".html")).map((f) => join("business/guides", f)) : []),
  ...["business/products", "business/solutions"].flatMap((d) => existsSync(join(root, d)) ? readdirSync(join(root, d)).filter((f) => f.endsWith(".html")).map((f) => join(d, f)) : []),
  "business/contact-sales.html",
].filter((f) => existsSync(join(root, f)));

const H = header(), F = footer();
let stale = [];
for (const f of pages) {
  const p = join(root, f), html = readFileSync(p, "utf8");
  const out = html
    .replace(/<!--site-header-->[\s\S]*?<!--\/site-header-->/, `<!--site-header-->${H}<!--/site-header-->`)
    .replace(/<!--site-footer-->[\s\S]*?<!--\/site-footer-->/, `<!--site-footer-->${F}<!--/site-footer-->`);
  if (!html.includes("<!--site-header-->") || !html.includes("<!--site-footer-->")) { stale.push(f + " (markers missing)"); continue; }
  if (out !== html) { if (check) stale.push(f); else writeFileSync(p, out); }
}
if (check && stale.length) { console.error("Out of date, run node scripts/build-biz.mjs: " + stale.join(", ")); process.exit(1); }
console.log(`build-biz: ${pages.length} page(s) ${check ? "checked" : "written"}`);
