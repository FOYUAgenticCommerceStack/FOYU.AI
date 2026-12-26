"""Shared helpers for every FOYU docs site (hub, Magister, Pay, Bridge, Trust).

The canonical copy lives in the foyu.ai repository at docs-src/shared/foyu_docs.py. Each product repository keeps an
identical copy at docs-site/shared/foyu_docs.py so it can build its own site on its own; the foyu.ai build
(docs-src/build.py) refuses to publish if a copy differs. Change the canonical copy, then copy it over.

What it does:
- rest_reference(): the API reference page, one block per operation: what it does, its parameters and body on the
  left; a request in curl, Node and Python and the recorded answer on the right. The examples are the real requests
  and answers each repository records from its test suite (x-example and the media types' example).
- scrub(): removes private fields from examples (take rates, revenue shares) and FOYU's own fee lines.
- public_text(): removes book citations (Vol I to Vol V, with tables, sections and pages) and internal milestone
  codes (M3, W1-6, Wave B, ...) from a page, which belong in the repositories, not on the public site.
"""

from __future__ import annotations

import json
import posixpath
import re

METHODS = ("get", "post", "put", "patch", "delete")

# ----------------------------------------------------------------------------------------------- privacy

PRIVATE_FIELDS = {
    "takeRateBps", "netTakeRateBps", "revenueShareBps", "partnerShare", "partnerShareMinor", "share",
    "merchantNetMinor", "applicationFeeMinor", "split", "foyuFeeNetMinor", "platformFeeMinor", "shareTotal",
}
PRIVATE_FEE_KINDS = {"foyu_take_rate"}


def scrub(value):
    """A copy of an example with private fields, FOYU's own fee lines and ledger postings left out."""
    if isinstance(value, list):
        return [scrub(v) for v in value if not (isinstance(v, dict) and v.get("kind") in PRIVATE_FEE_KINDS)]
    if isinstance(value, dict):
        out = {k: scrub(v) for k, v in value.items() if k not in PRIVATE_FIELDS}
        lines = value.get("lines")
        if isinstance(lines, list) and any(isinstance(x, dict) and "account" in x for x in lines):
            # A ledger entry's postings split FOYU's fee between FOYU and its partners: the entry is shown without them.
            out.pop("lines", None)
        return out
    return value


def clean_spec(node):
    """A published OpenAPI document made public in place: examples scrubbed, summaries and descriptions without
    citations or milestone codes, and no internal x-since markers."""
    if isinstance(node, dict):
        node.pop("x-since", None)
        for k, v in list(node.items()):
            if k in ("example", "x-example"):
                node[k] = scrub(v)
            elif k == "examples" and isinstance(v, dict):
                node[k] = {n: scrub(e) for n, e in v.items()}
            elif k in ("summary", "description") and isinstance(v, str):
                node[k] = public_text(v).strip()
            else:
                clean_spec(v)
    elif isinstance(node, list):
        for v in node:
            clean_spec(v)
    return node


# ----------------------------------------------------------------------------------------------- public text

