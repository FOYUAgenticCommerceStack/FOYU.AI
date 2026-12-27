#!/usr/bin/env node
// Keeps the written pages true to the code. Fails when a living page names a file, version or repository that is not
// there any more, when a relative link is dead, or when CODEMAP.md is not what the code says today.
//
//   node scripts/docs-check.mjs           check (part of `pnpm verify` and CI)
//   node scripts/docs-check.mjs --write   write CODEMAP.md again from the first comment of each source file
//
// Settings are in scripts/docs-check.json. Pages that record the past (changelog, evidence) are listed there as
// "historic": they keep the names they had. The same script is used in every FOYU repository.
import { execFileSync } from "node:child_process";
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join, normalize } from "node:path";
import { exit, argv, stdout } from "node:process";

const cfg = JSON.parse(readFileSync(new URL("./docs-check.json", import.meta.url), "utf8"));
const root = new URL("..", import.meta.url).pathname;
const read = (f) => readFileSync(join(root, f), "utf8");
// Files git knows or would add: a page may name a file written in the same change.
const files = execFileSync("git", ["ls-files", "--cached", "--others", "--exclude-standard"], { cwd: root, encoding: "utf8", maxBuffer: 1 << 26 })
  .split("\n").filter((f) => f && existsSync(join(root, f)));
const under = (f, list) => (list ?? []).some((p) => f === p || (p.endsWith("/") && f.startsWith(p)));
const problems = [];
const say = (file, line, what) => problems.push(`${file}:${line}  ${what}`);

