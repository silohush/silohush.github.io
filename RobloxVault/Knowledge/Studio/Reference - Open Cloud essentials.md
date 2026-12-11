---
title: Reference - Open Cloud essentials
type: reference
region: studio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/cloud/auth/api-keys.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/cloud/guides/usage-place-publishing.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/cloud/guides/usage-assets.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/cloud/guides/usage-messaging.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/cloud/openapi.json]
tags: [open-cloud, api, publishing, automation, security, brain/studio]
---
# Reference - Open Cloud essentials

**Use when:** a script outside Roblox (CI, a terminal, a tool) must publish a place, upload assets, read or write data stores, message live servers or run Luau headless.

## Key facts
- Base URL `https://apis.roblox.com`. Authenticate with the header `x-api-key`. Keys are created in Creator Dashboard, API Keys; each key lists the API systems and **scopes** it may use, an optional IP allow list (CIDR) and an optional expiry. A key unused for 60 days expires automatically.
- **Security rule for this vault: a key never goes into a note, a script, a commit, a chat message or a log.** Keep it in an environment variable or a secret manager, give it the fewest scopes, and for group automation use a dedicated account. Inside a game use the Secrets store, not a string.
- Scopes and endpoints (all read on the verified date):

| Task | Method and path | Scope |
|---|---|---|
| Publish or save a place | `PATCH /assets/v1/assets/{placeId}` then poll `GET /assets/v1/operations/{operationId}` | `universe:publish` (publish; user-owned keys only) or `universe-places:write` (save only) |
| Upload an asset | `POST /assets/v1/assets` (multipart), poll the operation | `asset:read`, `asset:write` |
| Message live servers | `POST /cloud/v2/universes/{universeId}:publishMessage` | `universe-messaging-service:publish` |
| Read / write a data store entry | `GET` / `PATCH` / `DELETE /cloud/v2/universes/{universeId}/data-stores/{storeId}/entries/{entryId}` | `universe-datastores.objects:read`, `:update`, `:delete`, `:create`, `:list` |
| Restart servers | `POST /cloud/v2/universes/{universeId}:restartServers` | `universe:write` |
| Run Luau headless | `POST /cloud/v2/universes/{universeId}/places/{placeId}/luau-execution-session-tasks` | `universe.place.luau-execution-session:write` (poll with `:read`) |

- Asset uploads: 20 MB per call. Types include Audio (.mp3, .ogg, .wav, .flac, up to 7 minutes), Image and Decal (.png, .jpeg, .bmp, .tga), Model (.fbx, .gltf, .glb, .rbxm, .rbxmx), Video (.mp4, .mov, up to 5 minutes), Animation (.rbxm, .rbxmx).
- Messaging limits: topic up to 80 characters, message up to 1,024 characters.
- Data store PATCH replaces the whole value (no partial update); add `?allowMissing=true` to create. A revision can be addressed as `{entryId}@{revisionId}`.
- Luau execution: body `{"script": "...", "timeout": "60s"}` (a duration string), default timeout 5 minutes; task states QUEUED, PROCESSING, COMPLETE, FAILED, CANCELLED; values returned by the script appear in `output.results`, logs at the task's `/logs` path.
- An older place endpoint still exists: `POST /universes/v1/{universeId}/places/{placeId}/versions?versionType=Published`.

## How to do it
Shell shapes. `ROBLOX_API_KEY` comes from the environment and is never written down.
```bash
# Publish a place file (XML). Use type=application/octet-stream for .rbxl.
curl -s -X PATCH "https://apis.roblox.com/assets/v1/assets/$PLACE_ID" \
  -H "x-api-key: $ROBLOX_API_KEY" \
  --form-string "request={\"assetId\": $PLACE_ID, \"assetType\": \"Place\", \"published\": true}" \
  -F "fileContent=@build.rbxlx;type=application/xml"
# -> {"path": "operations/<id>"} ; then:
curl -s "https://apis.roblox.com/assets/v1/operations/$OPERATION_ID" -H "x-api-key: $ROBLOX_API_KEY"

# Upload an image asset.
curl -s -X POST "https://apis.roblox.com/assets/v1/assets" \
  -H "x-api-key: $ROBLOX_API_KEY" \
  --form-string "request={\"assetType\": \"Image\", \"displayName\": \"Icon\", \"description\": \"UI icon\", \"creationContext\": {\"creator\": {\"userId\": \"$USER_ID\"}}}" \
  -F "fileContent=@icon.png;type=image/png"

# Send a message to every live server (they receive it through MessagingService).
curl -s -X POST "https://apis.roblox.com/cloud/v2/universes/$UNIVERSE_ID:publishMessage" \
  -H "x-api-key: $ROBLOX_API_KEY" -H "Content-Type: application/json" \
  -d '{"topic": "Announce", "message": "Restart in 5 minutes"}'

# Read one data store entry.
curl -s "https://apis.roblox.com/cloud/v2/universes/$UNIVERSE_ID/data-stores/PlayerData/entries/Player_123" \
  -H "x-api-key: $ROBLOX_API_KEY"

# Run Luau against the published place.
curl -s -X POST "https://apis.roblox.com/cloud/v2/universes/$UNIVERSE_ID/places/$PLACE_ID/luau-execution-session-tasks" \
  -H "x-api-key: $ROBLOX_API_KEY" -H "Content-Type: application/json" \
  -d '{"script": "return #workspace:GetChildren()"}'
```

## Pitfalls
- Publishing changed: older guides post to the `versions` endpoint. The current guide uses the Assets API `PATCH` and an operation you must poll until `done` is true.
- A group-owned key cannot hold `universe:publish`; publishing needs a user-owned key.
- A file-based publish does not carry instances that depend on cloud-side data (EditableImage, EditableMesh, PartOperation, SurfaceAppearance): a place built only from files can lose them.
- Publishing does not restart servers. Old servers keep the old version until restarted (Guide - Live operations (planned)).
- IP-restricting a key that is used from Roblox game servers breaks it.
- Data store writes from outside race with live servers that hold the same key in memory; change player data only for offline players or through a message the server applies.
- Echoing commands in CI can print the key. Mask it.

## Verify in Studio
Nothing here has been called. On first use test against a throwaway place with a key that has one scope, and confirm the operation polling shape.

Related: [[Reference - Roblox Studio MCP server]], [[Checklist - Publishing an experience]], [[Reference - MessagingService and cross-server announcements]], [[Reference - DataStore limits and budgets]]
