---
title: Platform API versions
description: What can change in the Platform API without notice, how a breaking change is announced, and every change so far.
---

# Platform API versions

The version is in the address: `https://foyu.ai/api/v1`. A program written for `v1` keeps working for as long as `v1` is served. These rules hold from version 0.2.0 of the reference.

## What can change inside v1 { #additions }

These come at any time, so write your program to accept them:

- A new route, a new optional field in a request, or a new field in an answer
- A new value in a list of values, such as an order status
- A new [error code](errors.md#unknown)
- The words in `message`, `hint` and `reasons`, and the order of fields

Ignore what you don't know. Don't refuse an answer because it holds an extra field.

## What can't { #breaking }

These come only in a new version, such as `/api/v2`:

- Removing or renaming a route, a field or an error code
- Changing a field's type or meaning
- Making an optional field required
- Refusing a request that was valid

## How a breaking change happens { #deprecation }

1. The new version opens beside the old one.
2. The change is listed [on this page](#changes), with the last day of the old version. The [OpenAPI file](/api/v1/openapi.json) marks the old routes `deprecated`.
3. The old version keeps working for **at least 90 days** after that.

One exception: a hole that puts a person's money or data at risk is closed at once, and listed here the same day.

## Which version am I using { #current }

| Question | Where |
|---|---|
| The reference file's own version | `info.version` in [the OpenAPI file](/api/v1/openapi.json). It goes up with every change below |
| The code that answers now | `GET https://foyu.ai/api/v1/version` |
| The data formats | [foyu-schemas](https://github.com/FOYUAgenticCommerceStack/foyu-schemas), with a version for each schema |
| MCP | Agreed at `initialize`. Each server's version is on [MCP servers](../mcp/index.md#versions) |

Magister, Pay, Bridge and Trust have versions and changelogs of their own: [Magister](/docs/magister/changelog/), [Pay](/docs/pay/changelog/), [Bridge](/docs/bridge/changelog/), [Trust](/docs/trust/changelog/).

## Changes { #changes }

### 0.2.0, 26 December 2026

- **One format for an agent.** The submit route, the manifest check and the [public schema](https://github.com/FOYUAgenticCommerceStack/foyu-schemas) now follow the same rules. A manifest with a field or a skill the format does not know used to be accepted with that part dropped; it is now refused, and `problems` names it.
- The answer of `developer/trust/preview` calls what an agent runs with `setup`. It was `manifest`.
- `x-error-codes` in the OpenAPI file lists every error code, with what to do next.
- `agents/status` lists the `owner` stage, and orders list what `undone` means. Both already existed.

### 0.1.0, 2 December 2026

- The first `v1` reference.
