#!/usr/bin/env lua
-- qry.lua : qry.py again, in Lua: a tiny SQL whose verbs are closures.
-- A verb takes an iterator of rows and returns another. Nothing runs
-- until something loops over the last one. No screen here: qrytui.lua
-- loads this file and draws what it returns.
--   local q = require "qry"
--   local T = q.tables(q.the.dir)
--   for r in q.qry(T.cust, {where = q.Eq(q.c.country, "Germany")}) do ...
--   lua qry.lua --all      run every test (--demos: each query in demos/)
local M = {}
local HERE = arg and arg[0]:match("^(.*)/") or "."
M.the = {dir   = HERE .. "/../../etc/data/northwind",
         demos = HERE .. "/demos"}

-- -- expressions : {op, args...}, a column name, or a constant -----------
local Expr, OPS, AGGS = {}, {}, {}
local SHOW = {Lt = "<", Le = "<=", Gt = ">", Ge = ">=", Eq = "==",
              Ne = "~=", Add = "+", Sub = "-", Mul = "*", Div = "/",
              And = "and", Or = "or"}

local function fold(f)
  -- f(a, b) again, for any number of arguments: And(a, b, c).
  return function(x, ...)
    for _, y in ipairs({...}) do x = f(x, y) end
    return x end end

for k, s in pairs(SHOW) do     -- one symbol: how to print, and how to do
  local f = load("return function(a, b) return a " .. s .. " b end")
  OPS[k] = fold(f()) end

function OPS.Neg(a) return -a end
function OPS.Not(a) return not a end
function OPS.In(x, xs)
  for _, y in ipairs(xs) do if x == y then return true end end
  return false end

function AGGS.Count(xs) return #xs end
function AGGS.Min(xs) return math.min(table.unpack(xs)) end
function AGGS.Max(xs) return math.max(table.unpack(xs)) end
function AGGS.Mean(xs) return AGGS.Sum(xs) / #xs end
function AGGS.Sum(xs)
  local n = 0; for _, x in ipairs(xs) do n = n + x end; return n end

local function builder(k)
  return function(...) return setmetatable({k, ...}, Expr) end end

for k in pairs(OPS)  do M[k] = builder(k) end    -- M.Gt(x, y)
for k in pairs(AGGS) do M[k] = builder(k) end    -- M.Sum(x)

local function str(x)
  if type(x) ~= "table" or getmetatable(x) == Expr then
    return tostring(x) end
  local t = {}; for j, y in ipairs(x) do t[j] = str(y) end
  return "{" .. table.concat(t, ", ") .. "}" end

function Expr.__tostring(x)
  -- A query prints the way Lua would write it.
  local t, s = {}, SHOW[x[1]]
  for j = 2, #x do t[j - 1] = str(x[j]) end
  if s then return "(" .. table.concat(t, " " .. s .. " ") .. ")" end
  return x[1]:lower() .. "(" .. table.concat(t, ", ") .. ")" end

local function same(_, k) return k end
M.c = setmetatable({}, {__index = same})   -- c.price is the string "price"

