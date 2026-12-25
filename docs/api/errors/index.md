# Platform API errors

A refused call answers with a 4xx or 5xx status and a short, stable code. Test the code. The words beside it are for people and can change.

## What an error looks like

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

## When to try again

| You get | Do this |
|---|---|
| 429 `slow_down` | Wait the seconds in the `Retry-After` header, then send the same call again |
| 409 `busy` | Wait a few seconds, then send the same call again |
| 500, 502, 503 or 504 | Send the same call again after 1, 2, 4 and 8 seconds, then stop |
| No answer at all | The same, if the call is safe to repeat |
| Any other 4xx | Change something first. The same call fails again |

**Which calls are safe to repeat.** Every `GET`. `shop/order`, because the `proposalId` always gives the same order. `developer/tools/call`, because of your `idempotencyKey`. After any other `POST` that got no answer, read the state first, then decide.

**Node**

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

**Python**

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

## A code you don't know

New codes can be added at any time, so give your program a default. The status is enough: 400 means the request, 401 the sign-in, 403 a permission, 404 a missing thing, 409 the state it is in, 410 something that ended, 413 or 415 the file, 423 a pause, 429 too many calls, and 5xx our side. The endings help too: `…_invalid` is a wrong value, `…_missing` and `…_required` a field you left out, `…_not_found` an id you can't see.

## Every code

