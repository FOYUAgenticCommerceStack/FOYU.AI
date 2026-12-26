"""MkDocs hooks for the docs hub at foyu.ai/docs.

1. Generate the Platform API reference (api/reference.md) from platform-openapi.json, a snapshot of
   https://foyu.ai/api/v1/openapi.json that `python docs-src/build.py --refresh-platform` updates. Admin and review
   routes are left out. Each answer is the one the spec carries, recorded by the platform's own tests; answers read
   live from the open routes (platform-examples.json, written by the same command) are shown as they came back.
2. Generate the error list (api/errors.md) from the same spec: its x-error-codes, with each code's statuses and routes.
3. Show a script from docs-src/hub/examples in full where a page says <!-- file: examples/x.mjs -->.
4. Use the shared helpers in docs-src/shared/foyu_docs.py, the same ones every product site uses.
"""

from __future__ import annotations

import copy
import json
import re
import sys
from pathlib import Path

from mkdocs.structure.files import File

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "shared"))
import foyu_docs  # noqa: E402

SPEC = HERE / "platform-openapi.json"
EXAMPLES = HERE / "platform-examples.json"
METHODS = foyu_docs.METHODS
PRIVATE_TAGS = {"Admin"}
# /demo is the developer console's own sandbox call: it takes the console's session cookie, not a token.
PRIVATE_PREFIXES = ("/v1/admin/", "/v1/review/", "/demo")


def _example_from_schema(schema: dict | None, comps: dict, depth: int = 0):
    """A small, valid-looking body from a schema: its own example, else the first enum value, else a placeholder."""
    if not schema or depth > 4:
        return None
    if "$ref" in schema:
        return _example_from_schema(comps.get("schemas", {}).get(schema["$ref"].rsplit("/", 1)[-1]), comps, depth + 1)
    if "example" in schema:
        return schema["example"]
    if "enum" in schema:
        return schema["enum"][0]
    t = schema.get("type")
    if t == "object" or "properties" in schema:
        props = schema.get("properties") or {}
        req = schema.get("required") or list(props)[:2]
        return {k: _example_from_schema(props[k], comps, depth + 1) for k in req if k in props}
    if t == "array":
        item = _example_from_schema(schema.get("items"), comps, depth + 1)
        return [] if item is None else [item]
    if t == "integer":
        return 1
    if t == "number":
        return 1
    if t == "boolean":
        return True
    fmt = schema.get("format")
    return {"email": "you@example.com", "date-time": "2026-12-20T00:00:00Z", "uri": "https://example.com"}.get(fmt, "string")


def _who(op: dict) -> str:
    """Who can call a route, in words, from its security list. An empty list means the route says so itself."""
    if op.get("security") == []:
        return ""
    ways = {name for need in op.get("security") or [] for name in need}
    if "developerKey" in ways:
        return "**Sign-in:** a signed-in developer or a developer API key."
    if "session" in ways:
        return "**Sign-in:** a signed-in person's token."
    return "**Sign-in:** none."


def public_platform_spec() -> dict:
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    recorded = json.loads(EXAMPLES.read_text(encoding="utf-8")).get("examples", {}) if EXAMPLES.exists() else {}
    comps = spec.get("components", {})
    paths = {}
    for path, item in spec["paths"].items():
        if path.startswith(PRIVATE_PREFIXES):
            continue
        kept = {}
        for method in METHODS:
            op = item.get(method)
            if not op or set(op.get("tags", [])) & PRIVATE_TAGS:
                continue
            op = copy.deepcopy(op)
            key = f"{method.upper()} {path}"
            rec = recorded.get(key)
            if rec:
                op["x-example"] = {"path": path, "status": rec["status"]}
                ok = op.setdefault("responses", {}).setdefault(str(rec["status"]), {"description": "OK"})
                ok.setdefault("content", {}).setdefault("application/json", {})["example"] = rec["response"]
            else:
                others = _one_answer(op)
                answered = next((c for c, r in op.get("responses", {}).items() if c.startswith("2")
                                 and "example" in ((r.get("content") or {}).get("application/json") or {})), None)
                op["x-example"] = {"path": path, "status": answered} if answered else {"path": path, "built_from_schema": True}
                media = op.get("requestBody", {}).get("content", {}).get("application/json")
                if media and "example" not in media:
                    media["example"] = _example_from_schema(media.get("schema"), comps)
            op["description"] = f"{_who(op)}\n\n{op.get('description', '')}".strip()
            if not rec and others:
                op["description"] += others
            kept[method] = op
        if kept:
            paths[path] = kept
    spec["paths"] = paths
    spec["tags"] = [t for t in spec.get("tags", []) if t["name"] not in PRIVATE_TAGS]
    return spec


