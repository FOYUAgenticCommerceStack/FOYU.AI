// Netlify build step (no dependencies, Node 22). Turns the one-file site into pages that search engines and AI
// crawlers can read without running JavaScript:
//  1. index.html, business/merchants.html, business/partners.html, business/developers.html (files, not folders, so /business/merchants is served
//     without a redirect to /business/merchants/): each with its own title,
//     description, canonical link, social card and structured data (schema.org JSON-LD, FAQPage included),
//     and the page's text pre-drawn from prerender/snapshots.json (the page script redraws it on load).
//  2. The big inline script and styles move to /site/*.<hash>.js|css so every page shares one cached copy.
// Authors keep editing index.html as before; run scripts/prerender.mjs after a change; CI checks the snapshots (.github/workflows/prerender.yml).
import { readFileSync, writeFileSync, mkdirSync, existsSync } from "node:fs";
import { createHash } from "node:crypto";
import { join } from "node:path";

const root = process.cwd();
const src = readFileSync(join(root, "index.html"), "utf8");
if (src.includes('name="foyu-build"')) { console.log("index.html is already built; nothing to do"); process.exit(0); }
const snaps = JSON.parse(readFileSync(join(root, "prerender/snapshots.json"), "utf8"));
const seo = JSON.parse(readFileSync(join(root, "prerender/seo.json"), "utf8"));
const SITE = seo.site;
const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const hash = (s) => createHash("sha256").update(s).digest("hex").slice(0, 10);

// 1. Move the large inline blocks out (only those over 20 KB; the small head and favicon scripts stay inline).
mkdirSync(join(root, "site"), { recursive: true });
let shell = src.replace(/<script>([\s\S]*?)<\/script\s*>/gi, (all, body) => {
  if (body.length < 20000) return all;
  const name = `site/app.${hash(body)}.js`;
  writeFileSync(join(root, name), body);
  return `<script src="/${name}"></script>`;
}).replace(/<style>([\s\S]*?)<\/style\s*>/gi, (all, body) => {
  if (body.length < 20000) return all;
  const name = `site/site.${hash(body)}.css`;
  writeFileSync(join(root, name), body);
  return `<link rel="stylesheet" href="/${name}">`;
});

const org = {
  "@type": "Organization", "@id": `${SITE}/#org`, name: "FOYU", url: `${SITE}/`,
  logo: `${SITE}/docs/assets/brand/logo-512.png`,
  description: "FOYU is an agentic commerce stack: a shopping agent that buys only inside limits a person signs with a passkey, Agentic Mini-Stores for merchants, Agentic Mini-Programs for banks, telcos and platforms, and a platform for developers who build commerce agents.",
  slogan: "The Shopping Agent on Your Side",
  knowsAbout: ["Agentic commerce", "AI shopping agents", "Model Context Protocol", "Agent safety", "Payment mandates"],
  sameAs: ["https://github.com/FOYUAgenticCommerceStack"],
};
const website = { "@type": "WebSite", "@id": `${SITE}/#website`, name: "FOYU", url: `${SITE}/`, publisher: { "@id": `${SITE}/#org` } };