# "(Vol II Table 8, p.12 / PDF 14)", "Vol I Eq. (16)", "(Vol II §36.3)" and the like.
_VOL = r"Vol(?:ume)?\.?\s+(?:I{1,3}|IV|V)\b(?:[^()\n]{0,80}?(?:p\.\s?\d+(?:\s*/\s*PDF\s*\d+)?|Table\s+\d+[A-Za-z]?|§\s?[\d.]+|Eq\.\s*\(\d+\)|Proposition\s+[\d.]+|Fig(?:ure)?\.?\s*\d+))*"
_VOL_PAREN = re.compile(r"\s*\((?:see\s+)?" + _VOL + r"[^()\n]*\)")
_VOL_TAIL = re.compile(r"(?:,|;)\s*" + _VOL)
# Any mention left after that is in a sentence and needs rewording by hand: leftovers() lists them.
_VOL_ANY = re.compile(r"\bVol(?:ume)?\.?\s+(?:I{1,3}|IV|V)\b")
# Milestone and wave codes: "(M5)", "M7:", "(W1-6)", "Wave B", "ship-w4".
_MILESTONE_PAREN = re.compile(r"\s*\((?:M\d{1,2}|W\d(?:-\d+)?|Wave [A-D]|v0\.\d)(?:[,;/ ]+(?:M\d{1,2}|W\d(?:-\d+)?|Wave [A-D]))*\)")
_MILESTONE_LEAD = re.compile(r"(?<![\w-])(?:M\d{1,2}|W\d(?:-\d+)?)\s*:\s+")
_MILESTONE_HEAD = re.compile(r"^(#{1,6} .*?)[ \t]*\((?:M\d{1,2}|W\d(?:-\d+)?)\)[ \t]*$", re.M)
_MILESTONE_ANY = re.compile(r"(?<![\w/.-])(?:M\d{1,2}|W\d-\d+|Wave [A-E])(?![\w/.-])")
# A bracket that names a milestone anywhere in it: "(milestone M1 of the v1.0 plan)", "(Mini-Store M7)".
_MILESTONE_IN_PAREN = re.compile(r"\s*\([^()\n]*?(?<![\w/.-])(?:M\d{1,2}|W\d-\d+|Wave [A-E])(?![\w/.-])[^()\n]*\)")
_WAVE_HEAD = re.compile(r"^(#{1,6} )Wave [A-E]:[ \t]*(\w)", re.M)
# A list item or line that starts with a milestone: "- M9 Hardening: ...", "M10 wip: load test", "W1-6 fix: ...".
_MILESTONE_ITEM = re.compile(
    r"^([ \t]*(?:[-*+][ \t]+)?)(?:wip[ \t]+)?(?:M\d{1,2}|W\d(?:-\d+)?)"
    r"(?:[ \t]+(?:part[ \t]+\d+|wip|work in progress|fix|docs))?[ \t]*:?[ \t]*",
    re.M | re.I,
)
# "Sources: Vol II ..." to the end of its paragraph: a list of citations, with nothing a reader needs.
_SOURCES = re.compile(r"(?:^|(?<=[.)] ))Sources?:[^\n]*(?:\n(?![ \t]*\n)(?![ \t]*[#|>-])[^\n]*)*", re.M)
_FENCE = re.compile(r"(```.*?```|`[^`\n]+`)", re.S)


# The product repositories are private: a link into one would open a 404 for every reader outside the team.
_PRIVATE_REPO_LINK = re.compile(
    r"\[([^\]]*)\]\(https://github\.com/FOYU[A-Za-z]*/(?:FOYU[-_](?:POC|MAGISTER|MAESTRO|PAY|BRIDGE|TRUST)|Landing-Page-3)[^)\s]*\)", re.I
)


def public_text(markdown: str) -> str:
    """Book citations and milestone codes removed, and links into private repositories turned into plain text,
    outside code."""
    markdown = _PRIVATE_REPO_LINK.sub(lambda m: m.group(1), markdown)
    parts = _FENCE.split(markdown)
    for i in range(0, len(parts), 2):
        t = parts[i]
        t = _MILESTONE_HEAD.sub(r"\1", t)
        t = _SOURCES.sub(lambda m: "" if _VOL_ANY.search(m.group(0)) else m.group(0), t)
        t = _VOL_PAREN.sub("", t)
        t = _VOL_TAIL.sub("", t)
        t = _MILESTONE_PAREN.sub("", t)
        t = _MILESTONE_IN_PAREN.sub("", t)
        t = re.sub(r"\s*\(J\d+-\d+\)|[;,]\s*J\d+-\d+(?=\))", "", t)  # journey codes
        t = _WAVE_HEAD.sub(lambda m: m.group(1) + m.group(2).upper(), t)
        t = _MILESTONE_ITEM.sub(lambda m: m.group(1) + "\x00", t)
        t = re.sub("\x00([a-z])", lambda m: m.group(1).upper(), t).replace("\x00", "")
        t = re.sub(r"^[ \t]*[-*+][ \t]*$\n?", "", t, flags=re.M)  # a list item left empty
        t = _MILESTONE_LEAD.sub("", t)
        t = re.sub(r"\(\s*[,;]?\s*\)", "", t)
        t = re.sub(r"[ \t]+([.,;:])", r"\1", t)
        parts[i] = t
    return "".join(parts)


def leftovers(markdown: str) -> list[str]:
    """Citations or milestone codes that public_text() could not take out safely (inside a sentence)."""
    found = []
    for i, part in enumerate(_FENCE.split(public_text(markdown))):
        if i % 2:
            continue
        for line in part.splitlines():
            if _VOL_ANY.search(line) or _MILESTONE_ANY.search(line):
                found.append(line.strip())
    return found


