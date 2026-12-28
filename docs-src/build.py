"""Build foyu.ai/docs: the hub and every product's docs site, as one docs product.

    python docs-src/build.py                       # build everything into docs/ (product repos next to this one)
    python docs-src/build.py --check               # build into .docs-build/ only, fail on any problem
    python docs-src/build.py --refresh-platform    # first re-read the Platform API spec and its open answers

Needs MkDocs Material (pip install -r docs-src/requirements.txt) and the product repositories checked out next
to this one: ../foyu-magister, ../foyu-pay, ../foyu-bridge, ../foyu-trust.

What it does, in order:
1. Checks each product repository's docs-site/shared is the same as docs-src/shared (one theme, one product bar).
2. Builds the hub (docs-src/hub) and each product site with `mkdocs build --strict`.
3. Fails if a published page still carries a book citation or a milestone code, or shows a ¶ link on its headings.
4. Merges the search indexes, so a search on any page finds every product's pages.
5. Puts a Markdown copy next to every page (docs-src/shared/markdown_copy.py) and lists every page in llms.txt.
6. Replaces docs/ with the result. docs/assets/brand stays where other pages and the build scripts expect it.
"""

from __future__ import annotations

import html
import json
import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = HERE.parent  # the foyu.ai repository
sys.path.insert(0, str(HERE / "shared"))
import foyu_docs  # noqa: E402

PRODUCTS = ("magister", "pay", "bridge", "trust")
OUT = SITE / ".docs-build"
DOCS = SITE / "docs"
PLATFORM = "https://foyu.ai/api"
# Open routes whose live answers the Platform API reference shows. Readiness is left out: its answer describes the
# server's own settings.
OPEN_ROUTES = ("/v1/health", "/v1/version", "/v1/auth/providers", "/v1/id/keys")


def run(cmd: list[str], cwd: Path) -> None:
    print("$", " ".join(cmd), f"  (in {cwd})", flush=True)
    subprocess.run(cmd, cwd=cwd, check=True, env={**__import__("os").environ, "NO_MKDOCS_2_WARNING": "1"})


def mkdocs() -> str:
    found = shutil.which("mkdocs") or str(Path(sys.executable).with_name("mkdocs"))
    return found


def refresh_platform() -> None:
    """Re-read the Platform API spec and the answers of its open routes from the live site."""
    def get(path: str):
        with urllib.request.urlopen(PLATFORM + path, timeout=30) as r:
            return r.status, json.loads(r.read().decode("utf-8"))

    _, spec = get("/v1/openapi.json")
    (HERE / "hub" / "platform-openapi.json").write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
    examples = {}
    for path in OPEN_ROUTES:
        status, body = get(path)
        if path == "/v1/id/keys":  # only FOYU's own agent keys; people's keys are not page content
            body = {"keys": {k: v for k, v in body.get("keys", {}).items() if k.startswith("did:foyu:agent:")}}
        examples[f"GET {path}"] = {"status": status, "response": body}
    note = "Answers recorded from https://foyu.ai/api by docs-src/build.py --refresh-platform."
    (HERE / "hub" / "platform-examples.json").write_text(
        json.dumps({"$comment": note, "examples": examples}, indent=2) + "\n", encoding="utf-8")
    print(f"platform: {len(spec.get('paths', {}))} paths, {len(examples)} recorded answers")


TAG = re.compile(r"<[^>]+>")
CODE = re.compile(r"<(pre|code)[\s>].*?</\1>", re.S)


def text_problems(site: Path, prefix: str) -> list[str]:
    """Book citations or milestone codes left in a published page's prose (code blocks are not checked)."""
    found = []
    for page in sorted(site.rglob("*.html")):
        body = page.read_text(encoding="utf-8")
        m = re.search(r'<article[^>]*>(.*)</article>', body, re.S)
        if not m:
            continue
        text = html.unescape(TAG.sub(" ", CODE.sub(" ", m.group(1))))
        for line in foyu_docs.leftovers(text):
            found.append(f"{prefix}{page.relative_to(site)}: {line[:140]}")
    return found


def merge_search(sites: dict[str, Path]) -> None:
    """Give every site one search index with every site's pages, each location relative to that site."""
    indexes = {name: json.loads((path / "search" / "search_index.json").read_text(encoding="utf-8")) for name, path in sites.items()}
    # A result says which product it is from: "Pay · Refunds".
    for name, index in indexes.items():
        if name != "hub":
            label = name.capitalize()
            for doc in index["docs"]:
                doc["title"] = f"{label} · {doc['title']}" if doc.get("title") else label
    for name, path in sites.items():
        merged = dict(indexes[name])
        docs = []
        for other, index in indexes.items():
            if other == name:
                docs += index["docs"]
                continue
            # From the hub (docs/) a product is "<product>/"; from a product it is "../" or "../<product>/".
            base = (f"{other}/" if other != "hub" else "") if name == "hub" else ("../" if other == "hub" else f"../{other}/")
            for doc in index["docs"]:
                docs.append({**doc, "location": base + doc["location"]})
        merged["docs"] = docs
        (path / "search" / "search_index.json").write_text(json.dumps(merged, ensure_ascii=False), encoding="utf-8")


