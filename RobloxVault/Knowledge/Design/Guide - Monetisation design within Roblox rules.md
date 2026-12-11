---
title: Guide - Monetisation design within Roblox rules
type: guide
region: design
status: assumption
verified: 2026-12-11
sources: []
tags: [design, guide, brain/design]
---
# Guide - Monetisation design within Roblox rules

**Use when:** deciding what to sell and at what price.

Design reasoning, not documentation: numbers are starting values (mine) to tune from playtest data. Roblox rules marked (recall) are unchecked; confirm in the current Roblox policy pages.

## Product types
| Type | Fits | Notes |
|---|---|---|
| Game pass (one-time, permanent) | 2x multipliers, VIP area, extra slots, cosmetics bundles | check ownership on join and on purchase event; see [[Reference - Developer products and ProcessReceipt]] for the repeatable side |
| Developer product (repeatable) | currency packs, boosts, revives, skips | grant inside `ProcessReceipt`, idempotently |
| Subscription | recurring perks | only if you will keep delivering monthly value (recall: availability varies) |
| Private server | social play | price low; most players never buy |

## Price ladder (starting values, Robux)
Entry 25 to 49, standard 99 to 199, big 399 to 799, whale 1,499 and up. Offer the middle option as the visible default; show the best-value tag on the second-from-top.

## Rules of thumb
- Sell time or convenience, not exclusive power. Sell cosmetics and expansion freely; keep competitive PvP stats earnable.
- Starter pack once per player, shown after the first successful loop (about minute 5 to 10), with a clear before/after.
- Random paid items (eggs, crates) must follow the odds-disclosure rules (recall: show odds, regional restrictions); see [[Reference - Content maturity and safety rules for design]] and Reference - Random item rules and policy checks (planned).
- Never hide the price or the result of a purchase; confirm before spending large amounts.

## Pitfalls
- Selling a stat that makes free players unable to progress kills retention.
- A grant that runs outside `ProcessReceipt` can duplicate or lose purchases.

Related: [[Guide - Economy design maths]], [[Guide - Progression and pacing]], [[Secure remotes checklist]]
