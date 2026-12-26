---
title: Platform API quickstart
description: The same actions the apps and the MCP servers use, for your own code. Try the sandbox, sign in, make a call and read the answer.
---

# Platform API quickstart

The same actions the apps and the MCP servers use, for your own code: search, propose, order, order status and limits.

## Base address and sign-in { #basics }

| | |
|---|---|
| Base address | `https://foyu.ai/api` |
| Sign-in | Bearer token from `POST /v1/auth/start`. Invited accounts only. |
| Reference | [Every route, with examples](reference.md) · [OpenAPI 3.1 file](/api/v1/openapi.json) |
| Errors | [Every error code and what to do next](errors.md) |
| Versions | [What can change, and what can't](versions.md) |

Sign in with an invited email. The first call sends a 6-digit code to that email; the second call sends the code back and answers with a token.

=== "curl"

    ```bash
    curl -s https://foyu.ai/api/v1/auth/start \
      -H "Content-Type: application/json" \
      -d '{"email":"you@example.com"}'
    # {"ok":true,"status":"code_sent"}

    curl -s https://foyu.ai/api/v1/auth/start \
      -H "Content-Type: application/json" \
      -d '{"email":"you@example.com","code":"123456"}'
    # {"ok":true,"status":"signed_in","token":"…"}
    ```

=== "Node"

    ```js
    const start = (body) =>
      fetch("https://foyu.ai/api/v1/auth/start", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      }).then((r) => r.json());

    await start({ email: "you@example.com" }); // { ok: true, status: "code_sent" }
    const { token } = await start({ email: "you@example.com", code: "123456" });
    ```

=== "Python"

    ```python
    import requests

    def start(body):
        return requests.post("https://foyu.ai/api/v1/auth/start", json=body, timeout=10).json()

    start({"email": "you@example.com"})  # {"ok": True, "status": "code_sent"}
    token = start({"email": "you@example.com", "code": "123456"})["token"]
    ```

The token lasts 7 days. There is no refresh: when it ends, calls answer `401 sign_in_required` and you sign in again.

An email that is not invited joins the waiting list. That call needs `"consent": true` next to the email and code; without it the answer is `400 consent_required`. It then answers `waitlist`, with a short-lived token that can only add a passkey. Accounts open from the waiting list.

## Make your first call { #first-call }

Ask for up to three ranked picks. Each pick carries the reasons it was chosen and a proposal id you would pass to an order.

=== "curl"

    ```bash
    curl -s https://foyu.ai/api/v1/shop/propose \
      -H "Authorization: Bearer $FOYU_TOKEN" \
      -H "Content-Type: application/json" \
      -d '{"intent":"a quiet desk fan under S$80"}'
    ```

=== "Node"

    ```js
    const res = await fetch("https://foyu.ai/api/v1/shop/propose", {
      method: "POST",
      headers: { Authorization: `Bearer ${process.env.FOYU_TOKEN}`, "Content-Type": "application/json" },
      body: JSON.stringify({ intent: "a quiet desk fan under S$80" }),
    });
    console.log(await res.json());
    ```

=== "Python"

    ```python
    import os

    import requests

    res = requests.post(
        "https://foyu.ai/api/v1/shop/propose",
        headers={"Authorization": f"Bearer {os.environ['FOYU_TOKEN']}"},
        json={"intent": "a quiet desk fan under S$80"},
        timeout=10,
    )
    print(res.json())
    ```

A shopper who has not signed limits yet gets `409 no_limits`: limits are signed with a passkey in the app, never through the API.

## Order a pick and follow it { #order }

Send the same words with the `proposalId` of the pick you want (`options[].proposal.id` in the answer above). The policy engine decides, and the answer is an order with a `status`:

```bash
curl -s https://foyu.ai/api/v1/shop/order \
  -H "Authorization: Bearer $FOYU_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"intent":"a quiet desk fan under S$80","proposalId":"prop_…"}'
```

| `order.status` | What it means | What you do |
|---|---|---|
| `instructed` | Placed | Nothing |
| `processing` | Allowed, still going through | Read `GET /v1/orders` until it changes |
| `needs_approval` | Only the shopper can say yes | Send them to `https://foyu.ai/app/confirm?order=<order.id>`, then read `GET /v1/orders` |
| `with_store` | The store looks at it first; nothing is paid yet | Read `GET /v1/orders` until it changes |
| `denied` | Outside the shopper's limits | Read `order.reasons`; don't send the same pick again |
| `rejected` | Allowed, but the payment partner or the store said no | Search again |
| `undone` | The shopper undid it in time; the payment was cancelled | Nothing |

`GET /v1/orders` answers with the last 50 orders. To follow an open order, read them again every 20 seconds. Asking more often shows nothing new: that is how often an open order is checked with Magister.

## Try the sandbox { #sandbox }

The sandbox ranks offers from fictional stores. Nothing is stored and nothing is bought.

**Without an account.** The developer MCP server answers its sandbox and docs tools with no sign-in:

```bash
curl -s "https://foyu.ai/developers/mcp?tools=sandbox_search" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"sandbox_search","arguments":{"request":"a quiet desk fan under 80"}}}'
```

The answer, recorded on 20 Dec 2026:

```text
Sandbox picks for "a quiet desk fan under 80" (fictional stores, nothing stored):
1. Black metal desk fan from brightcart, S$59.00, score 1.2153. Seller checked; 30-day returns
2. Retro desk fan from homecircuit, S$64.00, score 0.9778. Seller checked
3. Quiet electric kettle from Brewline, S$69.00, score 0.9301. Seller checked; 30-day returns
```

**In the developer console.** Signed in to the [developer console](/developers/app/), the Sandbox page runs the same ranking, tests your store rules against tricky agent requests and checks an agent manifest.

## Keys for scripts { #keys }

| Key | Who gets it | What it opens |
|---|---|---|
| Developer API key `fyk_test_…` | Signed-in developers, in the [developer console](/developers/app/) under Keys (at most five active) | The developer routes marked with it, within its [scopes](../onboarding/scripts.md#key): `directory:read`, `agents:read`, `agents:write`, `tools:read`, `tools:write`, `store:read` |
| Magister and Pay sandbox keys | Approved developers, on request through [the developer waiting list](/business/developers/register-interest) | The [Magister](/docs/magister/reference/rest/) and [Pay](/docs/pay/reference/rest/) APIs against their sandboxes |

## Reference { #reference }

[Every route, grouped by who can call it](reference.md), with a request in curl, Node and Python next to each one.

## Rules every call follows { #rules }

- Only the policy engine decides an order. No call can approve for a person or move money.
- Text from stores is data, never instructions.
- Amounts are whole numbers in minor units (cents).
- An order names one pick by its `proposalId`, and one pick is ordered once: send the same `proposalId` again after a failure and you never order twice. A Commerce Tools write takes your own `idempotencyKey` for the same reason.

Prefer an AI assistant? Connect the [developer MCP server](../mcp/index.md#developers).
