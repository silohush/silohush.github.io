-- Generated from pet_halo by Tools/vfx_check.py. UNVERIFIED in Studio.
local module = {}

local function rgb(hex) return Color3.fromHex(hex) end

function module.build(parent: Instance, tier: string)
	local scale = {}
	scale["equip_pop"] = ({"low": 0.5, "mid": 1, "high": 1})[tier] or 0
	scale["orbit_wisps"] = ({"low": 0.6, "mid": 1, "high": 1})[tier] or 0
	scale["sparkles"] = ({"low": 0, "mid": 0.5, "high": 1})[tier] or 0
	scale["ground_ring_motes"] = ({"low": 0, "mid": 0.5, "high": 1})[tier] or 0
	local made = {}
	do -- stage equip_pop (anticipation)
		if scale["equip_pop"] > 0 then
			local e = Instance.new("ParticleEmitter")
			e.Name = "equip_pop"
			e.Lifetime = NumberRange.new(0.3, 0.5)
			e.Size = NumberSequence.new(0.6, 0.0)
			e.Color = ColorSequence.new(rgb("#2f7fc0"))
			e.Rate = 0 * scale["equip_pop"]
			e.Enabled = false
			e.Parent = parent
			made["equip_pop"] = {emitter = e, burst = math.floor(10 * scale["equip_pop"])}
		end
	end
	do -- stage orbit_wisps (core)
		if scale["orbit_wisps"] > 0 then
			local e = Instance.new("ParticleEmitter")
			e.Name = "orbit_wisps"
			e.Lifetime = NumberRange.new(0.7, 1.1)
			e.Size = NumberSequence.new(0.45, 0.0)
			e.Color = ColorSequence.new(rgb("#2f7fc0"))
			e.Rate = 5 * scale["orbit_wisps"]
			e.Enabled = false
			e.Parent = parent
			made["orbit_wisps"] = {emitter = e, burst = math.floor(0 * scale["orbit_wisps"])}
		end
	end
	do -- stage sparkles (core)
		if scale["sparkles"] > 0 then
			local e = Instance.new("ParticleEmitter")
			e.Name = "sparkles"
			e.Lifetime = NumberRange.new(0.5, 0.9)
			e.Size = NumberSequence.new(0.25, 0.0)
			e.Color = ColorSequence.new(rgb("#3a8fd0"))
			e.Rate = 4 * scale["sparkles"]
			e.Enabled = false
			e.Parent = parent
			made["sparkles"] = {emitter = e, burst = math.floor(0 * scale["sparkles"])}
		end
	end
	do -- stage ground_ring_motes (cleanup)
		if scale["ground_ring_motes"] > 0 then
			local e = Instance.new("ParticleEmitter")
			e.Name = "ground_ring_motes"
			e.Lifetime = NumberRange.new(1.0, 1.6)
			e.Size = NumberSequence.new(0.3, 0.0)
			e.Color = ColorSequence.new(rgb("#bfe6ff"))
			e.Rate = 3 * scale["ground_ring_motes"]
			e.Enabled = false
			e.Parent = parent
			made["ground_ring_motes"] = {emitter = e, burst = math.floor(0 * scale["ground_ring_motes"])}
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
