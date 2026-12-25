---
title: Onboard a partner
description: From an invitation to a Mini-Program inside your app or site, with your customers' sign-in connected and your first call.
---

# Onboard a partner

For banks, telcos, marketplaces and other platforms. You finish with a shopping shelf in your colours, your customers' own sign-in connected to it, and one successful call.

## What you need { #need }

- An invitation. [Contact us](/business/partners/contact) and we send one to your email.
- A device that can save a passkey.
- From your IT team, for step 3: your sign-in's issuer address, a client id for the shelf and your public keys address (OpenID Connect), or your entity id and signing certificate (SAML 2.0).

## 1. Sign in { #sign-in }

Open the [partner app](/partners/app/) and sign in with the invited email. We send a 6-digit code. Then add a passkey.

## 2. Create your programme { #programme }

Give it a name, a short address (its slug, such as `harbour-bank`), your colour and the categories your customers may shop in. It starts in the Sandbox stage, where only your team can use it.

## 3. Connect your customers' sign-in { #sign-in-connection }

Under **Programme**, open **Customer sign-in**, enter the details from your IT team and press **Save and turn on**. Then paste one token from your login under **Check a token**. The check does not sign anyone in and does not use the token up.

We keep no name or email from your token, only a one-way id for the customer.

## 4. Put the shelf in your site or app { #embed }

**Hosted.** Link to your own address: `https://foyu.ai/partners/app/m/?p=your-slug`.

**On your website.** Two lines show the shelf, and one call hands over your customer's token:

```html
<script src="https://foyu.ai/assets/sdk/foyu-shelf.js" defer></script>
<foyu-shelf programme="your-slug"></foyu-shelf>
<script type="module">
  const shelf = document.querySelector("foyu-shelf");
  const freshToken = () => fetch("/your-login/id-token").then((r) => r.text()); // your own address
  shelf.addEventListener("foyu-shelf:sign-in-required", async () => shelf.signIn(await freshToken()));
</script>
```

**In your iPhone or Android app.** The **Programme** page shows the lines to copy, with your slug filled in.

## 5. Make your first call { #first-call }

=== "Your customer's sign-in"

    This is the call the shelf makes for you. It trades your token for a shelf token that lasts 30 minutes:

    ```bash
    curl -s https://foyu.ai/api/v1/partner/sso/token \
      -H "Content-Type: application/json" \
      -d '{
        "grant_type": "urn:ietf:params:oauth:grant-type:token-exchange",
        "subject_token": "'"$ID_TOKEN"'",
        "subject_token_type": "urn:ietf:params:oauth:token-type:id_token",
        "programme": "your-slug"
      }'
    ```

    It worked when the answer has `"ok": true` and `"expires_in": 1800`. Each of your tokens can be traded once.

=== "Claude Code"

    ```bash
    claude mcp add --transport http foyu-partners https://foyu.ai/partners/mcp
    ```

    Type `/mcp`, sign in with your passkey, then ask:

    ```text
    List my programmes and tell me which set-up steps are left.
    ```

=== "Your own code"

    Get a token as in the [API quickstart](../api/index.md#basics), then:

    ```bash
    curl -s https://foyu.ai/api/v1/business/programmes \
      -H "Authorization: Bearer $FOYU_TOKEN"
    ```

## 6. Open it in stages { #stages }

The owner widens the programme one stage at a time: your team first, then a pilot group, then everyone. You can go back a stage, or pause the shelf at once, whenever you need to.

## If something stops you { #help }

| You see | What to do |
|---|---|
| `programme_not_found` | The slug is wrong. Copy it from the **Programme** page. |
| A token is refused | Paste it under **Check a token**: the app says which check failed, in words. |
| `stage_skip` | Stages open one at a time. Choose the next one. |

## Next { #next }

- [Every tool your assistant gets](../mcp/index.md#partners)
- [Every route for partners](../api/reference.md)
- [Guide for banks and wallets](/business/guides/banks-and-wallets) and [guide for telecommunications](/business/guides/telecommunications)