// 1. CODEMAP.md: one line for each source file, taken from the comment at its top.
const inMap = files.filter((f) => /\.(ts|mts|js|mjs)$/.test(f) && !/\.d\.ts$/.test(f) && (cfg.codeMap ?? []).some((r) => new RegExp(r).test(f)));
function firstSentence(f) {
  const out = [];
  for (const raw of read(f).split("\n")) {
    const l = raw.trim();
    if (l.startsWith("#!")) continue;
    const m = l.match(/^(?:\/\/|\/\*\*?|\*(?!\/))\s?(.*?)(?:\*\/)?$/);
    if (!m) break;
    if (m[1] === "" && out.length) break;
    if (m[1]) out.push(m[1].trim());
    if (l.endsWith("*/")) break;
  }
  // Page numbers of FOYU's papers, dates and milestone names stay in the file; the map only says what the file is for.
  const text = out.join(" ").replace(/[\\|]/g, "\\$&").replace(/\s+/g, " ").replace(/ ?\((?=[^()]*(?:Vol I|PDF|§|\b20\d\d\b|Wave|[Mm]ilestone|ADR|stack loop|gap ))[^()]*(?:\([^()]*\)[^()]*)*\)/g, "").trim();
  // A sentence ends at a full stop followed by a capital letter; "e.g." and version numbers do not end one.
  const end = text.search(/[.](?=\s+[A-Z("`])/);
  const first = (end > 0 ? text.slice(0, end) : text.replace(/[.:]$/, "")).trim();
  if (first.length <= 240) return first;
  // A long sentence is cut at its first colon or semicolon, where the list of details starts.
  const cut = first.slice(40).search(/[:;] /);
  return cut >= 0 && cut < 200 ? first.slice(0, cut + 40) : first;
}
if (inMap.length) {
  const dirs = new Map();
  for (const f of inMap) { const d = dirname(f); if (!dirs.has(d)) dirs.set(d, []); dirs.get(d).push(f); }
  const page = [
    "# Code map", "",
    "Every source file and its job, in one line each. Written by `node scripts/docs-check.mjs --write` from the comment at the",
    "top of each file, and checked on every pull request: change the comment, not this page. For how the parts work together,",
    "read [ARCHITECTURE.md](ARCHITECTURE.md).", "",
  ];
  for (const d of [...dirs.keys()].sort()) {
    page.push(`## \`${d}/\``, "", "| File | Job |", "|---|---|");
    for (const f of dirs.get(d).sort()) {
      const s = firstSentence(f);
      if (!s) say(f, 1, "has no comment at the top saying what it is for (CODEMAP.md needs it)");
      page.push(`| [\`${f.slice(d.length + 1)}\`](${f}) | ${s} |`);
    }
    page.push("");
  }
  const text = page.join("\n");
  if (argv.includes("--write")) writeFileSync(join(root, "CODEMAP.md"), text);
  else if (!existsSync(join(root, "CODEMAP.md")) || read("CODEMAP.md") !== text) say("CODEMAP.md", 1, "is not what the code says: run node scripts/docs-check.mjs --write");
}

// 2. Living pages: links, file names, versions.
const version = cfg.version ? JSON.parse(read(cfg.version)).version : undefined;
const tops = new Set(files.filter((f) => f.includes("/")).map((f) => f.split("/")[0]));
const known = new Set(files);
for (const f of files) for (let d = dirname(f); d !== "."; d = dirname(d)) known.add(d);
const has = (p) => known.has(p.replace(/\/$/, "")) || p === ".";
// On a strict page a path may be shortened (`commerce/store.ts`), but some file must end that way, also inside a diagram.
const NAMED = /(?<![\w@./:-])((?:[\w@.-]+\/)+[\w@.-]+\.(?:ts|mts|js|mjs|json|ya?ml|md|sql|qnt|py|sh|html|css|toml)|[\w-][\w.-]*\.(?:ts|sql|qnt))(?![\w/-])/g;
const somewhere = (p) => has(p) || files.some((f) => f.endsWith(`/${p}`));
const pages = files.filter((f) => f.endsWith(".md") && !under(f, cfg.historic) && !under(f, cfg.skip));
for (const f of pages) {
  let fenced = false, versioned = false, diagram = "";
  const strict = under(f, cfg.strict);
  for (const [i, line] of read(f).split("\n").entries()) {
    if (/^\s*(```|~~~)/.test(line)) { fenced = !fenced; diagram = ""; continue; }
    // In these diagrams a semicolon ends the line, and GitHub shows an error box instead of the drawing.
    if (fenced && /^\s*(sequenceDiagram|C4\w+)\b/.test(line)) diagram = "breaks";
    else if (diagram && /;/.test(line.replace(/[&#]\w+;/g, ""))) say(f, i + 1, "has a semicolon inside a diagram: the diagram would not be drawn");
    if (strict) for (const m of line.replace(/https?:\/\/\S+/g, "").replace(/\]\([^)]*\)/g, "]").matchAll(NAMED)) {
      if (!somewhere(m[1]) && !under(m[1], cfg.generated) && !under(m[1], cfg.otherRepos)) say(f, i + 1, `names ${m[1]}, which is not there`);
    }
    if (fenced) continue;
    for (const m of line.replace(/`[^`]*`/g, "").matchAll(/\]\(([^)\s#]+)(?:#[^)\s]*)?(?:\s+"[^"]*")?\)/g)) {
      if (/^[a-z]+:|^\/|^</i.test(m[1])) continue;
      const p = normalize(join(dirname(f), decodeURIComponent(m[1])));
      if (!has(p) && !under(p, cfg.generated)) say(f, i + 1, `links to ${m[1]}, which is not there`);
    }
    for (const m of line.matchAll(/`([\w@.-]+(?:\/[\w@.-]+)+)`/g)) {
      const p = m[1];
      // Only a path with a file ending, that starts at this repository's own folders: other repositories have their own check.
      if (!/\.(ts|mts|js|mjs|cjs|json|ya?ml|md|sql|qnt|py|sh|html|css|toml)$/.test(p) || !tops.has(p.split("/")[0]) || strict) continue;
      if (!has(p) && !has(join(dirname(f), p)) && !under(p, cfg.generated) && !under(p, cfg.otherRepos)) say(f, i + 1, `names ${p}, which is not there`);
    }
    for (const v of cfg.versionLines ?? []) {
      const m = line.match(new RegExp(v));
      if (m) versioned = true;
      if (m && m[1] !== version) say(f, i + 1, `says version ${m[1]}; ${cfg.version} says ${version}`);
    }
  }
  if (strict && version && !versioned) say(f, 1, "does not say which version it describes");
}
for (const f of cfg.strict ?? []) if (!pages.includes(f)) say(f, 1, "is listed as strict in scripts/docs-check.json but is not there");

// 3. Old repository names, in pages and in code.
// Capitals matter: FOYU_PAY was a repository, foyu_pay is a database schema. The old package name of Magister stays until 1.1.
const OLD = /FOYU[-_]MAESTRO|FOYU_POC_Q4_2026|[Ll]anding-[Pp]age-3|FOYUAgenticCommerceProtocol|foyuagenticcommerceprotocol(?!\/maestro)|\bFOYU_(?:PAY|TRUST|BRIDGE|MAGISTER|FOUNDRY)(?![A-Z0-9_])/;
for (const f of files) {
  if (!/\.(md|ts|mts|js|mjs|json|ya?ml|toml|py|sh)$/.test(f) || under(f, cfg.historic) || under(f, cfg.skip) || under(f, cfg.oldNames) || f.startsWith("scripts/docs-check.")) continue;
  for (const [i, line] of read(f).split("\n").entries()) { const m = line.match(OLD); if (m) say(f, i + 1, `uses the old repository name ${m[0]}`); }
}

// 4. Every package file a page or setting names must be the one kept in the folder.
for (const { folder, named } of cfg.packages ?? []) {
  const kept = files.filter((f) => f.startsWith(folder) && f.endsWith(".tgz")).map((f) => f.slice(folder.length));
  for (const f of named) for (const [i, line] of read(f).split("\n").entries()) for (const m of line.matchAll(/[\w.-]+\.tgz/g)) if (!kept.includes(m[0])) say(f, i + 1, `names ${m[0]}; ${folder} holds ${kept.join(", ")}`);
}

stdout.write(problems.length ? `${problems.join("\n")}\n\n${problems.length} problem(s): the pages no longer match the code.\n` : `docs ok: ${pages.length} pages, ${inMap.length} files in CODEMAP.md\n`);
exit(problems.length ? 1 : 0);
