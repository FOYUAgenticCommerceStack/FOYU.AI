# Whole-stack quickstart

FOYU's three back-end services on one machine, with one command, and one order all the way through them:

| Service | Comes from | Port |
|---|---|---|
| FOYU Bridge (`bridge-edge`) | this repo, built from source | 7100 |
| FOYU Magister | its released package file, `vendor/foyuagenticcommercestack-magister-1.0.0-rc.4.tgz` | 7101 |
| FOYU Pay | its released package file, `vendor/foyuagenticcommercestack-pay-1.1.0.tgz` | 7102 |

The repository is open by invitation: [join the waiting list](https://foyu.ai/business/developers/register-interest).

You need Docker and Node 22. No registry token and no provider key: the package files are in `vendor/`, packed
from the release tags (`v1.0.0-rc.4` in FOYU Magister, `v1.1.0` in FOYU Pay), and the Docker build checks each one
against `vendor/SHA256SUMS`. Fictional demo stores, in-memory storage and FOYU Pay's sandbox partner: no real money
moves.

```bash
git clone https://github.com/FOYUAgenticCommerceStack/foyu-bridge.git && cd foyu-bridge
node stack/quickstart.mjs                 # build, start afresh, run the checks; the stack keeps running
docker compose -f stack/compose.yaml down # stop it
```

A second run starts the services again with empty memory and new keys; nothing is built twice.

The stack uses ports 7100 to 7102, so it runs next to anything on 8080. All three must be free: the services know
each other and themselves by these addresses.

## What the checks prove

1. **Wired, not stubbed.** All three answer `/healthz`. Bridge's `/bridge/v1/info` reports `magister:http` and
   `pay:http` (the real services, not the stand-ins Bridge uses on its own). FOYU Pay has read Magister's published
   policy key, so it can check Magister's signed decisions.
2. **An assistant cannot order on its own.** A test assistant signs in with its own key (it never poses as a person)
   and prices a cart at the demo store Kopi Corner over MCP. With no shopper's link, Bridge refuses the order.
3. **The shopper links it once, and the order is paid.** The shopper signs limits: up to S$100 an order, and no
   question under S$10. Limits signed with another key are refused. Then:
   - Oat milk for S$5.20: Magister allows it, Pay holds the money, the order is placed. Sent twice, it is one order.
   - Coffee pods for S$24.90: over the no-question amount, so the order waits. A yes to another price is refused; the
     shopper's signed yes to that basket and that price places it.
   - The store ships the milk, and Pay takes the money it held. Pay's ledger holds each order once, its debits equal
     its credits, and its hash chain is whole.
   - The shopper switches the assistant off, and it can order nothing more.
4. **A key FOYU ID never published.** A shopper registers a key with Magister only and orders there. Magister allows
   it and signs the decision, and Pay still refuses to pay: Pay checks the shopper's key with FOYU ID for itself.

## What it does not show

- **The real FOYU ID.** It lives in the private PoC repo and is not packaged yet. `foyu-id.mjs` stands in for the one
  thing the others need from it: the shopper's public key. No passkey, no sign-up, no app screens.
- **A real payment company.** FOYU Pay's sandbox partner answers at once and no money moves.
- **A database or a crash.** Everything is in memory. For crashes and lost messages, see
  [docs/proof/exactly-once.md](https://foyu.ai/docs/bridge/proof/exactly-once/).
- **Shopping for the same basket twice.** FOYU Bridge treats the same basket at the same price, from the same shopper
  and store, as one order, however many assistants send it. To buy it again on purpose, the assistant names the first order
  ([the order path](https://foyu.ai/docs/bridge/protocols/order-path/#buying-the-same-basket-again)).

## Files

| File | What it is |
|---|---|
| `compose.yaml` | The three services, the stand-in for FOYU ID, and how they reach each other. Every key in it is a fixed local value that works only inside this stack. |
| `service.Dockerfile` | Installs one package file from `vendor/` after checking its SHA-256. |
| `foyu-id.mjs` | The stand-in for FOYU ID: publishes the test shopper's public key. |
| `pay-seed.json` | FOYU Pay's demo merchants, from Pay's `config/seed.json` at `v1.1.0` (it is not inside the package), plus Bridge's three demo stores and one saved test card. |
| `magister-order.mjs` | The shopper's order on Magister; runs inside the Magister container. |
| `quickstart.mjs` | Starts the stack and runs the checks. CI runs it on every pull request (`.github/workflows/quickstart.yml`). |

To move to newer releases, replace the files in `vendor/`, update `SHA256SUMS` (`cd stack/vendor && sha256sum *.tgz > SHA256SUMS`)
and the two file names in `compose.yaml`.

---
Source: https://foyu.ai/docs/bridge/quickstart/