# ----------------------------------------------------------------------------------------------- reference


def _cell(text) -> str:
    return " ".join(str(text or "").split()).replace("|", "\\|")


def _anchor(op: dict, method: str, path: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", (op.get("operationId") or f"{method}-{path}").lower()).strip("-")


def _type(schema: dict | None) -> str:
    if not schema:
        return ""
    if "$ref" in schema:
        name = schema["$ref"].rsplit("/", 1)[-1]
        return f"[{name}](#schema-{name.lower()})"
    if "const" in schema:
        return f"`{json.dumps(schema['const'])}`"
    if "enum" in schema:
        return " · ".join(f"`{v}`" for v in schema["enum"])
    t = schema.get("type")
    if isinstance(t, list):
        t = " or ".join(t)
    if t == "array":
        return f"array of {_type(schema.get('items')) or 'any'}"
    for key in ("oneOf", "anyOf", "allOf"):
        if key in schema:
            return " and ".join(_type(s) for s in schema[key]) if key == "allOf" else " or ".join(_type(s) for s in schema[key])
    fmt = schema.get("format")
    return f"{t} ({fmt})" if t and fmt else (t or "object")


def _json(value) -> str:
    return json.dumps(value, indent=2, ensure_ascii=False)


def _py(value, level: int = 0) -> str:
    """A Python literal for a JSON value, laid out like json.dumps(indent=2)."""
    pad, inner = "    " * level, "    " * (level + 1)
    if isinstance(value, dict):
        if not value:
            return "{}"
        return "{\n" + ",\n".join(f"{inner}{json.dumps(k)}: {_py(v, level + 1)}" for k, v in value.items()) + f",\n{pad}}}"
    if isinstance(value, list):
        if not value:
            return "[]"
        return "[\n" + ",\n".join(f"{inner}{_py(v, level + 1)}" for v in value) + f",\n{pad}]"
    if value is True:
        return "True"
    if value is False:
        return "False"
    if value is None:
        return "None"
    return json.dumps(value, ensure_ascii=False)


def _indent(text: str, n: int = 4) -> str:
    pad = " " * n
    return "\n".join(pad + line if line else line for line in text.splitlines())


def code_samples(method: str, path: str, example: dict, body, env_url: str, env_key: str, needs_key: bool, idem: bool, base_url: str | None = None) -> list[str]:
    """Tabs with the same request in curl, Node and Python. With base_url the address is written out; otherwise it is
    read from the environment variable env_url."""
    url_path = example.get("path") or path
    query = example.get("query")
    if query:
        url_path += "?" + "&".join(f"{k}={v}" for k, v in query.items())
    m = method.upper()
    has_body = body is not None
    body_compact = json.dumps(body, ensure_ascii=False, separators=(",", ":")) if has_body else ""

    curl = [f"curl -X {m} \"{base_url}{url_path}\"" if base_url else f"curl -X {m} \"${env_url}{url_path}\""]
    if needs_key:
        curl.append(f"  -H \"Authorization: Bearer ${env_key}\"")
    if idem:
        curl.append("  -H \"Idempotency-Key: $(date +%s)-$RANDOM\"")  # uuidgen is missing on many machines
    if has_body:
        curl.append("  -H \"Content-Type: application/json\"")
        curl.append("  -d '" + body_compact.replace("'", "'\\''") + "'")
    curl_text = " \\\n".join(curl)

    headers_js = []
    if needs_key:
        headers_js.append(f"    Authorization: `Bearer ${{process.env.{env_key}}}`,")
    if idem:
        headers_js.append("    \"Idempotency-Key\": crypto.randomUUID(),")
    if has_body:
        headers_js.append("    \"Content-Type\": \"application/json\",")
    node_url = f"\"{base_url}{url_path}\"" if base_url else f"`${{process.env.{env_url}}}{url_path}`"
    node = [f"const res = await fetch({node_url}, {{", f"  method: \"{m}\","]
    if headers_js:
        node += ["  headers: {", *headers_js, "  },"]
    if has_body:
        node.append("  body: JSON.stringify(" + _json(body).replace("\n", "\n  ") + "),")
    node += ["});", "if (!res.ok) throw new Error(`${res.status}: ${await res.text()}`);"]
    node.append("console.log(await res.json());" if m != "DELETE" else "")
    node_text = "\n".join(line for line in node if line)

    headers_py = []
    if needs_key:
        headers_py.append(f"        \"Authorization\": f\"Bearer {{os.environ['{env_key}']}}\",")
    if idem:
        headers_py.append("        \"Idempotency-Key\": str(uuid.uuid4()),")
    mods = (["os"] if (needs_key or not base_url) else []) + (["uuid"] if idem else [])
    imports = (f"import {', '.join(mods)}\n\n" if mods else "") + "import requests\n"
    py_url = f"    \"{base_url}{url_path}\"," if base_url else f"    f\"{{os.environ['{env_url}']}}{url_path}\","
    py = [imports, f"res = requests.{method}(", py_url]
    if headers_py:
        py += ["    headers={", *headers_py, "    },"]
    if has_body:
        py.append("    json=" + _py(body, 1) + ",")
    py += ["    timeout=10,", ")", "res.raise_for_status()"]
    if m != "DELETE":
        py.append("print(res.json())")
    py_text = "\n".join(py)

    return [
        '=== "curl"',
        "",
        _indent("```bash\n" + curl_text + "\n```"),
        "",
        '=== "Node"',
        "",
        _indent("```js\n" + node_text + "\n```"),
        "",
        '=== "Python"',
        "",
        _indent("```python\n" + py_text + "\n```"),
        "",
    ]


def rest_reference(spec: dict, *, title: str, intro: list[str], env_url: str, env_key: str, tag_text: dict | None = None, base_url: str | None = None) -> str:
    """The API reference page in the two-column layout. `spec` is the public spec (private routes already gone)."""
    comps = spec.get("components", {})
    params = comps.get("parameters", {})
    responses = comps.get("responses", {})
    tag_text = tag_text or {}
    out = [f"# {title}", "", *intro, ""]
    by_tag: dict[str, list[tuple[str, str, dict]]] = {t["name"]: [] for t in spec.get("tags", [])}
    for path, item in spec["paths"].items():
        for method in METHODS:
            op = item.get(method)
            if op:
                for tag in op.get("tags", ["Other"]):
                    by_tag.setdefault(tag, []).append((method, path, op))
    for tag in spec.get("tags", []):
        ops = by_tag.get(tag["name"]) or []
        if not ops:
            continue
        out += [f"## {tag['name']}", ""]
        desc = tag_text.get(tag["name"]) or tag.get("description")
        if desc:
            out += [_cell(desc), ""]
        for method, path, op in ops:
            anchor = _anchor(op, method, path)
            out += [f"### {_cell(op.get('summary') or op.get('operationId'))} {{ #{anchor} }}", ""]
            out += ['<div class="api-op" markdown>', "", '<div class="api-op__text" markdown>', ""]
            out += [f'<p class="api-route"><span class="api-method api-method--{method}">{method.upper()}</span> <code>{path}</code></p>', ""]
            if op.get("description"):
                out += [op["description"].strip(), ""]
            scopes = op.get("x-scopes") or [s for sec in op.get("security", []) for v in sec.values() for s in v]
            if scopes:
                out += ["**Scopes:** " + " or ".join(f"`{s}`" for s in scopes), ""]
            plist = []
            for p in op.get("parameters", []):
                if "$ref" in p:
                    p = params.get(p["$ref"].rsplit("/", 1)[-1], {})
                if p:
                    plist.append(p)
            if plist:
                # A list, not a table: it stays readable in the narrow text column (Stripe's layout).
                out += ['<p class="api-label">Parameters</p>', "", '<div class="api-params" markdown>', ""]
                for p in plist:
                    meta = " · ".join(x for x in (_type(p.get("schema")), p.get("in"), "required" if p.get("required") else "optional") if x)
                    line = f"- `{p.get('name')}` <span class=\"api-param__meta\">{meta}</span>"
                    desc = _cell(p.get("description"))
                    out.append(line + (f"<br>{desc}" if desc else ""))
                out += ["", "</div>", ""]
            media = op.get("requestBody", {}).get("content", {}).get("application/json", {})
            if media.get("schema"):
                out += [f'<p class="api-label">Request body</p>', ""]
                body_schema = media["schema"]
                if "$ref" in body_schema:
                    body_schema = comps.get("schemas", {}).get(body_schema["$ref"].rsplit("/", 1)[-1], {})
                props = body_schema.get("properties") if isinstance(body_schema, dict) else None
                if isinstance(props, dict) and props:
                    req = set(body_schema.get("required", []))
                    lead = f"An object of type {_type(media['schema'])}:" if "$ref" in media["schema"] else "An object with these fields:"
                    out += [lead, "", '<div class="api-params" markdown>', ""]
                    for f, fs in props.items():
                        fs = fs if isinstance(fs, dict) else {}
                        meta = " · ".join(x for x in (_type(fs), "required" if f in req else "optional") if x)
                        desc = _cell(fs.get("description"))
                        out.append(f"- `{f}` <span class=\"api-param__meta\">{meta}</span>" + (f"<br>{desc}" if desc else ""))
                    out += ["", "</div>", ""]
                else:
                    out += [_type(media["schema"]), ""]
            rows = []
            for code, resp in op.get("responses", {}).items():
                if "$ref" in resp:
                    resp = responses.get(resp["$ref"].rsplit("/", 1)[-1], {})
                content = resp.get("content") or {}
                schema = content.get("application/json", {}).get("schema") or content.get("application/problem+json", {}).get("schema")
                rows.append(f"| {code} | {_cell(resp.get('description'))} | {_type(schema)} |")
            if rows:
                out += ['<p class="api-label">Responses</p>', "", "| Status | Meaning | Body |", "|---|---|---|", *rows, ""]
            out += ["</div>", "", '<div class="api-op__code" markdown>', ""]
            out += example_block(spec, method, path, op, env_url, env_key, base_url)
            out += ["</div>", "", "</div>", ""]
    schemas = comps.get("schemas", {})
    if schemas:
        out += ["## Objects", "", "The objects that requests and answers are made of.", ""]
        for name in sorted(schemas):
            s = schemas[name]
            out += [f"### {name} {{ #schema-{name.lower()} }}", ""]
            if s.get("description"):
                out += [_cell(s["description"]), ""]
            props = s.get("properties")
            if isinstance(props, dict) and props:
                req = set(s.get("required", []))
                out += ["| Field | Type | Required | Description |", "|---|---|---|---|"]
                for f, fs in props.items():
                    fs = fs if isinstance(fs, dict) else {}
                    out.append(f"| `{f}` | {_type(fs)} | {'yes' if f in req else 'no'} | {_cell(fs.get('description'))} |")
                out.append("")
            else:
                out += [f"Type: {_type(s)}", ""]
    return "\n".join(out) + "\n"


def example_block(spec: dict, method: str, path: str, op: dict, env_url: str, env_key: str, base_url: str | None = None) -> list[str]:
    """One operation's request in curl, Node and Python, then the answer it gave."""
    comps = spec.get("components", {})
    plist = [comps.get("parameters", {}).get(p["$ref"].rsplit("/", 1)[-1], {}) if "$ref" in p else p for p in op.get("parameters", [])]
    media = op.get("requestBody", {}).get("content", {}).get("application/json", {})
    out: list[str] = []
    ex = op.get("x-example")
    if ex:
        def _has_example(code: str) -> bool:
            return "example" in (((op.get("responses", {}).get(code) or {}).get("content") or {}).get("application/json") or {})

        twos = [c for c in op.get("responses", {}) if c.startswith("2")]
        status = str(ex.get("status") or next((c for c in twos if _has_example(c)), twos[0] if twos else "200"))
        needs_key = bool(op.get("security", spec.get("security", [])))
        idem = any((p.get("name") == "Idempotency-Key") for p in plist)
        body = scrub(media.get("example")) if "example" in media else None
        out += code_samples(method, path, ex, body, env_url, env_key, needs_key, idem, base_url)
        answer = ((op.get("responses", {}).get(status) or {}).get("content") or {}).get("application/json", {})
        if "example" in answer:
            out += [f'<p class="api-answer">Answer <code>{status}</code></p>', ""]
            out += ["```json", _json(scrub(answer["example"])), "```", ""]
        elif ex.get("built_from_schema"):
            out += ['<p class="api-answer">Answer</p>', "", "No example answer for this route. The Responses table lists each status.", ""]
        else:
            out += [f'<p class="api-answer">Answer <code>{status}</code></p>', "", "No body.", ""]
    else:
        out += ["No recorded example for this route.", ""]
    return out


_SNIPPET = re.compile(r"<!--\s*api:\s*([A-Za-z0-9_]+)\s*-->")


def expand_api_snippets(markdown: str, spec: dict, *, env_url: str, env_key: str, base_url: str | None = None, reference: str = "reference/rest.md") -> str:
    """Replace <!-- api: operationId --> in a guide with that operation's request and recorded answer, taken from the
    same public spec as the reference, so a guide's code can never drift from the API. `reference` is the path from
    the guide to the reference page, as a Markdown link would write it."""
    ops = {}
    for path, item in spec.get("paths", {}).items():
        for method in METHODS:
            op = item.get(method)
            if op and op.get("operationId"):
                ops[op["operationId"]] = (method, path, op)

    def one(m: re.Match) -> str:
        found = ops.get(m.group(1))
        if not found:
            raise KeyError(f"guide names operation {m.group(1)}, which is not in the public spec")
        method, path, op = found
        anchor = _anchor(op, method, path)
        head = [f'<span class="api-method api-method--{method}">{method.upper()}</span> `{path}` · '
                f"[reference]({reference}#{anchor})", '{ .api-route }', ""]
        return "\n".join(head + example_block(spec, method, path, op, env_url, env_key, base_url))

    return _SNIPPET.sub(one, markdown)


_RUN = re.compile(r"<!--\s*run:\s*([\w./-]+)\s*-->")


def expand_run_scripts(markdown: str, root) -> str:
    """Replace <!-- run: examples/guides/x.mjs --> in a guide with that script, whole, folded under its name. CI runs
    the same file, so what a reader copies is what was tested. `root` is the repository's folder (a Path)."""

    def one(m: re.Match) -> str:
        name = m.group(1)
        lang = {"mjs": "js", "py": "python", "sh": "bash"}.get(name.rsplit(".", 1)[-1], "")
        code = (root / name).read_text(encoding="utf-8").rstrip()
        return f'??? example "The whole script: {name}"\n\n' + _indent(f"```{lang}\n{code}\n```")

    return _RUN.sub(one, markdown)


# ----------------------------------------------------------------------------------------------- page helpers

_LINK = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)(\s+\"[^\"]*\")?\)")


