-- Park-Miller shuffle excerpt from balsa.lua, Tim Menzies, MIT license.
-- Run: lua src/attic/guru/shuffle.lua [seed] [size]
local floor = math.floor
local seed = 42

function srand(n)  seed = n end

function rand(  n)
  seed = (16807 * seed) % 2147483647
  return 1 + floor((n or 1) * seed / 2147483647) end

function shuffle(t)
  local u,k = {t[1]}
  for j = 2, #t do
    k = rand(j)
    u[j] = u[k]
    u[k] = t[j] end
  return u end

local n = tonumber(arg[2]) or 10
srand(tonumber(arg[1]) or 42)
local rows = {}
for j = 1, n do rows[j] = j end
print(table.concat(shuffle(rows),","))