def reference_markdown() -> str:
    spec = public_platform_spec()
    info = spec.get("info", {})
    intro = [
        f"API version {info.get('version', '')} · OpenAPI {spec.get('openapi', '')} · "
        "[download the OpenAPI file](/api/v1/openapi.json)",
        "",
        "Every route is under `https://foyu.ai/api`. Routes that need sign-in take the token from "
        "[`auth/start`](index.md#basics) as `Authorization: Bearer <token>`; developer routes also take a developer "
        "API key. Amounts are integers in minor units. Admin and review routes are not listed. "
        "[Every error code](errors.md) has its own page, and [Versions](versions.md) says what can change.",
        "",
        "Each route shows the same request in curl, Node and Python, and an answer recorded when the API was tested. "
        "`…` stands for a secret or a long value.",
    ]
    md = foyu_docs.rest_reference(spec, title="Platform API reference", intro=intro, env_url="", env_key="FOYU_TOKEN",
                                  base_url="https://foyu.ai/api")
    return foyu_docs.public_text(md)


RETRY = {"no": "No", "wait": "Yes, after a pause", "new_call": "One step earlier"}
_CODE = re.compile(r"\b[a-z][a-z0-9]*(?:_[a-z0-9]+)*\b")


def _statuses(spec: dict) -> dict[str, set[str]]:
    """Which HTTP statuses each error code comes with, read from the routes' answers."""
    known, seen = spec["x-error-codes"], {}
    for item in spec["paths"].values():
        for op in item.values():
            for status, r in (op.get("responses", {}) if isinstance(op, dict) else {}).items():
                if not status.startswith(("4", "5")):
                    continue
                # "code_a or code_b: words", "code_a (words), code_b" and "text. Also: code_a, code_b" all name codes.
                for word in _CODE.findall(r.get("description", "")):
                    if word in known and ("_" in word or word in ("busy", "stopped")):
                        seen.setdefault(word, set()).add(status)
    return seen


# Codes any route can give before it looks at the request, so no single route lists them.
_EVERYWHERE = {"invalid_json": "400", "too_large": "413", "method_not_allowed": "405", "not_found": "404", "bridge_unreachable": "503",
               "email_invalid": "400", "manifest_too_large": "413", "name_taken": "409", "connection_expired": "403",
               "owner_must_approve": "202", "magister_unavailable": "502"}


def errors_markdown() -> str:
    """api/errors.md: the words come from examples/errors.md, the tables from the spec."""
    spec = public_platform_spec()
    codes, statuses = spec["x-error-codes"], _statuses(spec)
    groups: dict[str, list[str]] = {}
    for code, e in codes.items():
        status = " ".join(f"`{s}`" for s in sorted(statuses.get(code) or {_EVERYWHERE.get(code)} - {None}))
        if not status:  # only an admin or review route gives it, and those are not in the public reference
            continue
        groups.setdefault(e["group"], []).append(
            f"| `{code}` {{ #{code} }} | {status} | {foyu_docs._cell(e['means'])} {foyu_docs._cell(e['do'])} | {RETRY[e['retry']]} |")
    out = []
    for name, rows in groups.items():
        out += [f"### {name}", "", "| Code | Status | What it means and what to do | Try again? |", "|---|---|---|---|", *rows, ""]
    page = (HERE / "examples" / "errors.md").read_text(encoding="utf-8")
    return foyu_docs.public_text(page.replace("<!-- error tables -->", "\n".join(out)))


def _one_answer(op: dict) -> str:
    """A route whose answer changes with its status records one example of each. The first stands beside the request;
    the rest are returned as tabs, for the route's text."""
    for code, r in op.get("responses", {}).items():
        media = (r.get("content") or {}).get("application/json") or {}
        if code.startswith("2") and media.get("examples"):
            (_, first), *rest = media.pop("examples").items()
            media["example"] = first["value"]
            tabs = []
            for name, e in rest:
                body = json.dumps(e["value"], indent=2, ensure_ascii=False).replace("\n", "\n    ")
                tabs.append(f'=== "{name}"\n\n    ```json\n    {body}\n    ```')
            return "\n\nThe answer also comes with these statuses:\n\n" + "\n\n".join(tabs) if tabs else ""
    return ""


_FILE = re.compile(r"<!--\s*file:\s*(examples/[\w.-]+)\s*-->")


def on_page_markdown(markdown, page, config, files):
    def one(m: re.Match) -> str:
        code = (HERE / m.group(1)).read_text(encoding="utf-8").rstrip()
        return f"```js\n{code}\n```"

    return _FILE.sub(one, markdown)


def on_files(files, config):
    for uri, content in (("api/reference.md", reference_markdown()), ("api/errors.md", errors_markdown())):
        old = files.get_file_from_path(uri)
        if old:
            files.remove(old)
        files.append(File.generated(config, uri, content=content))
    return files

