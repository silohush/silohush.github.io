-- Server-side validation for a "buy item" RemoteEvent. Plain Lua, Roblox services injected.
-- Rule: the client sends intent only. The server owns prices, balances and cooldowns.
local M = {}
M.CATALOG = { sword = 100, potion = 15, shield = 60 }
M.MAX_COUNT = 20
M.RATE = { capacity = 5, refill_per_s = 1 }

local function isFiniteInt(n) return type(n) == "number" and n == n and n ~= math.huge and n ~= -math.huge and n % 1 == 0 end

function M.validate(args)
  if type(args) ~= "table" then return nil, "args_not_table" end
  for k in pairs(args) do if k ~= "itemId" and k ~= "count" then return nil, "unexpected_field" end end
  if type(args.itemId) ~= "string" or #args.itemId > 32 then return nil, "bad_itemId" end
  if M.CATALOG[args.itemId] == nil then return nil, "unknown_item" end
  if not isFiniteInt(args.count) then return nil, "bad_count" end
  if args.count < 1 or args.count > M.MAX_COUNT then return nil, "count_out_of_range" end
  return { itemId = args.itemId, count = args.count }
end

function M.newLimiter(clock)
  local buckets = {}
  return function(userId)
    local now = clock(); local b = buckets[userId]
    if not b then b = { tokens = M.RATE.capacity, t = now }; buckets[userId] = b end
    b.tokens = math.min(M.RATE.capacity, b.tokens + (now - b.t) * M.RATE.refill_per_s); b.t = now
    if b.tokens < 1 then return false end
    b.tokens = b.tokens - 1; return true
  end
end

-- player: {userId, coins, inventory}. Returns ok, reason. Mutates only on success.
function M.handle(limiter, player, args)
  if not limiter(player.userId) then return false, "rate_limited" end
  local a, why = M.validate(args)
  if not a then return false, why end
  local cost = M.CATALOG[a.itemId] * a.count
  if player.coins < cost then return false, "insufficient_funds" end
  player.coins = player.coins - cost
  player.inventory[a.itemId] = (player.inventory[a.itemId] or 0) + a.count
  return true
end

return M