for (const [aud, page] of Object.entries(seo.pages)) {
  const snap = snaps[aud];
  if (!snap) throw new Error(`no snapshot for ${aud}: run node scripts/prerender.mjs`);
  const url = SITE + (page.path === "/" ? "/" : page.path);
  const image = `${SITE}/media/og/${aud}.jpg`;
  const graph = [org, website,
    { "@type": "WebPage", "@id": `${url}#page`, url, name: page.title, description: page.description, isPartOf: { "@id": `${SITE}/#website` }, about: { "@id": `${url}#app` }, primaryImageOfPage: image, inLanguage: "en" },
    { ...page.app, "@id": `${url}#app`, description: page.description, publisher: { "@id": `${SITE}/#org` } },
  ];
  if (snap.faq.length) graph.push({ "@type": "FAQPage", "@id": `${url}#faq`, url, mainEntity: snap.faq.map((f) => ({ "@type": "Question", name: f.q, acceptedAnswer: { "@type": "Answer", text: f.a } })) });
  const head = [
    `<title>${esc(page.title)}</title>`,
    `<meta name="foyu-build" content="${hash(src)}">`,
    `<meta name="description" content="${esc(page.description)}">`,
    `<link rel="canonical" href="${url}">`,
    `<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">`,
    `<meta property="og:type" content="website">`, `<meta property="og:site_name" content="FOYU">`,
    `<meta property="og:title" content="${esc(page.title)}">`, `<meta property="og:description" content="${esc(page.description)}">`,
    `<meta property="og:url" content="${url}">`, `<meta property="og:image" content="${image}">`,
    `<meta property="og:image:width" content="1200">`, `<meta property="og:image:height" content="630">`,
    `<meta property="og:image:alt" content="${esc(snap.h1)}">`, `<meta property="og:locale" content="en_SG">`,
    `<meta name="twitter:card" content="summary_large_image">`, `<meta name="twitter:title" content="${esc(page.title)}">`,
    `<meta name="twitter:description" content="${esc(page.description)}">`, `<meta name="twitter:image" content="${image}">`,
    `<link rel="alternate" type="text/plain" title="Notes for AI agents" href="/llms.txt">`,
    `<script type="application/ld+json">${JSON.stringify({ "@context": "https://schema.org", "@graph": graph }).replace(/</g, "\\u003c")}</script>`,
  ].join("\n");
  // Drop the shell's own description first: head carries this page's, and must survive.
  let html = shell
    .replace(/<meta name="description"[^>]*>\n?/, "")
    .replace(/<title>[\s\S]*?<\/title>/, head);
  // Pre-draw the containers the page script fills (it replaces them on load).
  for (const [id, inner] of Object.entries(snap.html)) {
    const re = new RegExp(`(<([a-z]+)[^>]*\\bid="${id}"[^>]*>)(</\\2>)`);
    if (!re.test(html)) throw new Error(`slot #${id} not found or not empty in index.html`);
    html = html.replace(re, (_, open, tag, close) => open + inner + close);
  }
  // Business pages carry their audience on <html> from the first byte, so the header logo is the gradient one before any script runs.
  const bizAud = /^\/business\/(merchants|partners|developers)$/.exec(page.path);
  if (bizAud) html = html.replace('<html lang="en">', `<html lang="en" data-state="${bizAud[1]}">`);
  const out = page.path === "/" ? "index.html" : `${page.path.slice(1)}.html`;
  writeFileSync(join(root, out), html);
  console.log(`${out}: ${(html.length / 1024).toFixed(0)} KB, ${snap.faq.length} FAQs`);
}

// 3. llms-full.txt: every audience page as plain Markdown (answer, comparison, FAQs) for AI assistants.
const md = ["# FOYU: full text for AI assistants", "", "Source: https://foyu.ai (generated from the live pages). Short version: https://foyu.ai/llms.txt", ""];
for (const [aud, page] of Object.entries(seo.pages)) {
  const s = snaps[aud], url = SITE + (page.path === "/" ? "/" : page.path);
  md.push(`## ${page.title}`, "", `URL: ${url}`, "", `${s.h1}. ${s.sub ?? ""}`.trim(), "", page.description, "");
  if (s.answer) {
    md.push(`### ${s.answer.q}`, "", s.answer.a, "", `| | ${s.answer.cols.join(" | ")} |`, `|---|${s.answer.cols.map(() => "---").join("|")}|`);
    for (const r of s.answer.rows) md.push(`| ${r.join(" | ")} |`);
    md.push("");
  }
  if (s.faq.length) { md.push("### FAQs", ""); for (const f of s.faq) md.push(`**${f.q}**`, "", f.a, ""); }
}
md.push(readFileSync(join(root, "llms.txt"), "utf8").replace(/^# FOYU\n/, "## Links and MCP servers\n"));
writeFileSync(join(root, "llms-full.txt"), md.join("\n"));
console.log(`llms-full.txt: ${(md.join("\n").length / 1024).toFixed(0)} KB`);
