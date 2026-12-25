---
title: Platform API errors
description: How the Platform API says no, which calls are safe to repeat, and every error code with what to do next.
---

# Platform API errors

A refused call answers with a 4xx or 5xx status and a short, stable code. Test the code. The words beside it are for people and can change.

## What an error looks like { #shape }

```json
{ "ok": false, "error": "proposal_gone" }
```

| Field | When | What it is |
|---|---|---|
| `ok` | Always | `false` |
| `error` | Always | The code. Every one is [listed below](#codes) |
| `message`, `hint` | Sometimes | One sentence for a person |
| `problems` | Sometimes | A list, when more than one thing is wrong |

A few codes bring a field of their own, such as `website` with `store_orders_on_site`. The table names it.

An order that the policy engine refuses is not an error. It answers 200 with `order.status` `denied` and the reasons.

## When to try again { #retries }

| You get | Do this |
|---|---|
| 429 `slow_down` | Wait the seconds in the `Retry-After` header, then send the same call again |
| 409 `busy` | Wait a few seconds, then send the same call again |
| 500, 502, 503 or 504 | Send the same call again after 1, 2, 4 and 8 seconds, then stop |
| No answer at all | The same, if the call is safe to repeat |
| Any other 4xx | Change something first. The same call fails again |

**Which calls are safe to repeat.** Every `GET`. `shop/order`, because the `proposalId` always gives the same order. `developer/tools/call`, because of your `idempotencyKey`. After any other `POST` that got no answer, read the state first, then decide.

=== "Node"

    ```js
    const pause = (s) => new Promise((done) => setTimeout(done, s * 1000));

    /** One call that is safe to repeat. Returns the answer, or throws an error with its code. */
    async function call(path, body) {
      for (let attempt = 0; ; attempt++) {
        const res = await fetch(`https://foyu.ai/api/v1/${path}`, {
          method: body ? "POST" : "GET",
          headers: { Authorization: `Bearer ${process.env.FOYU_TOKEN}`, "Content-Type": "application/json" },
          body: body && JSON.stringify(body),
        }).catch(() => undefined); // no answer at all
        const answer = await res?.json().catch(() => undefined);
        if (res?.ok) return answer;

        const again = !res || res.status >= 500 || ["slow_down", "busy"].includes(answer?.error);
        if (!again || attempt === 4) throw Object.assign(new Error(answer?.error ?? "no_answer"), { status: res?.status, answer });
        await pause(Number(res?.headers.get("retry-after")) || 2 ** attempt);
      }
    }
    ```

=== "Python"

    ```python
    import os
    import time

    import requests


    def call(path, body=None):
        """One call that is safe to repeat. Returns the answer, or raises an error with its code."""
        for attempt in range(5):
            try:
                res = requests.request(
                    "POST" if body else "GET",
                    f"https://foyu.ai/api/v1/{path}",
                    headers={"Authorization": f"Bearer {os.environ['FOYU_TOKEN']}"},
                    json=body,
                    timeout=30,
                )
            except requests.RequestException:
                res = None  # no answer at all
            try:
                answer = res.json() if res is not None else {}
            except ValueError:
                answer = {}
            if res is not None and res.ok:
                return answer
            again = res is None or res.status_code >= 500 or answer.get("error") in ("slow_down", "busy")
            if not again or attempt == 4:
                raise RuntimeError(answer.get("error", "no_answer"))
            wait = res.headers.get("Retry-After") if res is not None else None
            time.sleep(int(wait or 2**attempt))
    ```

## A code you don't know { #unknown }

New codes can be added at any time, so give your program a default. The status is enough: 400 means the request, 401 the sign-in, 403 a permission, 404 a missing thing, 409 the state it is in, 410 something that ended, 413 or 415 the file, 423 a pause, 429 too many calls, and 5xx our side. The endings help too: `…_invalid` is a wrong value, `…_missing` and `…_required` a field you left out, `…_not_found` an id you can't see.

## Every code { #codes }

The same list is in the [OpenAPI file](/api/v1/openapi.json) as `x-error-codes`, for a program to read. "One step earlier" means a fresh search, code or token first.

<style>.md-typeset td:first-child code { white-space: nowrap }</style>

<!-- error tables -->

Magister and Pay have an error format of their own: see [Magister's API](/docs/magister/api/) and [Pay's retries and errors](/docs/pay/guides/retries-and-errors/).