def unpublished_links(markdown: str, src_uri: str, published: set[str]) -> str:
    """Turn a link to a file that is not on the site (source code, internal notes) into plain text, and drop an
    image that is not published, so no page points at something a reader cannot open."""
    here = posixpath.dirname(src_uri)

    def fix(m: re.Match) -> str:
        bang, text, url = m.group(1), m.group(2), m.group(3)
        if re.match(r"^(https?:|mailto:|#)", url):
            return m.group(0)
        target = url.split("#", 1)[0]
        resolved = posixpath.normpath(posixpath.join(here, target)) if target else src_uri
        if resolved in published:
            return m.group(0)
        return "" if bang else text

    return _LINK.sub(fix, markdown)


def mermaid_script(output: str, page_url: str, path: str) -> str:
    """Load a self-hosted Mermaid (path relative to the site root) only on pages with a diagram."""
    if 'class="mermaid"' not in output:
        return output
    depth = len([part for part in page_url.split("/") if part])
    return output.replace("</head>", f'<script src="{"../" * depth}{path}"></script></head>', 1)


# ----------------------------------------------------------------------------------------------- changelog

_INTERNAL_ITEM = re.compile(r"^[-*][ \t]+(?:Merge\b|Wip\b|Wave [A-E] deep-tech builds|Docs and coverage ratchet\b|Gitleaks: carry\b)", re.I)
_ITEM_LEAD = re.compile(r"^([-*][ \t]+)(?:Ship[ \t]+)?(?:Wave[ \t]+[A-E\d]+|W\d+)(?:[ \t]+\w+)?:[ \t]*(\w)")
_ITEM_CODE = re.compile(r"[ \t]*\((?:J\d+-G\d+|gap \d+)\)")


def public_changelog(markdown: str) -> str:
    """The changelog for readers outside the team: internal build-wave entries are left out, wave and work-item
    codes are taken off the rest, and links to pull requests are left to unpublished_links()."""
    out = []
    for line in markdown.split("\n"):
        if _INTERNAL_ITEM.match(line):
            continue
        line = _ITEM_LEAD.sub(lambda m: m.group(1) + m.group(2).upper(), line)
        out.append(_ITEM_CODE.sub("", line))
    return "\n".join(out)