local function key(r, x)
  -- The key of row r that x names: in full, or as a unique short name.
  -- r[0] lists the keys of r, in order (a Lua table keeps no order).
  if r[x] ~= nil then return x end
  local ks = {}
  for _, k in ipairs(r[0]) do
    if k:sub(-#x - 1) == "." .. x then ks[#ks + 1] = k end end
  if #ks > 1 then
    error(x .. " could be any of " .. table.concat(ks, " "), 0) end
  return ks[1] end

function M.ev(x, r)
  -- Value of x on row r: x is {op, args...}, a column name, or a constant.
  if getmetatable(x) == Expr then
    local t = {}
    for j = 2, #x do t[j - 1] = M.ev(x[j], r) end
    return OPS[x[1]](table.unpack(t, 1, #x - 1)) end
  if type(x) == "string" then
    local k = key(r, x); if k then return r[k] end end
  return x end

-- -- rows : iterators (functions that give the next row, then nil) -------
local Table = {}

function M.each(t)
  local j = 0
  return function() j = j + 1; return t[j] end end

function M.list(x)
  -- All the rows of x: a Table, a list of rows, or an iterator.
  if type(x) ~= "function" then
    return getmetatable(x) == Table and x._rows or x end
  local t = {}; for r in x do t[#t + 1] = r end; return t end

function M.iter(x)
  return type(x) == "function" and x or M.each(M.list(x)) end

-- -- verbs : each takes rows, returns rows -------------------------------
local function merge(x, y, names)
  local r = {[0] = names}
  for _, k in ipairs(x[0]) do r[k] = x[k] end
  for _, k in ipairs(y[0]) do r[k] = y[k] end
  return r end

function M.join(rows, other, on)
  -- Pair rows with other's rows where on is true. Eq(a, b) is indexed.
  other = M.list(other)
  local a, b, y1, d, names = on[2], on[3], other[1], nil, nil
  if on[1] == "Eq" and y1 then
    if type(b) == "string" and not key(y1, b) then a, b = b, a end
    if type(b) == "string" and key(y1, b) then   -- b is other's column
      d = {}
      for _, y in ipairs(other) do
        local k = M.ev(b, y); d[k] = d[k] or {}; table.insert(d[k], y)
      end end end
  local x, ys, j = nil, {}, 0
  return function()
    while true do
      j = j + 1
      if ys[j] then
        names = names or table.move(ys[j][0], 1, #ys[j][0], #x[0] + 1,
                                    table.move(x[0], 1, #x[0], 1, {}))
        local xy = merge(x, ys[j], names)
        if d or M.ev(on, xy) then return xy end
      else
        x = rows(); if not x then return end
        ys, j = d and (d[M.ev(a, x)] or {}) or other, 0 end end end end

function M.where(rows, x)
  -- Keep the rows where x is true.
  return function()
    for r in rows do if M.ev(x, r) then return r end end end end

function M.group(rows, x)
  -- x = {by, {name = Agg(y), ...}}: one row per value of by, plus each
  -- named aggregate (in alphabetical order).
  local by, aggs, d, ks, names, out = x[1], x[2] or {}, {}, {}, {}, {}
  for name in pairs(aggs) do names[#names + 1] = name end
  table.sort(names); table.insert(names, 1, tostring(by))
  for r in rows do
    local k = M.ev(by, r)
    if not d[k] then d[k] = {}; ks[#ks + 1] = k end
    table.insert(d[k], r) end
  for i, k in ipairs(ks) do
    out[i] = {[0] = names, [names[1]] = k}
    for j = 2, #names do
      local a, xs = aggs[names[j]], {}
      for n, r in ipairs(d[k]) do xs[n] = M.ev(a[2], r) end
      out[i][names[j]] = AGGS[a[1]](xs) end end
  return M.each(out) end

function M.sort(rows, x)
  -- Smallest x first (use Neg for largest first). Ties keep their order.
  local t, ks, ix = M.list(rows), {}, {}
  local function before(i, j)
    if ks[i] == ks[j] then return i < j end
    return ks[i] < ks[j] end
  for j, r in ipairs(t) do ks[j], ix[j] = M.ev(x, r), j end
  table.sort(ix, before)
  for j, i in ipairs(ix) do ix[j] = t[i] end
  return M.each(ix) end

function M.select(rows, x)
  -- Each row becomes x's value: a list keeps columns, name = y names
  -- values (in alphabetical order), and one expression gives "value".
  local names, xs = {}, {}
  if type(x) ~= "table" or getmetatable(x) == Expr then
    names, xs = {"value"}, {x}
  elseif #x > 0 then
    for j, k in ipairs(x) do names[j], xs[j] = tostring(k), k end
  else
    for k in pairs(x) do names[#names + 1] = k end
    table.sort(names)
    for j, k in ipairs(names) do xs[j] = x[k] end end
  return function()
    local r = rows(); if not r then return end
    local out = {[0] = names}
    for j, k in ipairs(names) do out[k] = M.ev(xs[j], r) end
    return out end end

function M.distinct(rows)
  -- Drop repeats.
  local seen = {}
  return function()
    for r in rows do
      local t = {}
      for j, k in ipairs(r[0]) do t[j] = tostring(r[k]) end
      local s = table.concat(t, "\0")
      if not seen[s] then seen[s] = true; return r end end end end

function M.limit(rows, n)
  -- Stop after n rows: no more are asked for, so no more are read.
  return function()
    n = n - 1; if n >= 0 then return rows() end end end

-- -- qry : the verbs, chained --------------------------------------------
M.ORDER = {"join", "where", "group", "having", "sort", "select",
           "distinct", "limit"}
M.VERBS = {join = M.join, where = M.where, group = M.group,
           having = M.where, sort = M.sort, select = M.select,
           distinct = M.distinct, limit = M.limit}
M.OPS, M.AGGS = OPS, AGGS

function M.qry(rows, kw)
  -- An iterator over rows, after each verb named in kw. join takes one
  -- {table, on}, or a list of them.
  rows = M.iter(rows)
  for _, verb in ipairs(M.ORDER) do
    local x = kw and kw[verb]
    if x and verb == "join" then
      for _, pair in ipairs(getmetatable(x[2]) == Expr and {x} or x) do
        rows = M.join(rows, pair[1], pair[2]) end
    elseif x then rows = M.VERBS[verb](rows, x) end end
  return rows end

-- -- tables : csv files, and queries kept as text ------------------------
function Table.__index(t, k)
  -- T.prod.price is the name "prod.price".
  local s = t._name .. "." .. k
  for _, name in ipairs(t._names) do if name == s then return s end end
  error("no column " .. s, 0) end

local function coerce(s)
  local n = tonumber(s)
  if n then return n end
  if s == "True" or s == "False" then return s == "True" end
  return (s:match("^%s*(.-)%s*$")) end

function M.Table(name, file)
  -- The rows of one csv file, each keyed by "name.column".
  local t = {_name = name, _rows = {}}
  for line in io.lines(file) do
    local r, j = {[0] = t._names}, 0
    for s in (line .. ","):gmatch("([^,]*),") do
      j = j + 1
      if t._names then r[t._names[j]] = coerce(s)
      else r[j] = name .. "." .. s end end
    if t._names then t._rows[#t._rows + 1] = r
    else r[0] = nil; t._names = r end end
  return setmetatable(t, Table) end

function M.ls(dir, ext)
  -- The files in dir that end in ext, sorted, without the ext.
  local t, p = {}, assert(io.popen('ls "' .. dir .. '"'))
  for f in p:lines() do
    if f:sub(-#ext) == ext then t[#t + 1] = f:sub(1, -#ext - 1) end end
  p:close(); return t end

local function notable(_, k) error("no table " .. k, 0) end

function M.tables(dir)
  -- T.name is the Table of dir/name.csv.
  local T = {}
  for _, k in ipairs(M.ls(dir, ".csv")) do
    T[k] = M.Table(k, dir .. "/" .. k .. ".csv") end
  return setmetatable(T, {__index = notable}) end

function M.run(text, T)
  -- Rows of the query in text, which may use qry, c, T and the builders,
  -- and nothing else.
  local env = {qry = M.qry, c = M.c, T = T}
  for k in pairs(OPS)  do env[k] = M[k] end
  for k in pairs(AGGS) do env[k] = M[k] end
  local f, err = load("return " .. text, "query", "t", env)
  if not f then error(err, 0) end
  return M.list(f()) end

-- -- eg : tests (each one checks its answer) -----------------------------
local eg = {}
local CARS = {{[0] = {"mpg", "cyl"}, mpg = 30, cyl = 4},
              {[0] = {"mpg", "cyl"}, mpg = 12, cyl = 8},
              {[0] = {"mpg", "cyl"}, mpg = 25, cyl = 4}}

function eg.expr()
  -- builders make data, which prints as the query it means
  local c = M.c
  local s = tostring(M.And(M.Gt(c.mpg, 20), M.In(c.cyl, {4, 6})))
  print("  " .. s); assert(s == "((mpg > 20) and in(cyl, {4, 6}))") end

function eg.where()
  local t = M.list(M.qry(CARS, {where = M.Gt(M.c.mpg, 20)}))
  assert(#t == 2 and t[2].mpg == 25) end

function eg.lazy()
  -- limit=1 reads one row, though three are there
  local n = 0
  local function rows() n = n + 1; return CARS[n] end
  local t = M.list(M.qry(rows, {limit = 1}))
  print("  rows read: " .. n); assert(#t == 1 and n == 1) end

function eg.group()
  local t = M.list(M.qry(CARS, {group = {M.c.cyl, {n = M.Count(M.c.mpg),
                                 mpg = M.Mean(M.c.mpg)}},
                                sort = M.c.cyl}))
  assert(#t == 2 and t[1].n == 2 and t[1].mpg == 27.5) end

function eg.demos()
  -- every query in -demos runs, and finds some rows
  local T = M.tables(M.the.dir)
  for _, f in ipairs(M.ls(M.the.demos, ".qrl")) do
    local fp = assert(io.open(M.the.demos .. "/" .. f .. ".qrl"))
    local rows = M.run(fp:read("a"), T); fp:close()
    print(("  %-14s %5d rows"):format(f, #rows))
    assert(#rows > 0, f) end end

function eg.all()
  for _, k in ipairs{"expr", "where", "lazy", "group", "demos"} do
    print("# " .. k); eg[k]() end end

if arg and arg[0]:match("[^/]*$") == "qry.lua" then
  for _, s in ipairs(arg) do eg[s:gsub("^%-+", "")]() end end

return M
