-- Session-locked player data with retries, migrations and defaults.
-- Luau-compatible plain Lua. Roblox services are injected: store (GlobalDataStore-like), clock(), wait(seconds), jobId.
-- UpdateAsync contract assumed: store:UpdateAsync(key, function(old) return new end) returns new (or nil if the transform returned nil).
local M = {}
M.LOCK_TIMEOUT = 1800 -- seconds before another server may take over a dead lock (assumption: autosave runs far more often)
M.CURRENT_VERSION = 3
M.DEFAULTS = { coins = 0, inventory = {}, settings = { music = true } }

local function deepcopy(t)
  if type(t) ~= "table" then return t end
  local r = {}
  for k, v in pairs(t) do r[k] = deepcopy(v) end
  return r
end

local function fill(data, defaults)
  for k, v in pairs(defaults) do
    if data[k] == nil then data[k] = deepcopy(v)
    elseif type(v) == "table" and type(data[k]) == "table" then fill(data[k], v) end
  end
end

-- Migrations: each step lifts version n to n+1. Never delete an old step.
M.migrations = {
  [1] = function(d) d.inventory = d.items or {}; d.items = nil end,       -- v1 stored items under `items`
  [2] = function(d) d.settings = d.settings or {}; if d.music ~= nil then d.settings.music = d.music; d.music = nil end end,
}

function M.migrate(data)
  local v = data._v or 1
  while v < M.CURRENT_VERSION do
    local step = M.migrations[v]
    if step then step(data) end
    v = v + 1
  end
  data._v = M.CURRENT_VERSION
  return data
end

function M.retry(fn, wait, attempts, base)
  local last
  for i = 1, attempts do
    local ok, res = pcall(fn)
    if ok then return true, res end
    last = res
    if i < attempts then wait(base * 2 ^ (i - 1)) end
  end
  return false, last
end

-- Returns session or nil, reason
function M.load(env, key)
  local result
  local ok, err = M.retry(function()
    env.store:UpdateAsync(key, function(old)
      old = old or { data = {}, lock = nil }
      local now = env.clock()
      if old.lock and old.lock.job ~= env.jobId and now - old.lock.t < M.LOCK_TIMEOUT then
        result = { refused = true }
        return nil -- leave the record untouched
      end
      old.lock = { job = env.jobId, t = now }
      local data = M.migrate(old.data or {})
      fill(data, M.DEFAULTS)
      old.data = data
      result = { data = deepcopy(data) }
      return old
    end)
  end, env.wait, 5, 1)
  if not ok then return nil, "datastore_unavailable: " .. tostring(err) end
  if result and result.refused then return nil, "session_locked" end
  return { key = key, data = result.data, env = env, released = false }
end

function M.save(session, release)
  if session.released then return false, "already_released" end
  local ok, err = M.retry(function()
    session.env.store:UpdateAsync(session.key, function(old)
      if not old or not old.lock or old.lock.job ~= session.env.jobId then error("lock_lost") end
      old.data = deepcopy(session.data)
      if release then old.lock = nil else old.lock.t = session.env.clock() end
      return old
    end)
  end, session.env.wait, 5, 1)
  if not ok then return false, tostring(err) end
  if release then session.released = true end
  return true
end

return M
