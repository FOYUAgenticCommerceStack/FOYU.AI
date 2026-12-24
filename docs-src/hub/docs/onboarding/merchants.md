---
title: Onboard a merchant
description: From an invitation to a store that shopping agents can read and buy from, with your first call from an assistant or your own code.
---

# Onboard a merchant

You finish with a store that shopping agents can read, and one successful call to it. Every agent order waits for your yes until you decide otherwise.

## What you need { #need }

- An invitation. [Join the merchant waiting list](/business/merchants/join) and we send one to your email.
- A phone or computer that can save a passkey (Face ID, Touch ID or Windows Hello).
- Your website address. No website? You can start from a product file, photos or your own notes.

## 1. Sign in { #sign-in }

Open the [merchant app](/merchants/app/) and sign in with the invited email. We send a 6-digit code. Then add a passkey: it is how you sign your terms and connect an assistant.

## 2. Set up your store { #set-up }

1. Choose **Set up my store** and give your website address. The app reads your public product list, delivery times and returns. Nothing is installed on your site.
2. Check what it found: products, prices, stock, delivery and returns. Fix or add what is missing.
3. Only trying things out? Tick **Test store**. Only your business sees it, it needs no website proof, and it is removed after 7 days.

## 3. Prove the website is yours { #prove }

A store opens only when its owner proves they control the website. The app gives you a code. Put it in one of these places, then press the check button:

| Where | What to put |
|---|---|
| A file | The code, at `https://your-shop.example/.well-known/foyu-site-verification.txt` |
| Your home page | `<meta name="foyu-site-verification" content="your code">` |
| Your domain's DNS | A TXT record: `foyu-site-verification=your code` |

A shop with no website proves its business registration instead. A test store skips this step.

## 4. Launch { #launch }

Press **Launch in Review**. Agents can now find the store. In Review, every agent order waits for your yes in the app.

## 5. Make your first call { #first-call }

=== "Claude Code"

    ```bash
    claude mcp add --transport http foyu-merchants https://foyu.ai/merchants/mcp
    ```

    Type `/mcp`, sign in with your passkey, then ask:

    ```text
    List my stores, then tell me what stops agents from buying.
    ```

=== "Claude"

    Open **Settings**, then **Connectors**, choose **Add custom connector** and paste:

    ```text
    https://foyu.ai/merchants/mcp
    ```

    Select **Connect**, approve with your passkey, then ask: "List my stores, then tell me what stops agents from buying."

=== "Your own code"

    Get a token as in the [API quickstart](../api/index.md#basics), then:

    ```bash
    curl -s https://foyu.ai/api/v1/business/stores \
      -H "Authorization: Bearer $FOYU_TOKEN"
    ```

It worked when you see your store's name, its id (`store_…`) and your role. An empty list means you are signed in but have no store yet: go back to step 2.

## If something stops you { #help }

| You see | What to do |
|---|---|
| `not_invited` | This email has no invitation. [Join the waiting list](/business/merchants/join). |
| `site_not_verified` | Finish [step 3](#prove), then launch again. |
| `business_not_verified` | You started without a website: finish the business registration check in the app. |
| `no_products` | The store has nothing in stock. Add a product, then launch again. |

## Next { #next }

- [Every tool your assistant gets](../mcp/index.md#merchants)
- [Every route for merchants](../api/reference.md)
- Run your own store agent? [Onboard a store agent](store-agents.md)
