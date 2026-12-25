-- tui.lua : a screen in plain Lua, with no curses and no libraries.
-- It draws with escape codes and reads keys through stty. An app is a
-- table with a menu, a draw (which returns the lines to show) and a
-- press (which acts on a key). Only the lines that changed are sent.
--   local tui = require "tui"
--   tui.run{menu = " q quit", draw = draw, press = press}
--     draw(app, h, w)   h lines, each w columns: build them from boxes
--     press(app, key)   false to quit; keys are "a", "up", "enter", ...
--   lua tui.lua         a demo: browse the Lua files of this directory
local M = {RED = 31, GREEN = 32, YELLOW = 33, BLUE = 34, MAGENTA = 35,
           CYAN = 36, HEAD = "1;36", REVERSE = 7}  -- M: this module
local ESC, old = string.char(27), {} -- old: the lines now on the screen
local KEYS = {["[A"] = "up", ["[B"] = "down", ["[5~"] = "pgup",
              ["[6~"] = "pgdn", ["\r"] = "enter", ["\n"] = "enter",
              ["\3"] = "q"}

-- -- strings -------------------------------------------------------------
function M.len(s) return utf8.len(s) or #s end

function M.fit(s, w, right)
  -- s in exactly w columns: cut (with …) or padded; right: pad the left.
  s = tostring(s); local n = M.len(s)
  if w <= 0 then return "" end
  if n > w then s = s:sub(1, utf8.offset(s, w) - 1) .. "…"; n = w end
  local gap = (" "):rep(w - n)
  return right and gap .. s or s .. gap end

function M.ink(s, c)
  return c and ESC .. "[" .. c .. "m" .. s .. ESC .. "[0m" or s end