The same list is in the [OpenAPI file](https://foyu.ai/api/v1/openapi.json) as `x-error-codes`, for a program to read. "One step earlier" means a fresh search, code or token first.

<style>.md-typeset td:first-child code { white-space: nowrap }</style>

### Any route

| Code | Status | What it means and what to do | Try again? |
|---|---|---|---|
| `sign_in_required` | `401` | No token, or the token has ended. Sign in again and send the new token as `Authorization: Bearer <token>`. | One step earlier |
| `slow_down` | `429` | Too many calls. Wait the seconds in the `Retry-After` header, then send the same call again. | Yes, after a pause |
| `invalid_json` | `400` | The body is not a JSON object. Send a JSON object with `Content-Type: application/json`. | No |
| `too_large` | `413` | The body is over this route's size limit. Send less at a time. | No |
| `method_not_allowed` | `405` | The route does not take this HTTP method. Use the method the reference shows. | No |
| `not_found` | `404` | There is no such route, or nothing with that id that you may see. Check the path and the id. | No |
| `not_invited` | `403` | The account is on the waiting list, or is not invited to this part. [Register your interest](https://foyu.ai/business/developers/register-interest). | No |
| `role_not_allowed` | `403` | Your role in the organisation does not include this. Ask an owner to do it or to change your role. | No |
| `admin_only` | `403` | Only the owner can do this. Ask the owner. | No |
| `bridge_unreachable` | `503` | The door for outside assistants did not answer. Send the same call again in a minute. | Yes, after a pause |

### Sign-in and accounts

| Code | Status | What it means and what to do | Try again? |
|---|---|---|---|
| `email_invalid` | `400` | That is not an email address. Check the address. | No |
| `consent_required` | `400` | The person has not agreed to the terms this step needs. Show them the terms, then send the consent field the route takes. | No |
| `code_invalid` | `401` | The 6-digit code is wrong, already used, or was never sent. Check it. After 5 wrong tries the code is locked. | No |
| `code_expired` | `401` | The code is more than 10 minutes old. Call `auth/start` without `code` for a new one. | One step earlier |
| `code_locked` | `429` | Five wrong tries on one code. Call `auth/start` without `code` for a new one. The old code stays locked. | One step earlier |
| `code_unavailable` | `503` | The email with the code could not be sent. Try again in a minute, or sign in with the passkey in the app. | Yes, after a pause |
| `signup_expired` | `401` | The sign-up token is over 30 minutes old. Call `auth/start` again for a new one. | One step earlier |
| `token_invalid` | `401` | Apple's or Google's ID token, or a store's page token, is wrong or has ended. Get a fresh token and send that. | One step earlier |
| `email_unverified` | `401` | Apple or Google has not verified that email. Use an account with a verified email. | No |
| `provider_off` | `404` | That way of signing in is off here. `GET /v1/auth/providers` lists the ones that are on. | No |
| `test_key_required` | `403` | The address belongs to a test account. Test accounts need their own key. Use your own email. | No |
| `passkey_required` | `409` | This step is signed with a passkey and the account has none. Add Face ID or a passkey in the app first. | No |
| `directory_credential_required` | `401` | The whole key list needs a credential. Ask for one key with `?kid=`, which needs none. | No |
| `target_invalid` | `400` | `target` is not one the route knows. Send `seller` or `partner`. | No |

### Shopping and orders

| Code | Status | What it means and what to do | Try again? |
|---|---|---|---|
| `no_limits` | `409` | The shopper has not signed limits yet. Send them to [the app](https://foyu.ai/app/) to sign their limits. No call can do it for them. | No |
| `proposal_gone` | `404` | The pick is out of date, or its store is no longer open to this shopper. Call `shop/propose` again and use the new `proposalId`. | One step earlier |
| `busy` | `409` | Another order of the same shopper is still going through. Wait a few seconds, then send the same call again. It never orders twice. | Yes, after a pause |
| `stopped` | `423` | The shopper paused every agent. Stop. Only the shopper can start agents again, in the app. | No |
| `approval_required` | `400` | A member price from a partner's programme always needs the shopper's own yes. Send the shopper to the app to order it. | No |
| `approval_invalid` | `401` | The passkey signature does not match this exact pick. Ask the shopper to approve again in the app. | One step earlier |
| `store_orders_on_site` | `409` | This store sells only on its own site. Send the shopper to the `website` in the answer. | No |
| `store_reviews_orders` | `409` | The store looks at each order first, and a member price can't wait for that. Nothing was ordered. Order it without the member price, or choose another store. | No |
| `offer_not_found` | `404` | The member offer has ended or never existed. Call `shop/propose` again. | One step earlier |
| `join_first` | `403` | The offer is for members of a programme the shopper has not joined. The shopper joins the programme in the app first. | No |
| `offer_not_for_holdout` | `403` | The shopper is in the group that sees ordinary prices while a programme is measured. Order at the ordinary price. | No |
| `order_not_found` | `404` | No order with that id for this person. Take the id from `GET /v1/orders`. | No |

### Developer keys and Commerce Tools

| Code | Status | What it means and what to do | Try again? |
|---|---|---|---|
| `key_invalid` | `401` | The key is wrong, was revoked, or belongs to an account that is no longer active. Make a new key in the [developer console](https://foyu.ai/developers/app/#home/keys). | No |
| `scope_missing` | `403` | The key lacks the scope this route needs. Make a key with that scope. The route's page names it. | No |
| `route_not_for_keys` | `403` | A key can't open this route. Sign in as a person for it. | No |
| `scopes_invalid` | `400` | A scope in the list does not exist, or the list is empty. Use the names in [the scope table](https://foyu.ai/docs/onboarding/scripts/#key). | No |
| `too_many_keys` | `409` | You already have five active keys. Revoke one first. | No |
| `key_not_found` | `404` | No key with that id. List your keys, or check the `kid`. | No |
| `connection_not_found` | `404` | No connection with that id for this developer. `GET /v1/developer/tools` lists yours. | No |
| `connection_revoked` | `403` | The connection was switched off. Sign a new one in the console. | No |
| `connection_expired` | `403` | The connection's end date has passed. Sign a new one in the console. | No |
| `action_not_in_scope` | `403` | The connection was not signed for this action. `reads` and `writes` in the answer list what it may do. Use one of those, or sign a connection that includes it. | No |
| `idempotency_key_required` | `400` | A write needs your own `idempotencyKey`. Add one, and keep it when you retry. | No |
| `policy_denied` | `403` | The policy engine refused the write. `decision.reasons` says why. Change the request. The same one is refused again. | No |
| `owner_must_approve` | `202` | The write waits for the connection's owner. Nothing was written yet. The owner says yes or no in the console. | No |
| `magister_unavailable` | `502` | The policy engine did not answer, so nothing was written. Send the same call again, with the same `idempotencyKey`. | Yes, after a pause |
| `test_accounts_use_sandbox` | `403` | A test account connects to the sandbox only. Leave `target` as `sandbox`. | No |

### Agents you publish or run

| Code | Status | What it means and what to do | Try again? |
|---|---|---|---|
| `manifest_invalid` | `400` | The agent manifest breaks a rule. `problems` lists each one. Fix them and submit again. The `check_agent_manifest` tool runs the same rules. | No |
| `manifest_too_large` | `413` | The manifest is over 16,000 characters. Shorten it. | No |
| `name_taken` | `409` | Someone else already uses that name. Choose another name. | No |
| `own_agents_not_open` | `403` | Bringing an agent of your own is not open yet. Use one of the published skills, or [register your interest](https://foyu.ai/business/developers/register-interest). | No |
| `agent_not_found` | `404` | No agent with that id that you may see. Check the id. | No |
| `card_url_invalid` | `400` | The agent card's address is not a public https address. Send the full `https://` address, at most 512 characters. | No |
| `three_tests_a_day` | `429` | This agent had its three tests for today. Try again tomorrow. | Yes, after a pause |
| `skill_unknown` | `400` | No such skill, or it is not open to you. Preview with no skill to see the list. | No |
| `param_intent_required` | `400` | The agent needs to know what to look for. Send `params.intent` in plain words. | No |
| `on_is_true_or_false` | `400` | `on` must be `true` or `false`. Send one of them. | No |
| `decision_invalid` | `400` | The decision is not one the route knows. Use a value the reference lists. | No |
| `not_waiting` | `409` | The agent is not waiting for a review. Read its status first. | No |
| `test_not_passed` | `409` | The agent has not passed its test, so it can't be listed. Run the test, fix what failed and submit again. | No |
| `sandbox_run_first` | `409` | The agent needs more clean sandbox runs before it goes live. `neededRuns` says how many. Run it in the sandbox. | No |
| `owner_run_first` | `409` | The agent needs more clean runs that its owner approves. `neededRuns` says how many. Run it and answer what it asks. | No |
| `owner_stage_first` | `409` | An agent for a store or a programme works with its owner's approval before it goes live. Move it to `owner` first. | No |
| `exam_first` | `409` | This kind of agent has not passed its exam yet. Use it in the sandbox until it has. | No |
| `suggest_only` | `409` | This kind of agent may only suggest. Keep it at the stage it has. | No |
| `agent_closed` | `409` | This kind of agent is not open to anyone now. Choose another skill. | No |
| `agent_off` | `503` | The store's assistant can't answer right now. Try again in a minute, or do the step by hand. | Yes, after a pause |

### Stores and products

| Code | Status | What it means and what to do | Try again? |
|---|---|---|---|
| `store_invalid` | `400` | The store needs a name and an https website. Send both. | No |
| `store_not_found` | `404` | No store with that id that you may open. `GET /v1/business/stores` lists yours. | No |
| `site_not_verified` | `400` | The store's website is not proved yet. Add the file or the meta tag, then check again. | No |
| `business_not_verified` | `400` | The business is not proved yet. Finish the business check in the console. | No |
| `no_products` | `400` | The store has no products yet. Add at least one. | No |
| `page_not_on_your_site` | `400` | That page is not on the store's own website. Use a page on the store's address. | No |
| `job_not_found` | `404` | No reading job with that id. Start a new one. | One step earlier |
| `product_not_found` | `404` | No product with that id in this store. List the products first. | No |
| `product_invalid` | `400` | The product breaks a rule. `hint` or `problems` says which. Fix it and send it again. | No |
| `version_not_found` | `404` | No such version of this product or programme. Read the versions first. | No |
| `versions_missing` | `400` | The product has no version with a price. Add at least one. | No |
| `title_missing` | `400` | The product has no name. Send `title`. | No |
| `price_missing` | `400` | No price was sent. Send the price you sell it for, in minor units. | No |
| `price_invalid` | `400` | The price is not a whole number of minor units above 0. S$12.90 is `1290`. | No |
| `floor_invalid` | `400` | The lowest price is 0, or above the price. Send a number between the two. | No |
| `quantity_invalid` | `400` | Stock is not a whole number of 0 or more. Send one. | No |
| `sku_twice` | `400` | Two versions share one SKU. Give each version its own. | No |
| `counts_missing` | `400` | No stock counts were sent. Send at least one count, or `confirm: true` when nothing changed. | No |
| `value_invalid` | `400` | The answer does not fit the question. `hint` says what fits, for example a two-letter country code. | No |
| `notes_missing` | `400` | The text is too short to draft from. Send what the store sells, with prices. | No |
| `said_missing` | `400` | The text is too short to act on. Say in a sentence what the business sells. | No |
| `file_too_large` | `413` | The file is over the size limit. Send a smaller file, or split it. | No |
| `file_type` | `400` | That kind of document can't be read. Send a PDF, a JPEG or a PNG. | No |
| `price_column_missing` | `400` | No column in the file looks like a price. Send `mapping` with the column that holds it. | No |
| `sheet_not_shared` | `400` | The Google Sheet can't be opened. Share it as “Anyone with the link can view”. | No |
| `photo_missing` | `400` | No photo was sent. Send one. | No |
| `photo_unreadable` | `400` | The photo can't be read. Send a JPEG, PNG or WebP. | No |
| `photo_invalid` | `400` | The photo's address is not https. Send an `https://` address. | No |
| `video_type` | `400` | That kind of video can't be used. Send an MP4, WebM or MOV. | No |
| `video_too_large` | `413` | The video is over 50 MB. Trim it. | No |
| `video_store_off` | `503` | Video upload is off here. Send a link to the video instead. | No |
| `terms_invalid` | `400` | The store's terms are not complete or not in range. Send every field the reference shows. | No |
| `kind_invalid` | `400` | `kind` is not one the route knows. Use a value the reference lists. | No |
| `expiry_invalid` | `400` | The end date is in the past or not a date. Send a later day as `YYYY-MM-DD`. | No |
| `keys_invalid` | `400` | The shop's keys do not have the right form, or can do more than read. Make read-only keys in the shop and send those. | No |
| `state_invalid` | `400` | The connection was started somewhere else, or too long ago. Start connecting the shop again. | One step earlier |
| `already_decided` | `409` | Someone already answered this request. Read the request again. | No |
| `note_required` | `400` | Saying no needs a reason. Send `note`. | No |

### Programmes and partners

| Code | Status | What it means and what to do | Try again? |
|---|---|---|---|
| `programme_not_found` | `404` | No programme with that id that you may open. List your programmes first. | No |
| `programme_invalid` | `400` | The programme breaks a rule. Check each field against the reference. | No |
| `programme_paused` | `423` | The programme is not live now. Wait until its owner starts it again. | No |
| `programme_in_review` | `423` | The programme is still being reviewed. Only its team can open it until then. | No |
| `slug_taken` | `409` | Another programme uses that address. Choose another `slug`. | No |
| `stage_invalid` | `400` | No such stage. Use a value the reference lists. | No |
| `stage_skip` | `400` | Stages open one at a time. Move to the next one only. | No |
| `readout_pending` | `400` | The stage has not run for its 42 days yet. Wait until it has. | Yes, after a pause |
| `store_not_in_programme` | `404` | The store is not part of this programme. Choose a store that is. | No |
| `store_not_linked` | `400` | The store has not joined the programme, or left it. Choose an active store. | No |
| `usecase_off` | `409` | This part of the programme is switched off. Switch it on first. | No |
| `over_perk_cap` | `400` | The offer's budget goes over the programme's cap. `committedMinor` says what is taken. Lower the budget. | No |
| `card_offers_off` | `404` | Card offers are off in this programme. Nothing to do on this route. | No |
| `not_enrolled` | `404` | The member has not joined card offers. They join first. | No |
| `partner_sign_in_required` | `401` | The member has not signed in through the partner. Exchange the partner's token first. | One step earlier |
| `sso_not_configured` | `403` | Partner sign-in is not set up for this programme. Save its settings and switch it on. | No |
| `issuer_invalid` | `400` | The issuer is not an https address. Send the issuer exactly as the partner's tokens carry it. | No |
| `jwks_invalid` | `400` | The key set is not a valid JWKS. Send the partner's public keys only. | No |
| `keys_required` | `400` | No keys to check the partner's tokens with. Send the JWKS or its address. | No |
| `cert_invalid` | `400` | The SAML certificate can't be read. Send the signing certificate as PEM. | No |
| `unsupported_grant_type` | `400` | The token exchange takes one grant type only. `error_description` names it. | No |
| `invalid_request` | `400` | The token request is missing a part or has the wrong token type. `error_description` says which. | No |
| `invalid_grant` | `400` `502` | The partner's token was refused: ended, already used, or signed by a key that does not match. Get a fresh token from the partner. | One step earlier |

### Organisations, households and chats

| Code | Status | What it means and what to do | Try again? |
|---|---|---|---|
| `org_exists` | `409` | You already own an organisation of this kind. Use that one. | No |
| `confirm_mismatch` | `400` | The name you typed does not match. Send `confirm` with the exact name. | No |
| `has_stores` | `409` | The organisation still has stores. Remove them first. | No |
| `last_owner` | `400` | An organisation needs at least one owner. Make someone else an owner first. | No |
| `role_invalid` | `400` | No such role. Use a value the reference lists. | No |
| `member_not_found` | `404` | That person is not a member. List the members first. | No |
| `no_household` | `404` | The person is not in a household. Create one first. | No |
| `chat_not_found` | `404` | No such chat, or you are not in it. List your chats first. | No |
| `members_invalid` | `400` | A chat with a person needs exactly one other person, and a group at least one. Check `members`. | No |
| `name_required` | `400` | A group needs a name. Send `name`. | No |
| `not_your_message` | `403` | Only the person who wrote a message can delete it. Nothing to do. | No |
| `reaction_invalid` | `400` | That reaction is not one of the set. Use one the app shows. | No |
| `file_not_found` | `404` | No such file, or the link is not valid. Read the chat again for a fresh link. | One step earlier |
| `file_type_not_allowed` | `415` | That kind of file can't be sent in a chat. Send a photo, a voice note or a document. | No |
| `link_expired` | `410` | The file's link has ended. Read the chat again for a fresh link. | One step earlier |

Magister and Pay have an error format of their own: see [Magister's API](https://foyu.ai/docs/magister/api/) and [Pay's retries and errors](https://foyu.ai/docs/pay/guides/retries-and-errors/).

---
Source: https://foyu.ai/docs/api/errors/
