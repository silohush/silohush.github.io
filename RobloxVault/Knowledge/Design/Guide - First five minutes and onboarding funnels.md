---
title: Guide - First five minutes and onboarding funnels
type: guide
region: design
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/game-design/onboarding.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/game-design/onboarding-techniques.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/analytics/funnel-events.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AnalyticsService.yaml, Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [onboarding, ftue, funnel, analytics, retention, brain/design]
---
# Guide - First five minutes and onboarding funnels

**Use when:** designing what a brand-new player does from spawn to the first upgrade, and measuring where they leave. API facts are docs-read; the timings are my starting values.

## Key facts
- Roblox's onboarding docs judge a first-time experience by day-1 retention and by three goals: teach the essentials, get to the fun quickly, leave the player wanting more. They recommend visual guidance (arrows, highlights, trails) over text, contextual tutorials, and hints that appear after a delay.
- Funnel logging (server only; events are recorded from live servers, not Studio):
  - `AnalyticsService:LogOnboardingFunnelStepEvent(player, step: number, stepName: string?, customFields?)` for the one onboarding funnel.
  - `AnalyticsService:LogFunnelStepEvent(player, funnelName, funnelSessionId, step, stepName, customFields?)` for recurring funnels such as a shop flow; make the session id with `HttpService:GenerateGUID(false)`.
- Steps are numbered from 1 and should be logged once per player in order. Skipped step numbers make the chart misleading.
- The dashboard shows the share of players reaching each step; the biggest drop between two steps is the next thing to fix.

## Values: a five-minute script (starting values)
| Time | Player does | Game must do |
|---|---|---|
| 0 to 5 s | spawns | control is given at once; no cutscene, no menu wall; the goal is visible on screen |
| 5 to 20 s | first Act (click, jump, roll) | reward with sound and number pop within 0.2 s |
| 20 to 60 s | repeats 5 to 10 times | first purchase becomes affordable; an arrow points at it |
| 1 to 2 min | first upgrade | the next Act is visibly stronger; show the next goal |
| 2 to 3 min | second system appears (pet, tower, stage 2) | one new idea only |
| 3 to 5 min | reaches the first gate (new zone, wave 5, stage 10) | a celebration; show three things locked ahead |

Rules that follow:
- First reward within 20 s, first upgrade within 2 min, first "new place" within 5 min.
- At most one sentence of text per step; one instruction on screen at a time.
- Give starter currency so the first purchase is certain.
- No purchase prompt and no premium shop pop-up in the first 5 minutes.
- Early levels are cheap on purpose; the curve steepens later ([[Guide - Progression and pacing]]).

## Code
```lua
-- ModuleScript in ServerScriptService: one place that owns onboarding steps.
local AnalyticsService = game:GetService("AnalyticsService")

local Onboarding = {}

local STEPS = {
	"Spawned",        -- 1
	"FirstAction",    -- 2
	"FirstCurrency",  -- 3
	"FirstPurchase",  -- 4
	"FirstUpgradeUsed", -- 5
	"ReachedGate",    -- 6
}
local indexOf = {}
for i, name in STEPS do
	indexOf[name] = i
end

-- reached[userId] = highest step logged in this session
local reached: { [number]: number } = {}

-- savedStep comes from the player's saved data so a returning player is not logged twice.
function Onboarding.start(player: Player, savedStep: number)
	reached[player.UserId] = savedStep
	if savedStep < 1 then
		Onboarding.reach(player, "Spawned")
	end
end

function Onboarding.reach(player: Player, stepName: string): number
	local step = indexOf[stepName]
	local current = reached[player.UserId] or 0
	if not step or step ~= current + 1 then
		return current -- unknown, repeated or out of order: ignore
	end
	reached[player.UserId] = step
	AnalyticsService:LogOnboardingFunnelStepEvent(player, step, stepName)
	return step -- caller stores this in the player's data
end

function Onboarding.stop(player: Player)
	reached[player.UserId] = nil
end

return Onboarding
```
Call `Onboarding.reach(player, "FirstPurchase")` from the server code that performs the purchase, never from a remote the client can fire freely.

## Reading the funnel
| Drop between | Usual cause | First fix |
|---|---|---|
| 1 and 2 | player does not know the verb, or loading is slow | arrow on the first target; cut the join time |
| 2 and 3 | reward not noticed | bigger feedback, counter animation |
| 3 and 4 | shop not found or price too high | point at the shop; lower the first price |
| 4 and 5 | purchase did nothing visible | make the upgrade obvious |
| 5 and 6 | boredom before the gate | shorten the grind to the first gate |

## Pitfalls
- Logging steps on the client, or in an order that can skip numbers.
- Renumbering steps after launch: old and new data mix. Add a new funnel name instead.
- A tutorial that locks the camera or forces reading; players quit rather than read.
- Judging the funnel in Studio: no events are recorded there.
- Counting only completion. Time between steps matters too; log a duration in `customFields` if needed.

## Verify in Studio
Nothing here has been run. In the live game, confirm steps appear in the Creator Dashboard funnel view (data can take time to show) and that a rejoining player does not create a second step 1.

Related: [[bench-first-five-minutes]], Guide - Metrics that matter on Roblox (planned), [[Guide - Core loop design and one-page concept]], [[Recipe - Lobby and spawn design]]
