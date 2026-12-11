---
title: Checklist - Publishing an experience
type: checklist
region: studio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/publishing/publish-games-and-places.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/includes/place-size-limit.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/projects/configure-games.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/publishing/experience-icons.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/publishing/thumbnails.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/promotion/content-ratings.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/publishing/kids-and-select.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/monetization/private-servers.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/studio/avatar-settings.md]
tags: [publishing, release, checklist, settings, brain/studio]
---
# Checklist - Publishing an experience

**Use when:** a place is about to go public for the first time, or before any release that changes settings.

## Key facts
- Publish from Studio with File, Publish to Roblox: name, description, genre, icon and thumbnail are set there or in the Creator Dashboard.
- A place file may be at most 100 MB (104,857,600 bytes).
- New games are **private** by default. Making one public is a separate step in the Creator Dashboard audience settings.
- An account can release up to 5 never-released games per day.
- A **content maturity questionnaire** must be completed; without a rating, who can play is restricted ([[Reference - Content maturity and safety rules for design]]).
- Reaching younger audiences (Roblox Kids and Select) has extra requirements at the time of reading: verified account, two-step verification, and either a subscription held for two months or a refundable 1,000 Robux publishing fee, plus passing an evaluation. Re-read the page before relying on this; it is new and likely to change.
- Icon: square, 512 x 512, also shown as small as 150 x 150. Thumbnails: up to 10 images or videos, 16:9, ideally 1920 x 1080.
- Private servers are switched on under Audience, Advanced Settings; they cannot be combined with paid access, and changing the price cancels active subscriptions.

## Steps
**Build**
- [ ] Core loop completes from a fresh account's point of view (no saved data).
- [ ] Output shows no errors in Test and in Server and Clients with 2 players ([[Reference - Studio testing modes]]).
- [ ] No test scripts, debug GUIs, free-model scripts you did not read, or unused plugins' leftovers in the place.
- [ ] Search every script for `require(` with a numeric asset ID you do not own: remove it.
- [ ] Place file under 100 MB.

**Data and money**
- [ ] Data saves and loads across two sessions; shutdown save runs in `game:BindToClose` ([[DataStore safety checklist]]).
- [ ] Every remote validates its arguments on the server ([[Secure remotes checklist]]).
- [ ] Developer products are granted only in `MarketplaceService.ProcessReceipt`; passes are checked on the server with `UserOwnsGamePassAsync`.
- [ ] Product and pass IDs in the code belong to this game, not a test game.
- [ ] Any paid random item shows its odds before purchase.

**Settings in Studio (File, Experience Settings, also called Game Settings)**
- [ ] Security: "Enable Studio Access to API Services" understood (it lets Studio touch live data).
- [ ] Security: "Allow Third Party Teleports" off unless needed.
- [ ] Security: "Allow Loading Third Party Assets" off unless needed.
- [ ] HTTP requests allowed only if a script uses HttpService (setting name: recall).
- [ ] Avatar settings chosen on purpose: R15 only, R6 only or both; scaling and animation presets match the gameplay.
- [ ] Places, Permissions: copying the place ("Allow users to download a copy of this Place") is off.

**Creator Dashboard**
- [ ] Maturity questionnaire answered for the most extreme content in the game.
- [ ] Audience: minimum age and regions set on purpose. Supported devices chosen and each one tested (device setting location: recall).
- [ ] Private servers: allowed or not, price decided.
- [ ] Icon, at least 3 thumbnails, title and description ready (Guide - Discovery assets icon, thumbnails, title and description (planned)).
- [ ] Localisation: automatic text capture on if you want translations.
- [ ] Collaborator list trimmed to people who need Edit.

**Release**
- [ ] "Save to Roblox with Notes" first, so there is a rollback point.
- [ ] Publish, then set the game public.
- [ ] Join the live game from a phone on mobile data with a second account.
- [ ] Buy the cheapest product once with a real account and confirm the grant and the receipt.
- [ ] Open the Developer Console in the live server: no errors, memory steady after 10 minutes.
- [ ] Analytics events appear (they are not logged from Studio, only from the live game).
- [ ] Note the published version number and the time in the project log.

## Pitfalls
- Publishing does not make a private game public, and making it public does not restart old servers.
- Leaving API access for Studio on and then running data-wiping test code against live stores.
- Answering the questionnaire for the average content instead of the most extreme; a wrong rating can lead to moderation.
- Videos used as thumbnails must be real gameplay; uploads are limited per month.
- An uncopylocked place gives away every script and asset.

## Verify in Studio
Nothing here has been run. Setting names move between Studio and the Creator Dashboard often; read each label on first use and correct this list through the normal process.

Related: [[Reference - Content maturity and safety rules for design]], [[Reference - Team Create, version history and packages]], [[Secure remotes checklist]], [[DataStore safety checklist]]
