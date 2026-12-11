---
title: Secure remotes checklist
type: checklist
region: gameplay
status: assumption
verified: 2026-12-11
tags: [security, remotes, brain/gameplay]
---
# Secure remotes checklist

- The client sends intent only. Price, balance, damage, position and cooldown live on the server.
- Validate type, finiteness (reject NaN and infinity), integer-ness, range and string length, and reject unknown fields. Tested in `Examples/Gameplay/SecureRemote/PurchaseRemote.lua`.
- Rate limit per user (token bucket). Return a reason code, never an error trace.
- Do not trust `Player` arguments other than the implicit first one.
- Log rejections with the user id for abuse review.
- Never grant purchases without `ProcessReceipt` for developer products. Out of scope of this example: see the monetization skills if installed.

Workflow: [[Workflow - Gameplay logic tests]]. Status: logic tested off-engine only.
