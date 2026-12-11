---
title: Reference - Roblox Studio MCP server
type: reference
region: studio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/studio/mcp.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/studio/mcp-open-cloud.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/assistant/mcp.md, https://raw.githubusercontent.com/Roblox/studio-rust-mcp-server/main/README.md]
tags: [mcp, studio, agent, tooling, brain/studio]
---
# Reference - Roblox Studio MCP server

**Use when:** an agent (Claude Code) should read, edit, run or playtest a place that is open in Roblox Studio.

## Key facts
Read on 2026-12-11 (creator-docs commit of 2026-12-10).
- There are two servers. The **built-in** one ships inside Studio and is the current one. The older GitHub project `Roblox/studio-rust-mcp-server` now opens with a warning that it is no longer actively developed and points to the built-in server.
- Built-in server: stdio transport, a local process. Turn it on in Studio: Assistant panel, the "..." menu, Manage MCP Servers, switch on "Enable Studio as MCP server". A green indicator shows how many clients are connected. Quick-connect entries exist for Claude Code, Claude Desktop, Cursor, VS Code, Codex CLI, Gemini CLI and Antigravity.
- Manual config, server key `Roblox_Studio`: Windows runs `cmd.exe /c %LOCALAPPDATA%\Roblox\mcp.bat`; macOS runs `/Applications/RobloxStudio.app/Contents/MacOS/StudioMCP`.
- Every tool call takes a `studio_id` (from `list_roblox_studios`). Tools that touch the data model take `datamodel_type`: `Edit`, `Client` or `Server`.
- A connected client can read and change any place the signed-in user can open. Treat it as full edit access.

## Values: tools of the built-in server
| Group | Tools |
|---|---|
| Session and places | `list_roblox_studios`, `list_place`, `open_place`, `save_place` (never publishes), `close_place` |
| Scripts | `script_read`, `multi_edit` (creates the script if missing; Edit data model only), `script_search` (fuzzy, up to 10), `script_grep` (up to 50 matches) |
| Explore | `search_game_tree`, `inspect_instance`, `subagent` (types `explore`, `playtest`) |
| Run Luau | `execute_luau` |
| Playtest | `get_studio_state`, `start_stop_play`, `get_console_output`, `screen_capture` |
| Input | `character_navigation`, `user_keyboard_input`, `user_mouse_input` |
| Assets | `search_asset`, `insert_asset`, `upload_image`, `store_image`, `generate_mesh`, `generate_material`, `generate_procedural_model`, `generate_animation` (R15, up to 10 s), `generate_avatar`, `wait_job_finished` |
| Other | `http_get` (Roblox docs URLs only), `skill`, `submit_feedback`, `open_cloud_invoke` |

`open_cloud_invoke` calls Open Cloud endpoints without an API key; permissions are granted per game and per person (levels Safe, Balanced (default), Full access, Custom) and the game must be published.

Legacy GitHub server tools, for old setups only: `run_code`, `insert_model`, `get_console_output`, `start_stop_play`, `run_script_in_play_mode`, `get_studio_mode`. Its binary is `rbx-studio-mcp --stdio`.

## Steps: first-contact probe (read-only)
Run these in order and stop at the first failure. None of them changes the place.
1. `list_roblox_studios`: proves the connection; keep the `studio_id`.
2. `get_studio_state`: confirms Edit mode, not a running playtest.
3. `search_game_tree` on the top level, then `inspect_instance` on Workspace: proves read access and shows the place is the expected one.
4. `execute_luau` with `datamodel_type` Edit and a script that only reads:
```lua
-- Runs in the Edit data model through execute_luau. Reads only.
local count = 0
for _, inst in workspace:GetDescendants() do
	if inst:IsA("BasePart") then
		count += 1
	end
end
print("probe", game.PlaceId, game.Name, count)
```
5. `get_console_output`: the "probe" line should be there.
6. `script_grep` for a word such as `require`: proves script read access.
7. `screen_capture`: proves the viewport can be seen.
Only after all seven pass, make a first write with `multi_edit` on a scratch script, then delete it.

## Pitfalls
- Data stores reached from `execute_luau` are the **live** ones; Studio access to API services and the matching scopes must be on. Do not test destructive data code this way.
- `save_place` needs a place the user has saved once; `close_place` can wait up to 60 s on a save prompt and may change the studio id.
- The exact argument names of each tool are not listed here: read the schema your client shows.
- If only legacy tool names appear, the old server is installed; switch to the built-in one.

## Verify in Studio
Nothing here has been run. On first use, confirm the tool list matches this table and record differences in [[Tool Compatibility]] through the normal process.

Related: [[Process - Startup check]], [[Tool Compatibility]], [[Recipe - Command bar one-shot scripts]], [[Reference - Open Cloud essentials]]
