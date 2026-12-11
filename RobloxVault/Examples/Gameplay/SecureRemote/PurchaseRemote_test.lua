local P = load_module("PurchaseRemote")
local function fresh(coins) local t = 0; return { t = function() return t end, adv = function(s) t = t + s end }, { userId = 1, coins = coins or 500, inventory = {} } end

test("valid purchase deducts server-priced cost", function()
  local c, pl = fresh(); local lim = P.newLimiter(c.t)
  local ok = P.handle(lim, pl, { itemId = "sword", count = 2 })
  truthy(ok); eq(pl.coins, 300); eq(pl.inventory.sword, 2)
end)

test("client cannot send a price", function()
  local c, pl = fresh(); local lim = P.newLimiter(c.t)
  local ok, why = P.handle(lim, pl, { itemId = "sword", count = 1, price = 0 })
  eq(ok, false); eq(why, "unexpected_field"); eq(pl.coins, 500)
end)

test("rejects malformed counts", function()
  local c, pl = fresh(); local lim = P.newLimiter(function() return c.t() end)
  for _, bad in ipairs({ -1, 0, 1.5, 21, 0/0, math.huge, -math.huge, "3", true }) do
    c.adv(10)
    local ok = P.handle(lim, pl, { itemId = "potion", count = bad })
    eq(ok, false, "count " .. tostring(bad))
  end
  eq(pl.coins, 500)
end)

test("rejects wrong types and unknown items", function()
  local c, pl = fresh(); local lim = P.newLimiter(c.t)
  local cases = { "str", 5, { itemId = 5, count = 1 }, { itemId = "nope", count = 1 }, { itemId = string.rep("x", 40), count = 1 }, {} }
  for i, args in ipairs(cases) do c.adv(10); eq((P.handle(lim, pl, args)), false, "case " .. i) end
end)

test("insufficient funds never goes negative", function()
  local c, pl = fresh(50); local lim = P.newLimiter(c.t)
  local ok, why = P.handle(lim, pl, { itemId = "sword", count = 1 })
  eq(ok, false); eq(why, "insufficient_funds"); eq(pl.coins, 50)
end)

test("rate limit blocks spam then refills", function()
  local c, pl = fresh(100000); local lim = P.newLimiter(c.t)
  local passed = 0
  for _ = 1, 20 do if P.handle(lim, pl, { itemId = "potion", count = 1 }) then passed = passed + 1 end end
  eq(passed, 5)
  c.adv(3)
  eq((P.handle(lim, pl, { itemId = "potion", count = 1 })), true)
end)

test("limits are per user", function()
  local c = { t = function() return 0 end }; local lim = P.newLimiter(c.t)
  local a = { userId = 1, coins = 1000, inventory = {} }; local b = { userId = 2, coins = 1000, inventory = {} }
  for _ = 1, 5 do P.handle(lim, a, { itemId = "potion", count = 1 }) end
  eq((P.handle(lim, a, { itemId = "potion", count = 1 })), false); eq((P.handle(lim, b, { itemId = "potion", count = 1 })), true)
end)
