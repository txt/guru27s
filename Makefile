# guru27s: Software Gurus, Spring 2027.
# Default configs live at the end as define blocks. `make install`
# writes any missing ones to etc/. They are yours to tinker with: make
# never overwrites them, and the tools run them from etc/ directly.
# To get a default back: rm etc/FILE; make install
SHELL := bash
.SILENT:

Here := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))
export Cache ?= $(Here)/.cache#  state only: history, undo, swap
Etc  := $(Here)/etc

help: ## show this help
	grep -hE '^[a-z.%/-]+:.*##' $(MAKEFILE_LIST) | sed 's/:.*## /\t/'

msg ?= saving

push: ## git add this dir, commit (msg="..."), push
	git add . && { git commit -m "$(msg)" || true; } && git push

Etcs := $(addprefix $(Etc)/,bashrc nvim.lua cheat micro-settings.json \
       micro-bindings.json)

install: $(Etcs) ## write the default configs missing from etc/

sh: $(Etcs) ## bash with our prompt; vi = clean nvim, mi = clean micro
	bash --rcfile $(Etc)/bashrc -i

zap: ## delete etc/ configs (your edits too) and $(Cache)
	[[ "$(Cache)" == $(Here)/* ]] || { echo "Cache=$(Cache)? not zapping"; exit 1; }
	echo "zap deletes your etc/ configs (and all your edits to them),"
	echo "and $(Cache) (bash history, undo, swap). No undo."
	read -p "Really zap? [y/N] " a; [[ $$a == y ]] || exit 1
	read -p "Sure? Type zap to go ahead: " a; [[ $$a == zap ]] || exit 1
	rm -rf "$(Cache)" $(Etcs); echo "zapped; make install = defaults"

#-- etc/FILE = the define block FILE, written once, never overwritten --
# $(value) keeps the block verbatim: $, #, blank lines (not a final \)
$(Etc)/%: export Body = $(value $*)
$(Etc)/%: ; mkdir -p $(Etc); printf '%s\n' "$$Body" > $@

# ──────────────────────────────────────────────────────────────

define bashrc
# default from guru27s/Makefile: tinker away (rm me to restore)
d=$(dirname "${BASH_SOURCE[0]}")              # repo root; no .git? etc/..
export Here=$(git -C "$d" rev-parse --show-toplevel 2>/dev/null || (cd "$d/.." && pwd))
export Cache=${Cache:-$Here/.cache}       # state: history, undo, swap
mkdir -p $Cache/undo $Cache/swap $Cache/backup $Cache/micro
for f in settings bindings; do               # micro wants one config dir
  ln -sf $Here/etc/micro-$f.json $Cache/micro/$f.json
done
export HISTFILE=$Cache/bash_history
export HISTCONTROL=ignoredups
export EDITOR="nvim --clean -u $Here/etc/nvim.lua"
alias vi='$EDITOR'
alias mi='micro -config-dir $Cache/micro'
# colour ls: GNU (linux, wsl) or BSD (mac)
ls --color=auto -d . >/dev/null 2>&1 && alias ls="ls --color=auto" || alias ls="ls -G"
alias gs="git status -sb"
alias gl="git log --oneline --graph -12"
alias ..="cd .."
# every ## make rule is a command here (not sh: shadows /bin/sh; not zap)
for t in $(awk -F: '/^[a-z]+:.*##/ && !/^(sh|zap):/ {print $1}' $Here/Makefile); do
  alias $t="make -C $Here $t"
done
shopt -s autocd 2>/dev/null              # bare dir name = cd
# prompt: parent/dir (branch*) -- star = dirty working tree
_p() {
  local b=$(git branch --show-current 2>/dev/null) s=
  if [ -n "$b" ]; then
    [ -n "$(git status --porcelain 2>/dev/null)" ] && s="*"
    b=" \033[33m($b$s)"
  fi
  PS1="\033[36m$(basename "${PWD%/*}")/\W$b\033[0m> "
}
PROMPT_COMMAND=_p
cd $Here
c=$'\e['; m="s/{t}/${c}1;36m/g;s/{k}/${c}1;33m/g;s/{d}/${c}2m/g"
sed "$m;s/{x}/${c}0m/g" $Here/etc/cheat     # the menu, at startup
endef

define nvim.lua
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
  vim.fn.matchadd("Function",  [[\v<(vi|mi|help|install|sh|push)>]])
  vim.fn.matchadd("Comment",   [[\v\(.{-}\)|─+]])
  vim.keymap.set("n", "q", ":close<CR>", {buffer = true})
end
vim.keymap.set("n", "<A-h>", menu)
vim.api.nvim_create_autocmd("VimEnter", {callback = menu})
endef

define micro-settings.json
{
  "colorscheme": "simple",
  "tabsize": 2,
  "tabstospaces": true,
  "savecursor": true,
  "ruler": true,
  "autosu": true,
  "mkparents": true
}
endef

define micro-bindings.json
{
  "Alt-h": "ToggleHelp",
  "Alt-|": "command:vsplit",
  "Alt--": "command:hsplit",
  "CtrlLeft":  "PreviousSplit",
  "CtrlRight": "NextSplit"
}
endef

define cheat
{t}guru27s{x} {d}──────────────────────────────────────────────{x}

 {d}edit{x}    {k}vi{x} FILE      nvim, our setup
         {k}mi{x} FILE      micro, the friendly one

 {d}menu{x}    {k}alt-h{x}        this menu {d}(q closes it){x}

 {d}split{x}   {k}|{x} beside   {k}-{x} below        {d}(nvim){x}
         {k}alt-|{x}        {k}alt--{x}        {d}(micro){x}
         {k}ctrl-arrows{x} move between splits

 {d}make{x}    {k}help{x}  {k}install{x}  {k}sh{x}  {k}push{x}   {d}(work as plain commands too){x}
{d}────────────────────────────────────────────────────{x}
endef
