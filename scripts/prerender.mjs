// Draws each audience page in a headless browser and saves what it shows to prerender/snapshots.json.
// Why: search engines and AI crawlers (GPTBot, ClaudeBot, PerplexityBot) read the HTML the server sends and
// mostly do not run JavaScript. scripts/build-pages.mjs puts these snapshots into the pages Netlify serves,
// and the page script replaces them with the live version as soon as it runs.
// Run: node scripts/prerender.mjs   (needs Playwright; CI runs it in .github/workflows/prerender.yml)
import { createServer } from "node:http";
import { readFileSync, writeFileSync, existsSync, statSync } from "node:fs";
import { join, extname } from "node:path";
import { createRequire } from "node:module";

const root = process.cwd();
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

export const PERSONAS = { con: "/", mer: "/business/merchants", par: "/business/partners", dev: "/business/developers" };
// The containers the page script fills. Everything else in <body> is static already.
export const SLOTS = ["nav", "cnav", "drawer", "page", "ftag", "fcols", "fbot"];

const TYPES = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".json": "application/json", ".webmanifest": "application/manifest+json", ".ico": "image/x-icon", ".mp4": "video/mp4", ".vtt": "text/vtt", ".woff2": "font/woff2" };
const server = createServer((req, res) => {
  const path = decodeURIComponent(new URL(req.url, "http://x").pathname);
  let file = join(root, path);
  if (!existsSync(file) || statSync(file).isDirectory()) file = join(root, "index.html");
  res.writeHead(200, { "content-type": TYPES[extname(file)] ?? "application/octet-stream" });
  res.end(readFileSync(file));
}).listen(0);
const base = `http://127.0.0.1:${server.address().port}`;

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
// Fonts, films and outside hosts add nothing to the text; block them so the run is quick and offline-safe.
await page.route("**/*", (r) => {
  const u = r.request().url();
  return u.startsWith(base) && !/\.(mp4|webm|vtt)$/.test(u) ? r.continue() : r.abort();
});
const out = {};
for (const [aud, path] of Object.entries(PERSONAS)) {
  await page.goto(base + path, { waitUntil: "load" });
  await page.waitForFunction(() => document.querySelector("#page")?.children.length > 0);
  await page.waitForTimeout(500);
  out[aud] = await page.evaluate((slots) => {
    const clean = (el) => {
      const c = el.cloneNode(true);
      // Snapshots carry text and links only: no inline media players, no focus or open states.
      c.querySelectorAll("video,audio,iframe,canvas,script").forEach((n) => n.remove());
      c.querySelectorAll("[tabindex='-1']").forEach((n) => n.removeAttribute("tabindex"));
      // The headline rotator measures its text in pixels, which depends on the fonts of the machine; the page measures again.
      c.querySelectorAll(".rotv,.rotv .rt").forEach((n) => { n.style.removeProperty("width"); n.style.removeProperty("height"); if (!n.getAttribute("style")) n.removeAttribute("style"); });
      return c.innerHTML.replace(/\s+/g, " ");
    };
    const html = {};
    for (const id of slots) { const el = document.getElementById(id); if (el) html[id] = clean(el); }
    const faq = [...document.querySelectorAll("#page details.q")].map((d) => ({
      q: d.querySelector("summary")?.textContent.trim(), a: d.querySelector("p")?.textContent.trim(),
    })).filter((x) => x.q && x.a);
    const what = document.querySelector("#what");
    const answer = what ? {
      q: what.querySelector("h2")?.textContent.trim(), a: what.querySelector(".ansa")?.textContent.trim(),
      cols: [...what.querySelectorAll("thead th")].map((t) => t.textContent.trim()),
      rows: [...what.querySelectorAll("tbody tr")].map((r) => [...r.children].map((c) => c.textContent.trim())),
    } : null;
    const sub = document.querySelector(".hero .lede, .hero p")?.textContent.replace(/\s+/g, " ").trim();
    return { title: document.title, h1: document.querySelector("h1")?.innerText.replace(/\s+/g, " ").trim(), sub, html, answer, faq };
  }, SLOTS);
  console.log(`${aud}: ${Object.values(out[aud].html).join("").length} chars, ${out[aud].faq.length} FAQs`);
}
await browser.close();
server.close();
writeFileSync(join(root, "prerender/snapshots.json"), JSON.stringify(out, null, 1) + "\n");
