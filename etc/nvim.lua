-- default from guru27s/Makefile: tinker away (rm me to restore)
vim.opt.expandtab   = true
vim.opt.shiftwidth  = 2
vim.opt.tabstop     = 2
vim.opt.number      = true
vim.opt.wrap        = false
vim.opt.ignorecase  = true
vim.opt.smartcase   = true
vim.opt.colorcolumn = "75"
vim.opt.clipboard   = "unnamedplus"  -- yank <-> system clipboard
vim.opt.hlsearch    = true
vim.opt.undofile    = true
-- paths: from bashrc, else the repo root and its .cache/
local me   = vim.fn.fnamemodify(debug.getinfo(1, "S").source:sub(2), ":h")
local Here  = os.getenv("Here") or
             vim.fn.systemlist({"git", "-C", me, "rev-parse", "--show-toplevel"})[1]
local Cache = os.getenv("Cache") or Here .. "/.cache"
for _, d in ipairs({"undo", "swap", "backup"}) do vim.fn.mkdir(Cache .. "/" .. d, "p") end
vim.opt.undodir     = Cache .. "/undo"
vim.opt.directory   = Cache .. "/swap"
vim.opt.backupdir   = Cache .. "/backup"
vim.opt.statusline  = "%f %m %r %=%l:%c"
vim.cmd [[autocmd BufReadPost * silent! normal! g`"]]
vim.cmd [[syntax on]]
vim.cmd [[colorscheme lunaperche]]
-- splits: | beside, - below; ctrl-arrows move between them
vim.keymap.set("n", "|", ":vsplit<CR>")
vim.keymap.set("n", "-", ":split<CR>")
vim.keymap.set("n", "<C-Left>",  "<C-w>h")
vim.keymap.set("n", "<C-Right>", "<C-w>l")
vim.keymap.set("n", "<C-Up>",    "<C-w>k")
vim.keymap.set("n", "<C-Down>",  "<C-w>j")
-- alt-h: the menu (also shown at startup); q closes it
local function menu()
  local lines = {}
  for _, l in ipairs(vim.fn.readfile(Here .. "/etc/cheat")) do
    lines[#lines + 1] = (l:gsub("{[tkdx]}", "")) end
  vim.cmd("botright new")
  vim.api.nvim_buf_set_lines(0, 0, -1, false, lines)
  vim.cmd("resize 11")
  vim.bo.buftype, vim.bo.modifiable = "nofile", false
  vim.wo.number, vim.wo.colorcolumn = false, ""
  vim.fn.matchadd("Title",     [[guru27s]])
  vim.fn.matchadd("Statement", [[\v(alt|ctrl)-\S+|^ +[|-] ]])
  vim.fn.matchadd("Function",  [[\v<(vi|mi|em|help|install|sh|push)>]])
  vim.fn.matchadd("Comment",   [[\v\(.{-}\)|─+]])
  vim.keymap.set("n", "q", ":close<CR>", {buffer = true})
end
vim.keymap.set("n", "<A-h>", menu)
vim.api.nvim_create_autocmd("VimEnter", {callback = menu})
