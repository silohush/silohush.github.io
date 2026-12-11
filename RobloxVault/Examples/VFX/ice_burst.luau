-- Generated from ice_burst by Tools/vfx_check.py. UNVERIFIED in Studio.
local module = {}

local function rgb(hex) return Color3.fromHex(hex) end

function module.build(parent: Instance, tier: string)
	local scale = {}
	scale["telegraph_ring"] = ({"low": 1, "mid": 1, "high": 1})[tier] or 0
	scale["core_shards"] = ({"low": 0.4, "mid": 0.7, "high": 1})[tier] or 0
	scale["snow_puff"] = ({"low": 0, "mid": 0.5, "high": 1})[tier] or 0
	scale["ice_mist"] = ({"low": 0, "mid": 0.5, "high": 1})[tier] or 0
	local made = {}
	do -- stage telegraph_ring (anticipation)
		if scale["telegraph_ring"] > 0 then
			local e = Instance.new("ParticleEmitter")
			e.Name = "telegraph_ring"
			e.Lifetime = NumberRange.new(0.4, 0.6)
			e.Size = NumberSequence.new(1.5, 0.2)
			e.Color = ColorSequence.new(rgb("#7fd8ff"))
			e.Rate = 30 * scale["telegraph_ring"]
			e.Enabled = false
			e.Parent = parent
			made["telegraph_ring"] = {emitter = e, burst = math.floor(0 * scale["telegraph_ring"])}
		end
	end
	do -- stage core_shards (core)
		if scale["core_shards"] > 0 then
			local e = Instance.new("ParticleEmitter")
			e.Name = "core_shards"
			e.Lifetime = NumberRange.new(0.5, 0.9)
			e.Size = NumberSequence.new(1.2, 0.1)
			e.Color = ColorSequence.new(rgb("#4aa8e8"))
			e.Rate = 0 * scale["core_shards"]
			e.Enabled = false
			e.Parent = parent
			made["core_shards"] = {emitter = e, burst = math.floor(24 * scale["core_shards"])}
		end
	end
	do -- stage snow_puff (core)
		if scale["snow_puff"] > 0 then
			local e = Instance.new("ParticleEmitter")
			e.Name = "snow_puff"
			e.Lifetime = NumberRange.new(0.8, 1.4)
			e.Size = NumberSequence.new(2.0, 4.0)
			e.Color = ColorSequence.new(rgb("#4aa8e8"))
			e.Rate = 0 * scale["snow_puff"]
			e.Enabled = false
			e.Parent = parent
			made["snow_puff"] = {emitter = e, burst = math.floor(30 * scale["snow_puff"])}
		end
	end
	do -- stage ice_mist (cleanup)
		if scale["ice_mist"] > 0 then
			local e = Instance.new("ParticleEmitter")
			e.Name = "ice_mist"
			e.Lifetime = NumberRange.new(1.2, 2.0)
			e.Size = NumberSequence.new(3, 6)
			e.Color = ColorSequence.new(rgb("#c8ecff"))
			e.Rate = 20 * scale["ice_mist"]
			e.Enabled = false
			e.Parent = parent
			made["ice_mist"] = {emitter = e, burst = math.floor(0 * scale["ice_mist"])}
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
