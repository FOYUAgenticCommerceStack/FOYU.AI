---
title: Onboard a script or CI job
description: Run the docs and sandbox tools with no account, then use a developer API key from a script or a CI job, with no person at the keyboard.
---

# Onboard a script or CI job

A script has no passkey, so it uses a developer API key. You can start before you have one.

## 1. Try it with no account { #no-account }

Four tools answer with no key: docs search, the API reference, the sandbox and the manifest check. This one checks an agent manifest:

```bash
curl -s "https://foyu.ai/developers/mcp?tools=check_agent_manifest" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"check_agent_manifest","arguments":{"manifest":{"name":"price-watcher","actions":["watch_price"],"result":{"type":"alert"}}}}}'
```

It worked when the answer holds `"valid":true`. If not, `problems` says what to change.

There is one manifest format, and this check, the submit route and the Agent Store all use it: the [`AgentManifest` schema](https://github.com/FOYUAgenticCommerceStack/foyu-schemas/blob/main/json/agent-manifest.schema.json), with an [example](https://github.com/FOYUAgenticCommerceStack/foyu-schemas/blob/main/examples/agent-manifest.json). A field the format does not know is refused, not ignored.

## 2. Get a key { #key }

1. Ask for an invitation: [register your interest](/business/developers/register-interest).
2. Sign in to the [developer console](/developers/app/) with the invited email and open [**API keys**](/developers/app/#home/keys).
3. Name the key, tick what it may do, and choose **Make key**. The secret (`fyk_test_…`) is shown once. You can have five active keys.

| Scope | What it opens |
|---|---|
| `directory:read` | The directory of listed agents |
| `agents:read` | Your own agents, their tests and the gap cards |
| `agents:write` | Submit and withdraw your agents |
| `tools:read` | Your Commerce Tools connections: list, read and see past calls |
| `tools:write` | Writes through a connection you signed; the policy engine decides each one |
| `store:read` | The Agent Store |

Keep the secret in your CI provider's secret store, never in the repository.

## 3. Make your first call { #first-call }

```bash
export FOYU_API_KEY=<your key>
curl -s https://foyu.ai/api/v1/developer/directory \
  -H "Authorization: Bearer $FOYU_API_KEY"
```

It worked when the answer starts with `{"ok":true,"agents":[`.

The same key opens the read and try tools of the developer MCP server:

```bash
curl -s https://foyu.ai/developers/mcp \
  -H "Authorization: Bearer $FOYU_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

## 4. Put it in CI { #ci }

A GitHub Actions job that stops a pull request when the agent manifest is not valid. It needs no key:

```yaml
name: agent-manifest
on: pull_request
permissions:
  contents: read
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Check manifest.json
        run: |
          jq -n --slurpfile m manifest.json \
            '{jsonrpc:"2.0",id:1,method:"tools/call",params:{name:"check_agent_manifest",arguments:{manifest:$m[0]}}}' \
          | curl -sf "https://foyu.ai/developers/mcp?tools=check_agent_manifest" \
              -H "Content-Type: application/json" \
              -H "Accept: application/json, text/event-stream" -d @- \
          | jq -e '.result.structuredContent | if .valid then "valid" else (.problems | halt_error) end'
```

For a step that needs the key, add `env: { FOYU_API_KEY: "${{ secrets.FOYU_API_KEY }}" }` to it.

## 5. Change something { #writes }

A key alone changes nothing in a store. Sign a connection once in the console under **Build**, then **Commerce Tools**: you choose the tool, what it may write and the caps, and sign with your passkey. After that a key with `tools:write` can use it:

```bash
curl -s https://foyu.ai/api/v1/developer/tools/call \
  -H "Authorization: Bearer $FOYU_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"connection":"tc_…","action":"stock.update","input":{"sku":"sbx-oat-1l","inStock":true},"idempotencyKey":"restock-oat-2026-12-24"}'
```

The answer's `decision.outcome` is `allow`, `ask` or `deny`. `ask` waits for you in the console. Sending the same idempotency key again never writes twice.

## Limits { #limits }

| Limit | Value |
|---|---|
| Calls with one key to the API | 120 a minute |
| Calls on the MCP server | 60 a minute |
| Too many | 429 with `slow_down`: wait the seconds in `Retry-After` |

## If something stops you { #help }

| You see | What to do |
|---|---|
| `key_invalid` | The key is wrong or was revoked. Make a new one. |
| `scope_missing` | The key lacks the scope that route needs. Make a key with it. |
| `route_not_for_keys` | That route needs a signed-in person. See the [reference](../api/reference.md). |
| Any other code | [Every error code and what to do next](../api/errors.md) |

## Next { #next }

- Clients for [TypeScript](https://github.com/FOYUAgenticCommerceStack/foyu-typescript) and [Python](https://github.com/FOYUAgenticCommerceStack/foyu-python), and [examples](https://github.com/FOYUAgenticCommerceStack/foyu-examples)
- [Every route a key can call](../api/reference.md)
