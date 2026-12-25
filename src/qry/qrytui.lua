#!/usr/bin/env lua
-- qrytui.lua : a browser for qry.lua. Left: the demos (the .qrl files in
-- -demos) and the tables (the csv files in -dir). Top right: the chosen
-- demo's query. Bottom right: the rows it returns, or its error. All the
-- querying is qry.lua's and all the drawing is tui.lua's; this file only
-- says what is on the screen.
--  pick  up/down (k/j) a demo; it runs at once
--  edit  enter opens the query in -editor (nano); save, exit: it reruns
--        edits go to a scratch copy (marked *);   r throws that away
--  see   s the tables' columns     [ ] (pgup/pgdn) scroll     q quit
-- usage: lua qrytui.lua [-dir D] [-demos D] [-editor E]
local HERE = arg[0]:match("^(.*)/") or "."
package.path = HERE .. "/?.lua;" .. package.path
local tui, qry = require "tui", require "qry"
local the  = qry.the
the.editor = "nano --rcfile=" .. HERE .. "/qry.nanorc"
local MENU = " ↑↓ demo   enter edit   r reset   s columns   [ ] scroll" ..
             "   q quit"

-- -- model : the demos, and the one now showing --------------------------
local function path(ui)
  -- The chosen demo's file: its scratch copy, if there is one.
  local f = ui.files[ui.at]
  return ui.tmp[f] or the.demos .. "/" .. f .. ".qrl" end

local function fresh(ui)
  -- (Re)list the demos; read the chosen one; run it: rows, or an error.
  ui.files = tui.ls(the.demos, ".qrl")
  ui.at = (ui.at - 1) % #ui.files + 1
  ui.top, ui.cols = 0, false
  ui.text = tui.slurp(path(ui))
  ui.ok, ui.rows = pcall(qry.run, ui.text, ui.T)
  return ui end

local function edit(ui)
  -- Edit a scratch copy of the chosen demo; come back and rerun.
  local f = ui.files[ui.at]
  if not ui.tmp[f] then
    ui.tmp[f] = tui.tmp(".qrl"); tui.spit(ui.tmp[f], ui.text) end
  tui.edit(the.editor, ui.tmp[f]); fresh(ui) end

local function press(ui, k)
  -- Act on key k; false means quit.
  local f = ui.files[ui.at]
  if     k == "j" or k == "down" then ui.at = ui.at + 1; fresh(ui)
  elseif k == "k" or k == "up"   then ui.at = ui.at - 1; fresh(ui)
  elseif k == "enter" then edit(ui)
  elseif k == "r" then
    if ui.tmp[f] then os.remove(ui.tmp[f]); ui.tmp[f] = nil end
    fresh(ui)
  elseif k == "s" then ui.cols = not ui.cols; ui.top = 0
  elseif k == "]" or k == "pgdn" then ui.top = ui.top + 10
  elseif k == "[" or k == "pgup" then ui.top = math.max(0, ui.top - 10) end
  return k ~= "q" end

-- -- views : what goes in each box ---------------------------------------
local function word(s)
  -- The ink of a word: a builder, or a verb (which ends in =), or none.
  return (qry.OPS[s] or qry.AGGS[s]) and tui.MAGENTA or
         s:sub(-1) == "=" and qry.VERBS[s:sub(1, -2)] and tui.CYAN end

local KINDS = {{"^%-%-.*", tui.BLUE}, {'^"[^"]*"', tui.RED},
               {"^'[^']*'", tui.RED}, {"^[cT]%.[%w_.]+", tui.YELLOW},
               {"^%d+%.?%d*", tui.GREEN}, {"^[%a_][%w_]*=?", word}}

local function paint(s, w) return tui.paint(s, w, KINDS) end

local function short(k) return k:match("^[%w_]+%.([%w_]+)$") or k end

local function cell(v)
  return math.type(v) == "float" and ("%.2f"):format(v) or tostring(v) end

local function rows(ui, w)
  -- The query's rows as a grid (a column's short name, if no other
  -- column shares it); or its error; or a note that there are none.
  local rs, n, heads, cells = ui.rows, {}, {}, {}
  if not ui.ok then
    local words = {}
    for s in tostring(rs):gmatch("%S+") do words[#words + 1] = s end
    for j, s in ipairs(tui.wrap(words, w, "", " ")) do
      cells[j] = {s, tui.RED} end
    return cells end
  if #rs == 0 then return {{"(no rows)", tui.YELLOW}} end
  for _, k in ipairs(rs[1][0]) do n[short(k)] = (n[short(k)] or 0) + 1 end
  for j, k in ipairs(rs[1][0]) do
    heads[j] = n[short(k)] == 1 and short(k) or k end
  for i, r in ipairs(rs) do
    cells[i] = {}
    for j, k in ipairs(r[0]) do cells[i][j] = cell(r[k]) end end
  return tui.grid(heads, cells) end

local function columns(ui, w)
  -- Every table, and the names of its columns.
  local out = {}
  for _, k in ipairs(ui.tables) do
    local t, names = ui.T[k], {}
    for j, s in ipairs(t._names) do names[j] = short(s) end
    out[#out + 1] = {("T.%s  (%d rows)"):format(k, #t._rows), tui.HEAD}
    tui.above(out, tui.wrap(names, w, "  ", "  ")); out[#out + 1] = "" end
  return out end

local function draw(ui, h, w)
  -- Left: the demos over the tables. Right: the query over its rows.
  local lw, files, tabs = 0, {}, {}
  for j, f in ipairs(ui.files) do
    files[j] = (ui.tmp[f] and "*" or " ") .. f
    lw = math.max(lw, #f + 12) end
  for j, k in ipairs(ui.tables) do
    tabs[j] = tui.fit("T." .. k, lw - 9) ..
              tui.fit(#ui.T[k]._rows, 5, true) end
  local th, text = math.min(#tabs + 2, h // 2), tui.lines(ui.text)
  local qh, rw = math.max(3, math.min(h // 2, #text + 2)), w - lw
  local lines = (ui.cols and columns or rows)(ui, rw - 4)
  ui.top = math.max(0, math.min(ui.top, #lines - 1))
  local title = ui.cols and "columns" or not ui.ok and "error" or
                #ui.rows .. " rows"
  return tui.beside(
    tui.above(
      tui.box("demos", tui.list(files, ui.at, h - th - 2), h - th, lw),
      tui.box("tables", tabs, th, lw)),
    tui.above(
      tui.box("query", text, qh, rw, paint),
      tui.box(title, tui.slice(lines, ui.top + 1, h - qh - 2),
              h - qh, rw))) end

-- -- main ----------------------------------------------------------------
for j = 1, #arg, 2 do the[arg[j]:sub(2)] = arg[j + 1] end
local ui = {T = qry.tables(the.dir), tmp = {}, at = 1, menu = MENU,
            draw = draw, press = press, tables = tui.ls(the.dir, ".csv")}
local ok, err = tui.run(fresh(ui))
for _, f in pairs(ui.tmp) do os.remove(f) end
assert(ok, err)
