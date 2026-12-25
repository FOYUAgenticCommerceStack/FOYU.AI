# The `foyu` MPP payment method (foyu-charge-00)

`foyu` is FOYU's own payment method for MPP (HTTP Payment authentication, `tempoxyz/mpp-specs` commit `aeaeb83`).
It is for FOYU agents that pay for their owner. It is not in the MPP method registry: only agents that know FOYU
use it. Test mode only.

A FOYU agent never carries payment data. It carries the owner's authority: the mandate the owner signed with a
passkey in the FOYU app. Magister decides every order under that mandate. FOYU Pay charges the owner's payment
method on file and takes FOYU's fee. Bridge never decides and never moves money.

## Challenge
Bridge offers `foyu` in the same `402` answer as the other methods, with `method="foyu"` and `intent="charge"`.
The `request` (JCS, base64url, as the core spec says):

| Field | Required | What it is |
|---|---|---|
| `amount` | yes | The cart total in minor units, as a string |
| `currency` | yes | Lowercase ISO 4217 code |
| `externalId` | no | Bridge's reference for the cart |
| `methodDetails.merchantName` | yes | The FOYU store |
| `methodDetails.authority` | yes | Always `foyu_mandate` |
| `methodDetails.version` | yes | Always `foyu-charge-00` |

## Credential
`Authorization: Payment <base64url JSON>` with the echoed `challenge` and this `payload`:

| Field | Required | What it is |
|---|---|---|
| `mandateId` | no | The owner's passkey-signed FOYU mandate |
| `externalId` | no | The agent's own reference |

Any other field is refused, so no payment data and no free text can reach policy (G2, G6). The agent must name its
authority one way: `payload.mandateId`, the `mandate_id` in the order body (both must match when both are sent),
its FOYU link (`FOYU-End-User` header) or its FOYU delegation token (`FOYU-Delegation` header). With none, Bridge
answers `402 verification-failed`.

The agent also signs the request with Web Bot Auth (the Visa TAP profile), so FOYU knows which agent is buying (G4).

## What happens
1. Bridge checks the challenge (HMAC, realm, expiry, the cart hash and the amount).
2. The order goes into the shared order path. The link and mandate rules apply as for every door: a linked agent
   orders only under its link's mandate; a mandate signed for another agent's link is refused.
3. Magister decides: `allow`, `ask` or `deny`.
`allow` within the owner's auto-approve limit: FOYU Pay charges. Bridge answers `200` with a
     `Payment-Receipt` (`method: "foyu"`, `reference`: FOYU Pay's instruction id).
`ask`, or over the limit: Bridge answers `202` with the approval link. The owner approves with a passkey in
     the FOYU app. Nothing is charged before that.
`deny`: `403`, nothing is charged.
4. A retry with the same `Idempotency-Key` gives the same order. It never makes a second one.

---
Source: https://foyu.ai/docs/bridge/protocols/mpp-foyu-method/