DOCS_START, DOCS_END = "<!-- docs pages: written by docs-src/build.py -->", "<!-- /docs pages -->"
ABOUT = {
    "hub": ("Docs: start here", ""),
    "magister": ("Docs: FOYU Magister", "The orchestrator and policy engine. It decides every order: allow, ask or deny."),
    "pay": ("Docs: FOYU Pay", "The fintech kernel. It sends payment instructions to a licensed partner and keeps the ledger."),
    "bridge": ("Docs: FOYU Bridge", "FOYU's reach into every assistant: one adapter per agent protocol."),
    "trust": ("Docs: FOYU Trust", "The Agent Spec and the guard that holds an agent to its owner's limits."),
}


def docs_list(sites: dict[str, Path]) -> str:
    """Every published docs page, by product, for llms.txt. Links go to the Markdown copies."""
    out = [DOCS_START, ""]
    for name, path in sites.items():
        listing = path / "docs-pages.json"
        pages = json.loads(listing.read_text(encoding="utf-8"))
        listing.unlink()
        title, about = ABOUT[name]
        out += [f"## {title}", ""] + ([about, ""] if about else [])
        for p in pages:
            if not (path / p["url"].split(f"/docs/{'' if name == 'hub' else name + '/'}", 1)[1] / "index.md").exists():
                raise SystemExit(f"no Markdown copy for {p['url']}")
            # A short menu title ("Merchants", "Overview") needs its menu group to make sense outside the menu.
            name_ = f"{p['section']}: {p['title']}" if p["section"] in ("Onboarding", "Platform API") or (p["section"] and p["title"] == "Overview") else p["title"]
            out.append(f"- [{name_}]({p['url']}index.md)" + (f": {p['description']}" if p["description"] else ""))
        out.append("")
    return "\n".join([*out, DOCS_END])


def main(argv: list[str]) -> int:
    check = "--check" in argv
    if "--refresh-platform" in argv:
        refresh_platform()
    repos = {p: SITE.parent / f"foyu-{p}" for p in PRODUCTS}
    missing = [str(r) for r in repos.values() if not (r / "mkdocs.yml").exists()]
    if missing:
        print("missing product repositories (check them out next to foyu.ai):", ", ".join(missing))
        return 1
    run([sys.executable, str(HERE / "sync_shared.py"), "--check", *map(str, repos.values())], SITE)

    if OUT.exists():
        shutil.rmtree(OUT)
    run([mkdocs(), "build", "--strict", "--quiet"], HERE / "hub")  # site_dir is .docs-build/hub
    sites = {"hub": OUT / "hub"}
    for name, repo in repos.items():
        dest = OUT / "hub" / name
        run([mkdocs(), "build", "--strict", "--quiet", "-d", str(dest)], repo)
        sites[name] = dest

    problems = []
    for name, path in sites.items():
        if name == "hub":
            # the hub's own pages only: product folders are checked on their own
            hub_only = [p for p in path.rglob("*.html") if p.relative_to(path).parts[0] not in PRODUCTS]
            tmp = OUT / "_hub_pages"
            for p in hub_only:
                dest = tmp / p.relative_to(path)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, dest)
            problems += text_problems(tmp, "")
            shutil.rmtree(tmp)
        else:
            problems += text_problems(path, f"{name}/")
    signs = [str(p.relative_to(OUT / "hub")) for p in (OUT / "hub").rglob("*.html") if 'class="headerlink"' in p.read_text(encoding="utf-8")]
    if signs:
        print(f"\n{len(signs)} pages show a ¶ link on their headings (set toc permalink: false in mkdocs.yml):", ", ".join(signs[:5]))
        return 1
    if problems:
        print("\nPublished pages still carry book citations or milestone codes:")
        print("\n".join(f"  {p}" for p in problems))
        return 1

    merge_search(sites)
    pages = docs_list(sites)
    llms = SITE / "llms.txt"
    text = llms.read_text(encoding="utf-8")
    if DOCS_START not in text or DOCS_END not in text:
        print("llms.txt has lost its docs pages markers")
        return 1
    new = text[:text.index(DOCS_START)] + pages + text[text.index(DOCS_END) + len(DOCS_END):]
    for gz in OUT.rglob("sitemap.xml.gz"):
        gz.unlink()
    print(f"built {len(list((OUT / 'hub').rglob('*.html')))} pages into {OUT / 'hub'}")
    if check:
        return 0

    for child in DOCS.iterdir() if DOCS.exists() else []:
        if child.name == "assets":
            continue
        shutil.rmtree(child) if child.is_dir() else child.unlink()
    for child in (OUT / "hub").iterdir():
        dest = DOCS / child.name
        if child.is_dir():
            shutil.copytree(child, dest, dirs_exist_ok=True)
        else:
            shutil.copy2(child, dest)
    llms.write_text(new, encoding="utf-8")
    print(f"docs/ and llms.txt updated. Next: node scripts/check-site.mjs")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
