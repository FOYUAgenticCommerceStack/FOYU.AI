# Whole-stack quickstart

FOYU's three back-end services on one machine, with one command:

| Service | Comes from | Port |
|---|---|---|
| FOYU Bridge (`bridge-edge`) | this repo, built from source | 7100 |
| FOYU Magister | its released package file, `vendor/foyuagenticcommercestack-magister-1.0.0-rc.2.tgz` | 7101 |
| FOYU Pay | its released package file, `vendor/foyuagenticcommercestack-pay-1.0.2.tgz` | 7102 |

The repository is open by invitation: [join the waiting list](https://foyu.ai/business/developers/register-interest).

You need Docker and Node 22. No registry token and no provider key: the package files are in `vendor/`, packed
from the release tags (`v1.0.0-rc.2` in FOYU Magister, `v1.0.2` in FOYU Pay), and the Docker build checks each one
against `vendor/SHA256SUMS`. Fictional demo stores, in-memory storage and FOYU Pay's sandbox partner: no real money
moves.

```bash
git clone https://github.com/FOYUAgenticCommerceStack/foyu-bridge.git && cd foyu-bridge
node stack/quickstart.mjs                 # build, start, run the checks; the stack keeps running
node stack/quickstart.mjs --no-start      # run the checks again
docker compose -f stack/compose.yaml down # stop it
```

The stack uses ports 7100 to 7102, so it runs next to anything on 8080. All three must be free: the services know
each other and themselves by these addresses.

## What the checks prove

1. **Wired, not stubbed.** All three answer `/healthz`. Bridge's `/bridge/v1/info` reports `magister:http` and
   `pay:http` (the real services, not the stand-ins Bridge uses on its own). FOYU Pay has read Magister's published
   policy key, so it can check Magister's signed decisions.
2. **An assistant buys through Bridge.** A test assistant signs in with its own key (it never poses as a person),
   prices a cart at the demo store Kopi Corner over MCP, and tries to order. With no shopper's link, Bridge refuses.
3. **A shopper orders on Magister.** The shopper registers a key and signs a mandate; Magister's policy engine
   allows the order and signs the decision. Magister then asks FOYU Pay to pay. Pay checks the shopper's mandate
   against the keys it trusts, and refuses: shopper keys come from FOYU ID, which is not part of this stack.

## What it does not show

A paid order from end to end. That needs FOYU ID, which issues shopper keys and links an assistant to a shopper.
FOYU ID lives in the private PoC repo and is not packaged yet. The checks above show the two places where the stack
stops an order without it.

## Files

| File | What it is |
|---|---|
| `compose.yaml` | The three services and how they reach each other. Every key in it is a fixed local value that works only inside this stack. |
| `service.Dockerfile` | Installs one package file from `vendor/` after checking its SHA-256. |
| `pay-seed.json` | FOYU Pay's demo merchants, from Pay's `config/seed.json` at `v1.0.2` (it is not inside the package). |
| `magister-order.mjs` | The shopper's order on Magister; runs inside the Magister container. |
| `quickstart.mjs` | Starts the stack and runs the checks. CI runs it on every pull request (`.github/workflows/quickstart.yml`). |

To move to newer releases, replace the files in `vendor/`, update `SHA256SUMS` (`cd stack/vendor && sha256sum *.tgz > SHA256SUMS`)
and the two file names in `compose.yaml`.

---
Source: https://foyu.ai/docs/bridge/quickstart/