function M.lines(s)
  -- The lines of the text s, less any blank ones at its end.
  local t = {}
  for x in (s:gsub("%s+$", "") .. "\n"):gmatch("(.-)\n") do
    t[#t + 1] = x end
  return t end

function M.wrap(words, w, indent, sep)
  -- The words, sep between them, as indented lines none wider than w.
  local out, s = {}, indent
  for _, x in ipairs(words) do
    if s ~= indent and #s + #x + #sep > w then
      out[#out + 1] = s; s = indent end
    s = s .. (s == indent and "" or sep) .. x end
  out[#out + 1] = s; return out end

function M.paint(s, w, kinds)
  -- s in w columns, coloured. kinds: {pattern, ink}s, tried in order at
  -- each place; an ink may be a function from the word to its ink.
  local out, at, n = {}, 1, 0
  while at <= #s and n < w do
    local word, c = s:match(utf8.charpattern, at), nil
    for _, kind in ipairs(kinds) do
      local x = s:match(kind[1], at)
      if x then word, c = x, kind[2]; break end end
    if type(c) == "function" then c = c(word) end
    at = at + #word
    if M.len(word) > w - n then word = M.fit(word, w - n) end
    n = n + M.len(word); out[#out + 1] = M.ink(word, c) end
  return table.concat(out) .. (" "):rep(w - n) end

-- -- files ---------------------------------------------------------------
function M.slurp(file)
  local fp = assert(io.open(file)); local s = fp:read("a"); fp:close()
  return s end

function M.spit(file, s)
  local fp = assert(io.open(file, "w")); fp:write(s); fp:close() end

function M.ls(dir, ext)
  -- The files in dir that end in ext, sorted, without the ext.
  local t, p = {}, assert(io.popen('ls "' .. dir .. '"'))
  for f in p:lines() do
    if f:sub(-#ext) == ext then t[#t + 1] = f:sub(1, -#ext - 1) end end
  p:close(); return t end

function M.tmp(ext)
  -- The name of a new scratch file that ends in ext.
  local s = os.tmpname(); os.remove(s); return s .. ext end

-- -- widgets : each returns lines of an exact width ----------------------
function M.box(title, body, h, w, fmt)
  -- h lines of w columns: a frame, its title, and the first of body.
  -- An item of body is a string, or {string, ink}. fmt(s, w), if given,
  -- lays out one item itself (as paint does).
  local out = {"┌─ " .. M.ink(title, M.HEAD) .. " " ..
               ("─"):rep(w - 5 - M.len(title)) .. "┐"}
  for j = 1, h - 2 do
    local s, c = body[j] or "", nil
    if type(s) == "table" then s, c = s[1], s[2] end
    out[#out + 1] = "│ " .. (fmt and fmt(s, w - 4) or
                             M.ink(M.fit(s, w - 4), c)) .. " │" end
  out[#out + 1] = "└" .. ("─"):rep(w - 2) .. "┘"
  return out end

function M.list(items, at, n)
  -- The n items around the chosen one (item at), which is lit.
  local out, skip = {}, math.max(0, at - n)
  for j = skip + 1, math.min(#items, skip + n) do
    out[#out + 1] = {items[j], j == at and M.REVERSE} end
  return out end

function M.grid(names, rows, max)
  -- A table as items: a header, then one aligned line per row. Numbers
  -- sit on the right. No column is wider than max (28).
  local ws, out = {}, {}
  local function line(r)
    local u = {}
    for j, v in ipairs(r) do u[j] = M.fit(v, ws[j], tonumber(v)) end
    return table.concat(u, "  ") end
  for j, k in ipairs(names) do ws[j] = M.len(k) end
  for _, r in ipairs(rows) do
    for j, v in ipairs(r) do
      ws[j] = math.max(ws[j] or 0, math.min(max or 28, M.len(v))) end end
  out[1] = {line(names), M.HEAD}
  for _, r in ipairs(rows) do out[#out + 1] = {line(r)} end
  return out end

function M.slice(t, i, n)
  return table.move(t, i, math.min(#t, i + n - 1), 1, {}) end

function M.above(a, b)
  for _, s in ipairs(b) do a[#a + 1] = s end; return a end

function M.beside(a, b)
  for y, s in ipairs(a) do a[y] = s .. b[y] end; return a end

-- -- terminal ------------------------------------------------------------
function M.screen(on)
  -- Take the terminal (raw keys, own screen, no cursor) or give it back.
  io.write(ESC .. (on and "[?1049h" .. ESC .. "[?25l"
                       or "[?25h" .. ESC .. "[?1049l")); io.flush()
  os.execute(on and "stty raw -echo" or "stty sane"); old = {} end

function M.size()
  local p = assert(io.popen("stty size")); local h, w = p:read("n", "n")
  p:close(); return h or 24, w or 80 end

function M.key()
  -- One key, by name. Arrows and page keys arrive as ESC [ A, ESC [ 5 ~.
  local k = io.read(1)
  if k == ESC then
    k = io.read(2); if k:match("%d$") then k = k .. io.read(1) end end
  return KEYS[k] or k or "q" end

function M.edit(editor, file)
  -- Step aside; let the editor have the terminal and the file; return.
  M.screen(false); os.execute(editor .. ' "' .. file .. '"')
  M.screen(true) end

function M.show(new, w, menu)
  -- Write only the lines that differ from what the screen now shows.
  local out = {}
  if #new ~= #old or w ~= old.w then io.write(ESC .. "[2J"); old = {} end
  for y, s in ipairs(new) do
    if s ~= old[y] then
      out[#out + 1] = ESC .. "[" .. y .. ";1H" .. s end end
  local note = ("redrew %d of %d lines, %d bytes "):format(
                 #out, #new, #table.concat(out))
  out[#out + 1] = ESC .. "[" .. #new + 1 .. ";1H" ..
                  M.ink(M.fit(menu, w - #note) .. note, M.REVERSE)
  old = new; old.w = w; io.write(table.concat(out)); io.flush() end

function M.frame(app)
  -- One screen of app: what it draws, or a complaint if there is no room.
  local h, w = M.size(); local new = {}
  if h >= (app.minh or 16) and w >= (app.minw or 70) then
    new = app:draw(h - 1, w)
  else
    new[1] = M.fit(("too small: %dx%d"):format(w, h), w)
    for y = 2, h - 1 do new[y] = (" "):rep(w) end end
  M.show(new, w, app.menu) end

function M.loop(app)
  repeat M.frame(app) until not app:press(M.key()) end

function M.run(app)
  -- Draw, read a key, act, until app:press(key) is false. Whatever
  -- happens, the terminal is given back. Returns true, or false and why.
  M.screen(true); local ok, err = pcall(M.loop, app)
  M.screen(false); return ok, err end

-- -- demo : lua tui.lua --------------------------------------------------
local function draw(app, h, w)
  local f = app.files[app.at] .. ".lua"
  return M.beside(
    M.box("files", M.list(app.files, app.at, h - 2), h, 24),
    M.box(f, M.lines(M.slurp(f)), h, w - 24)) end

local function press(app, k)
  local n = #app.files
  if     k == "j" or k == "down" then app.at = app.at % n + 1
  elseif k == "k" or k == "up"   then app.at = (app.at - 2) % n + 1 end
  return k ~= "q" end

if arg and arg[0]:match("[^/]*$") == "tui.lua" then
  assert(M.run{menu = " ↑↓ file   q quit", draw = draw, press = press,
               files = M.ls(".", ".lua"), at = 1}) end

return M
