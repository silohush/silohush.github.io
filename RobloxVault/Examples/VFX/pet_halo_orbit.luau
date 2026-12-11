-- Pet halo orbit driver. LocalScript (client). UNVERIFIED in Studio.
-- Moves three Attachments in a circle around a pet's root part so the emitters built by pet_halo.luau leave orbiting trails of particles.
-- One RenderStepped connection drives every pet; pets farther than MAX_DISTANCE are skipped.
local RunService = game:GetService("RunService")
local CollectionService = game:GetService("CollectionService")
local Workspace = game:GetService("Workspace")

local TAG = "PetHalo"            -- tag the pet's root BasePart with this
local RADIUS = 1.6               -- studs (starting value)
local HEIGHT = 0.6               -- studs above the root centre (starting value)
local SPEED = 2.2                -- radians per second (starting value)
local WISPS = 3
local MAX_DISTANCE = 120         -- studs (starting value)

local halos: {[BasePart]: {Attachment}} = {}

local function add(root: Instance)
	if not root:IsA("BasePart") or halos[root] then return end
	local list = {}
	for i = 1, WISPS do
		local a = Instance.new("Attachment")
		a.Name = "HaloWisp" .. i
		a.Parent = root
		list[i] = a
	end
	halos[root] = list
end

local function remove(root: Instance)
	local list = halos[root :: BasePart]
	if not list then return end
	for _, a in list do a:Destroy() end
	halos[root :: BasePart] = nil
end

for _, inst in CollectionService:GetTagged(TAG) do add(inst) end
CollectionService:GetInstanceAddedSignal(TAG):Connect(add)
CollectionService:GetInstanceRemovedSignal(TAG):Connect(remove)

local t = 0
RunService.RenderStepped:Connect(function(dt: number)
	t += dt * SPEED
	local camera = Workspace.CurrentCamera
	if not camera then return end
	local camPos = camera.CFrame.Position
	for root, list in halos do
		if (root.Position - camPos).Magnitude <= MAX_DISTANCE then
			for i, a in list do
				local angle = t + (i - 1) * (2 * math.pi / WISPS)
				a.Position = Vector3.new(math.cos(angle) * RADIUS, HEIGHT + math.sin(angle * 2) * 0.25, math.sin(angle) * RADIUS)
			end
		end
	end
end)
