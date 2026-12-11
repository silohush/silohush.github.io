local S = load_module("SessionData")

local function makeStore()
  local st = { records = {}, fail = 0, calls = 0 }
  function st:UpdateAsync(key, fn)
    self.calls = self.calls + 1
    if self.fail > 0 then self.fail = self.fail - 1; error("transient") end
    local new = fn(self.records[key])
    if new ~= nil then self.records[key] = new end
    return new
  end
  return st
end
local function env(store, job, t) local now = t or 100; return { store = store, jobId = job, clock = function() return now end, wait = function() end, set = function(x) now = x end } end

test("new player gets defaults and a lock", function()
  local st = makeStore(); local e = env(st, "A")
  local s = S.load(e, "p1")
  eq(s.data.coins, 0); eq(s.data.settings.music, true); eq(st.records.p1.lock.job, "A"); eq(s.data._v, 3)
end)

test("defaults are copied, not shared", function()
  local st = makeStore(); local s = S.load(env(st, "A"), "p1")
  s.data.inventory.sword = 1
  eq(S.DEFAULTS.inventory.sword, nil)
end)

test("migrates v1 -> v3", function()
  local st = makeStore()
  st.records.p1 = { data = { items = { axe = 2 }, music = false }, lock = nil }
  local s = S.load(env(st, "A"), "p1")
  eq(s.data.inventory.axe, 2); eq(s.data.items, nil); eq(s.data.settings.music, false); eq(s.data.music, nil); eq(s.data._v, 3)
end)

test("retries transient failures and succeeds", function()
  local st = makeStore(); st.fail = 3
  local s = S.load(env(st, "A"), "p1")
  truthy(s, "should load after 3 failures"); eq(st.calls, 4)
end)

test("gives up after 5 attempts with a reason", function()
  local st = makeStore(); st.fail = 99
  local s, why = S.load(env(st, "A"), "p1")
  eq(s, nil); truthy(tostring(why):find("datastore_unavailable"))
  eq(st.calls, 5)
end)

test("second server is refused while lock is fresh", function()
  local st = makeStore(); S.load(env(st, "A", 100), "p1")
  local s, why = S.load(env(st, "B", 200), "p1")
  eq(s, nil); eq(why, "session_locked"); eq(st.records.p1.lock.job, "A")
end)

test("second server takes over a stale lock", function()
  local st = makeStore(); S.load(env(st, "A", 100), "p1")
  local s = S.load(env(st, "B", 100 + S.LOCK_TIMEOUT + 1), "p1")
  truthy(s); eq(st.records.p1.lock.job, "B")
end)

test("save then release clears the lock and persists data", function()
  local st = makeStore(); local e = env(st, "A"); local s = S.load(e, "p1")
  s.data.coins = 50
  truthy(S.save(s, true)); eq(st.records.p1.data.coins, 50); eq(st.records.p1.lock, nil)
  local ok, why = S.save(s, true); eq(ok, false); eq(why, "already_released")
end)

test("save refuses to overwrite after the lock was taken over", function()
  local st = makeStore(); local e = env(st, "A", 100); local s = S.load(e, "p1")
  S.load(env(st, "B", 100 + S.LOCK_TIMEOUT + 5), "p1")
  s.data.coins = 999
  local ok, why = S.save(s, false)
  eq(ok, false); truthy(tostring(why):find("lock_lost")); eq(st.records.p1.data.coins, 0)
end)

test("migrate is idempotent", function()
  local d = S.migrate({ items = { a = 1 } }); local again = S.migrate(d)
  eq(again.inventory.a, 1); eq(again._v, 3)
end)
