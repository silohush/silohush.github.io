---
title: Pattern - Luau metatable classes with typed methods
type: pattern
region: luau
status: docs-read
verified: 2026-12-11
sources: [https://luau.org/types/object-oriented-programs/, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/luau/metatables.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/luau/type-checking.md, https://luau.org/compatibility/]
tags: [luau, metatables, oop, types, brain/luau]
---
# Pattern - Luau metatable classes with typed methods

**Use when:** many objects share behaviour and each owns state (weapons, NPC brains, UI widgets). Not for one-of-a-kind systems.

## Key facts
- `setmetatable(t, mt)` returns `t`. `getmetatable(t)` returns `mt`, or the value of `mt.__metatable` if that field is set (which also blocks further `setmetatable`).
- `__index` runs only when the key is missing from the table itself. If it is a table, the lookup continues there; if it is a function it is called as `(t, key)`.
- `__newindex` runs only on writes to missing keys. `rawget`, `rawset`, `rawequal`, `rawlen` bypass metamethods.
- Other metamethods: `__call`, `__tostring`, `__len`, `__eq`, `__lt`, `__le`, `__concat`, `__unm`, arithmetic (`__add __sub __mul __div __idiv __mod __pow`), `__iter`, `__mode`, `__metatable`.
- Luau has no `__gc` and no `__pairs`/`__ipairs` (`__iter` replaces them).
- Metamethods are read from the metatable directly. They are not found through an `__index` chain, so a subclass must copy `__tostring` and friends itself.
- Typing recipe from luau.org: describe the data as a table type, build the class type with `typeof(setmetatable({} :: Data, Class))`, then annotate `self` on every method. Define methods with a dot and an explicit `self`; callers still use `obj:method()`.
- `obj:method(a)` is `obj.method(obj, a)` and is the fastest call form for both tables and Instances.

## Code
ModuleScript `ReplicatedStorage/Shared/Weapon`:
```lua
--!strict
local Weapon = {}
Weapon.__index = Weapon

type WeaponData = {
	name: string,
	damage: number,
	cooldown: number,
	_lastFired: number,
}
export type Weapon = typeof(setmetatable({} :: WeaponData, Weapon))

function Weapon.new(name: string, damage: number, cooldown: number): Weapon
	local self = setmetatable({
		name = name,
		damage = damage,
		cooldown = cooldown,
		_lastFired = -math.huge,
	}, Weapon)
	return self
end

function Weapon.canFire(self: Weapon, now: number): boolean
	return now - self._lastFired >= self.cooldown
end

function Weapon.fire(self: Weapon, now: number): number
	if not self:canFire(now) then
		return 0
	end
	self._lastFired = now
	return self.damage
end

function Weapon.__tostring(self: Weapon): string
	return `Weapon({self.name}, {self.damage} dmg)`
end

-- Inheritance, one level: Shotgun falls back to Weapon for anything it does not define.
local Shotgun = setmetatable({}, { __index = Weapon })
Shotgun.__index = Shotgun
Shotgun.__tostring = Weapon.__tostring -- metamethods are not inherited through __index

-- The subclass type is the parent type plus the new fields. Overrides keep the parent signature.
export type Shotgun = Weapon & { pellets: number }

function Shotgun.new(name: string, damagePerPellet: number, pellets: number): Shotgun
	local self = Weapon.new(name, damagePerPellet, 1.2) :: any
	self.pellets = pellets
	return setmetatable(self, Shotgun) :: any
end

function Shotgun.fire(self: Shotgun, now: number): number
	local base = Weapon.fire(self, now) -- call the parent implementation explicitly
	return base * self.pellets
end

return { Weapon = Weapon, Shotgun = Shotgun }
```
Usage from any script:
```lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Weapons = require(ReplicatedStorage.Shared.Weapon)

local pistol = Weapons.Weapon.new("Pistol", 12, 0.4)
print(pistol:fire(os.clock()), tostring(pistol)) --> 12  Weapon(Pistol, 12 dmg)

local pump = Weapons.Shotgun.new("Pump", 6, 8)
print(pump:fire(os.clock())) --> 48
print(pump:canFire(os.clock())) --> false, inherited from Weapon
```

## When not to use a class
- One instance for the whole game (a round manager, a data service): use a plain module table with functions and module-level locals.
- Pure data that crosses a remote, a BindableEvent or a DataStore: metatables are stripped in transit, so the receiver gets a table with no methods. Send plain tables and rebuild objects on the other side.
- Thousands of tiny objects updated every frame: parallel arrays (struct of arrays) are cheaper than objects with metatables.
- Deep hierarchies. Keep inheritance to one level and prefer composition (a `Weapon` that holds a `Cooldown`) beyond that.

## Pitfalls
- Forgetting `Class.__index = Class` gives `attempt to call missing method 'fire' of table`.
- Calling `obj.method()` with a dot drops `self`; the first real argument becomes `self`.
- Storing per-object state on the class table (`Weapon.ammo = 30` then mutating it) shares it between every instance. Mutable state belongs in `new`.
- Object lifetime is manual. Give anything that connects events a `Destroy` method and call it.
- The subclass `new` casts through `any` because the checker cannot follow a metatable swap; keep that cast inside the constructor only.

## Verify in Studio
The module was executed in the standalone Luau CLI (printed `12 0` for two quick shots and `48` for the shotgun) and passes strict analysis in both the old and new type solvers. It has not been run in Studio; check Script Analysis there because Studio's solver version may differ.

Related: [[Reference - Luau type annotations and strict mode]], [[Guide - ModuleScript structure and require rules]], [[Pattern - Events connections and a cleaner module]]
