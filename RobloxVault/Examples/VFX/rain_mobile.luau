-- Generated from rain_mobile by Tools/vfx_check.py. UNVERIFIED in Studio.
local module = {}

local function rgb(hex) return Color3.fromHex(hex) end

function module.build(parent: Instance, tier: string)
	local scale = {}
	scale["ramp_in_clouds_hint"] = ({"low": 0, "mid": 0.5, "high": 1})[tier] or 0
	scale["rain_streaks"] = ({"low": 1, "mid": 2.5, "high": 5})[tier] or 0
	scale["ground_splash"] = ({"low": 0, "mid": 1, "high": 2})[tier] or 0
	scale["fade_out_mist"] = ({"low": 0, "mid": 0.5, "high": 1})[tier] or 0
	local made = {}
	do -- stage ramp_in_clouds_hint (anticipation)
		if scale["ramp_in_clouds_hint"] > 0 then
			local e = Instance.new("ParticleEmitter")
			e.Name = "ramp_in_clouds_hint"
			e.Lifetime = NumberRange.new(3, 5)
			e.Size = NumberSequence.new(8, 10)
			e.Color = ColorSequence.new(rgb("#6b7a88"))
			e.Rate = 4 * scale["ramp_in_clouds_hint"]
			e.Enabled = false
			e.Parent = parent
			made["ramp_in_clouds_hint"] = {emitter = e, burst = math.floor(0 * scale["ramp_in_clouds_hint"])}
		end
	end
	do -- stage rain_streaks (core)
		if scale["rain_streaks"] > 0 then
			local e = Instance.new("ParticleEmitter")
			e.Name = "rain_streaks"
			e.Lifetime = NumberRange.new(1.0, 1.5)
			e.Size = NumberSequence.new(0.12, 0.12)
			e.Color = ColorSequence.new(rgb("#2f7fc0"))
			e.Rate = 60 * scale["rain_streaks"]
			e.Enabled = false
			e.Parent = parent
			made["rain_streaks"] = {emitter = e, burst = math.floor(0 * scale["rain_streaks"])}
		end
	end
	do -- stage ground_splash (core)
		if scale["ground_splash"] > 0 then
			local e = Instance.new("ParticleEmitter")
			e.Name = "ground_splash"
			e.Lifetime = NumberRange.new(0.25, 0.4)
			e.Size = NumberSequence.new(0.4, 0.1)
			e.Color = ColorSequence.new(rgb("#4aa8e8"))
			e.Rate = 18 * scale["ground_splash"]
			e.Enabled = false
			e.Parent = parent
			made["ground_splash"] = {emitter = e, burst = math.floor(0 * scale["ground_splash"])}
		end
	end
	do -- stage fade_out_mist (cleanup)
		if scale["fade_out_mist"] > 0 then
			local e = Instance.new("ParticleEmitter")
			e.Name = "fade_out_mist"
			e.Lifetime = NumberRange.new(4, 6)
			e.Size = NumberSequence.new(10, 12)
			e.Color = ColorSequence.new(rgb("#8899aa"))
			e.Rate = 2 * scale["fade_out_mist"]
			e.Enabled = false
			e.Parent = parent
			made["fade_out_mist"] = {emitter = e, burst = math.floor(0 * scale["fade_out_mist"])}
		end
	end
	return made
end

function module.play(made, duration: number)
	for _, m in made do
		if m.burst > 0 then m.emitter:Emit(m.burst) else m.emitter.Enabled = true end
	end
	task.delay(duration, function() for _, m in made do m.emitter.Enabled = false end end)
end

return module
