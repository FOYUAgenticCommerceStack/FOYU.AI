# Sign your part of an order

Every paid order that carried a shopper's mandate has one order file. Each party signs only what it did: the shopper
"approved", your assistant "asked", FOYU Magister "decided", FOYU Pay "paid". FOYU Magister checks each signature, chains
the parts and seals the list, so nobody can change or remove a part later without the seal breaking.

Signing your part is optional. The order stands without it.

## Steps

1. **Find the file.** A placed order carries two extensions: `ai.foyu.order_file` (the file's id) and
   `ai.foyu.order_cart_hash` (the exact cart). An order without them has no file.
2. **Write your part**:

   ```json
   {
     "format": "foyu-order-part/1",
     "orderId": "<ai.foyu.order_file>",
     "cartHash": "<ai.foyu.order_cart_hash>",
     "party": "assistant",
     "by": "did:foyu:assistant:bridge:<your client id>",
     "says": "asked",
     "at": "2026-12-23T11:00:00.000Z"
   }
   ```

3. **Sign its canonical JSON** (RFC 8785) with the Ed25519 key you registered with Bridge, as base64. The verification
   method is the `by` value followed by `#order-1`.
4. **Send it** to `POST /bridge/v1/orders/{id}/parts` as
   `{ "part": { "body":, "verificationMethod": "...", "signature": "..." } }`, with your OAuth token.

`GET /bridge/v1/orders/{id}/file` returns the file as it stands, with FOYU Pay's newest part.

## Rules

- Only the assistant that placed the order, and the shopper it was placed for, can read the file or add to it. Anyone
  else gets the same answer as for an order that does not exist.
- An assistant can sign only its own part, and only with the key it registered. Its public keys are listed at
  `/.well-known/foyu-assistant-keys.json`, where FOYU Magister reads them.
- Sending the same part twice changes nothing. A different second part is refused.
- The shopper approves with Face ID or a passkey; FOYU signs the shopper's part after checking it.
- Text in a part is never read as an instruction, and no part can change the decision or the payment.

---
Source: https://foyu.ai/docs/bridge/order-file/
