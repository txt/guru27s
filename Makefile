# guru27s: Software Gurus, Spring 2027.
# Default configs live at the end as define blocks. `make install`
# writes any missing ones to etc/. They are yours to tinker with: make
# never overwrites them, and the tools run them from etc/ directly.
# To get a default back: rm etc/FILE; make install
SHELL := bash
.SILENT:

Here := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))
export Cache ?= $(Here)/.cache#  state only: history, undo, swap
export BASH_SILENCE_DEPRECATION_WARNING=1#  macOS: no "use zsh" nag
Etc  := $(Here)/etc

E := $(shell printf '\033')#   colours: $R red ... $X back to normal
R := $(E)[31m
G := $(E)[32m
Y := $(E)[33m
B := $(E)[34m 
C := $(E)[36m
D := $(E)[2m
X := $(E)[0m

##
## guru27s: Software Gurus, Spring 2027    
## usage: make [option]
##

# A rule shows in help if it reads:   name: deps ## topic ## help text
help: ## start ## show this help
	printf "$R"; sed -n 's/^##//p' $(MAKEFILE_LIST); printf "$X"
	awk -F' *## *' '/^[a-z~$$]/ && NF == 3 { sub(/:.*/, "", $$1); \
	   if ($$2 != t) printf "$(C)%s$(X)\n", t = $$2; \
	   printf "  $(Y)%-12s$(X) %s\n", $$1, $$3 }' $(MAKEFILE_LIST)

Etcs := $(addprefix $(Etc)/,bashrc nvim.lua cheat micro-settings.json \
       micro-bindings.json emacs.el)

install: $(Etcs) ## start ## write the default configs missing from etc/

sh: $(Etcs) ## start ## bash with our prompt; vi = clean nvim, mi = clean micro
	bash --rcfile $(Etc)/bashrc -i

push: ## git ## add this dir + all changed files, commit (msg="..."), push
	git add . && git add -u :/
	if git diff --cached --quiet; then echo "nothing to commit"; else \
	  m="$(msg)"; m="$${m:-$$($(MAKE) -s diff)}"; \
	  read -p "msg [$$m]: " r; m="$${r:-$$m}"; \
	  git commit -m "$$m"; fi
	git push
	git status

diff: ## git ## stage the same; one-line commit message for it (claude)
	git add . && git add -u :/
	git diff --cached --quiet && echo "nothing to commit" || \
	git diff --cached | claude -p --tools "" -- \
	  'one-line commit message, imperative, under 60 chars, no quotes'

Open := $(shell [ $$(uname) = Darwin ] && echo open || \
          { command -v wslview || command -v xdg-open; })

pdfs: $(patsubst %.py,$(HOME)/tmp/%.pdf,$(wildcard *.py)) ## print ## *.py here to ~/tmp/*.pdf

~/tmp/X.pdf: ## print ## X.py to ~/tmp/X.pdf: colour, 3 columns, line numbers

$(HOME)/tmp/%.pdf: %.py
	mkdir -p $(dir $@)
	a2ps -q -Br -M letter -l 82 --columns 3 --line-numbers=1 --borders=no \
	  --pro=color --pretty-print=python \
	  --header="" --left-footer="$<" --right-footer="page %s./%s#" \
	  -o - $< | ps2pdf - $@
	$(Open) "$@"

zap: ## config ## delete etc/ configs (your edits too) and $(Cache)
	[[ "$(Cache)" == $(Here)/* ]] || { echo "Cache=$(Cache)? not zapping"; exit 1; }
	echo "zap deletes your etc/ configs (and all your edits to them),"
	echo "and $(Cache) (bash history, undo, swap). No undo."
	read -p "Really zap? [y/N] " a; [[ $$a == y ]] || exit 1
	read -p "Sure? Type zap to go ahead: " a; [[ $$a == zap ]] || exit 1
	rm -rf "$(Cache)" $(Etcs); echo "zapped; make install = defaults"

defaults: ## config ## save etc/ configs as the Makefile's defaults (its define blocks)
	for f in $(Etcs); do n=$$(basename $$f); \
	  if grep -qE '\\$$|^(define|endef)' $$f; then \
	    echo "skipped $$n: a line ends in \\ or starts define/endef"; continue; fi; \
	  awk -v n="$$n" -v f="$$f" '$$0 == "define " n { print; \
	    while ((getline l < f) > 0) print l; skip = 1; next } \
	    skip && $$0 == "endef" { skip = 0 } !skip' $(Here)/Makefile > $(Here)/.Makefile.new \
	  && mv $(Here)/.Makefile.new $(Here)/Makefile; done; echo "defaults saved"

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
alias em='emacs -nw -Q -l $Here/etc/emacs.el'   # emacs, the simple one
stty -ixon 2>/dev/null                  # frees C-s, C-q for the editors
#
# colour ls: GNU (linux, wsl) or BSD (mac)
ls --color=auto -d . >/dev/null 2>&1 && alias ls="ls --color=auto" || alias ls="ls -G"
alias gs="git status -sb"
alias gl="git log --oneline --graph -12"
alias ..="cd .."
#
# every ## make rule is a command here; not sh or diff (they shadow real
# commands), not zap, not pdfs (it works on the folder you are in)
for t in $(awk -F: '/^[a-z]+:.*##/ && !/^(sh|zap|diff|pdfs):/ {print $1}' $Here/Makefile); do
  alias $t="make -C $Here $t"
done

shopt -s autocd 2>/dev/null              # bare dir name = cd
# prompt: parent/dir (branch*) -- star = dirty working tree
_p() {
  local b=$(git branch --show-current 2>/dev/null) s=
  if [ -n "$b" ]; then
    [ -n "$(git status --porcelain 2>/dev/null)" ] && s="*"
    b=" \[\033[33m\]($b$s)"
  fi
  PS1="\[\033[36m\]$(basename "${PWD%/*}")/\W$b\[\033[0m\]> "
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
vim.opt.relativenumber = true       -- other lines: distance from here
vim.opt.wrap        = false
vim.opt.ignorecase  = true
vim.opt.smartcase   = true
vim.opt.colorcolumn = "75"
vim.opt.clipboard   = "unnamedplus"  -- yank <-> system clipboard
vim.opt.hlsearch    = true
vim.opt.inccommand  = "split"        -- :%s/old/new previews as you type
vim.opt.cursorline  = true           -- highlight the cursor's line
vim.opt.list        = true           -- show tabs and trailing spaces
vim.opt.undofile    = true
vim.opt.mouse       = "a"            -- click, drag splits, scroll
-- paths: from bashrc, else the repo root and its .cache/
local me   = vim.fn.fnamemodify(debug.getinfo(1, "S").source:sub(2), ":h")
local Here  = os.getenv("Here") or
             vim.fn.systemlist({"git", "-C", me, "rev-parse", "--show-toplevel"})[1]
local Cache = os.getenv("Cache") or Here .. "/.cache"
for _, d in ipairs({"undo", "swap", "backup"}) do vim.fn.mkdir(Cache .. "/" .. d, "p") end
vim.opt.undodir     = Cache .. "/undo"
vim.opt.directory   = Cache .. "/swap"
vim.opt.backupdir   = Cache .. "/backup"
-- status: grandparent/parent/file, then line/lines:col and percent
vim.opt.statusline  = "%{expand('%:p:h:h:t')}/%{expand('%:p:h:t')}/%t" ..
                      " %m %r %=%l/%L:%c %p%%"
vim.opt.laststatus  = 3              -- one status bar for all splits
vim.cmd [[autocmd BufReadPost * silent! normal! g`"]]
vim.cmd [[syntax on]]
vim.cmd [[colorscheme lunaperche]]
-- :Lex = file tree in a narrow left panel, no help text on top
vim.g.netrw_banner    = 0
vim.g.netrw_liststyle = 3            -- tree: folders open in place
vim.g.netrw_winsize   = 25           -- percent of the screen
-- splits: | beside, - below; ctrl-arrows move between them
vim.keymap.set("n", "|", ":vsplit<CR>")
vim.keymap.set("n", "-", ":split<CR>")
vim.keymap.set("n", "<C-Left>",  "<C-w>h")
vim.keymap.set("n", "<C-Right>", "<C-w>l")
vim.keymap.set("n", "<C-Up>",    "<C-w>k")
vim.keymap.set("n", "<C-Down>",  "<C-w>j")
-- alt-h: the menu; q closes it
local function menu()
  local lines = {}
  for _, l in ipairs(vim.fn.readfile(Here .. "/etc/cheat")) do
    lines[#lines + 1] = (l:gsub("{[tkdx]}", "")) end
  vim.cmd("botright new")
  vim.api.nvim_buf_set_lines(0, 0, -1, false, lines)
  vim.cmd("resize 13")
  vim.bo.buftype, vim.bo.modifiable = "nofile", false
  vim.wo.number, vim.wo.colorcolumn = false, ""
  vim.fn.matchadd("Title",     [[guru27s]])
  vim.fn.matchadd("Statement", [[\v(alt|ctrl)-\S+|^ +[|-] ]])
  vim.fn.matchadd("Function",  [[\v<(vi|mi|em|help|install|sh|push)>]])
  vim.fn.matchadd("Comment",   [[\v\(.{-}\)|─+]])
  vim.keymap.set("n", "q", ":close<CR>", {buffer = true})
end
vim.keymap.set("n", "<A-h>", menu)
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

define emacs.el
;; default from guru27s/Makefile: tinker away (rm me to restore)
;; simple emacs: the usual keys, one small menu bar, a loud status bar
(let ((c (concat (or (getenv "Cache") "~/.cache") "/emacs/")))
  (make-directory c t)                  ; state goes to Cache, not ~
  (setq backup-directory-alist `(("." . ,c))
        auto-save-file-name-transforms `((".*" ,c t))
        auto-save-list-file-prefix c
        custom-file (concat c "custom.el")))
(setq inhibit-startup-screen t ring-bell-function 'ignore)
(setq-default indent-tabs-mode nil tab-width 2)
(when (fboundp 'tool-bar-mode) (tool-bar-mode -1))
(menu-bar-mode 1)
(xterm-mouse-mode 1)                    ; mouse in a terminal: click, drag, menus
(global-set-key [mouse-4] 'scroll-down-line)
(global-set-key [mouse-5] 'scroll-up-line)
(cua-mode 1)                            ; C-c C-x C-v: copy, cut, paste
(delete-selection-mode 1)               ; typing replaces the selection
(global-display-line-numbers-mode 1)
(column-number-mode 1)
(show-paren-mode 1)
(load-theme 'modus-vivendi t)

;; -- keys: what every other editor does ------------------------------
(dolist (k '(("C-s" save-buffer)        ("C-S-s" write-file)
             ("C-o" find-file)          ("C-w" kill-current-buffer)
             ("C-q" save-buffers-kill-terminal)
             ("C-z" undo)               ("C-y" undo-redo)
             ("C-a" mark-whole-buffer)  ("C-f" isearch-forward)
             ("C-r" query-replace)      ("C-l" goto-line)
             ("C-|" split-window-right) ("C--" split-window-below)
             ("M-|" split-window-right) ("M--" split-window-below)
             ("C-0" delete-window)      ("C-1" delete-other-windows)
             ("C-<left>" windmove-left) ("C-<right>" windmove-right)
             ("C-<up>" windmove-up)     ("C-<down>" windmove-down)))
  (global-set-key (kbd (car k)) (cadr k)))
(define-key isearch-mode-map (kbd "C-f") 'isearch-repeat-forward)

;; -- menu bar: ours only. 3 spaces before each name: an open menu
;;    draws ">" there, and would hide the name's first letter
(setq menu-bar-final-items nil)
(remove-hook 'menu-bar-update-hook 'menu-bar-update-buffers)
(dolist (m '(file edit options buffer tools help-menu))
  (define-key global-map (vector 'menu-bar m) nil t))
(defmacro guru-menu (name &rest items)
  `(easy-menu-define nil global-map nil (list ,name ,@items)))
(guru-menu "   Help  "
  ["Emacs tutorial" help-with-tutorial] ["What does this key do?" describe-key])
(guru-menu "   Window  "
  ["Split vertical" split-window-right :keys "C-|"]
  ["Split horizontal" split-window-below :keys "C--"]
  ["Close this split" delete-window :keys "C-0"]
  ["Only this split" delete-other-windows :keys "C-1"])
(guru-menu "   Edit  "
  ["Undo" undo :keys "C-z"] ["Redo" undo-redo :keys "C-y"] "---"
  ["Cut" cua-cut-region :keys "C-x"] ["Copy" cua-copy-region :keys "C-c"]
  ["Paste" cua-paste :keys "C-v"] ["Select all" mark-whole-buffer :keys "C-a"] "---"
  ["Find" isearch-forward :keys "C-f"] ["Replace" query-replace :keys "C-r"]
  ["Go to line" goto-line :keys "C-l"])
(guru-menu "   File  "
  ["Open" find-file :keys "C-o"] ["Save" save-buffer :keys "C-s"]
  ["Save as" write-file :keys "C-S-s"] "---"
  ["Close" kill-current-buffer :keys "C-w"] ["Quit" save-buffers-kill-terminal :keys "C-q"])

;; -- status bar: state | name branch ...... mode | line:col % --------
(defface guru-ok   '((t :background "#2e7d32" :foreground "white" :weight bold)) "")
(defface guru-bad  '((t :background "#c62828" :foreground "white" :weight bold)) "")
(defface guru-pos  '((t :background "#1565c0" :foreground "white" :weight bold)) "")
(defface guru-name '((t :weight bold :foreground "#ffd54f")) "")
(defface guru-dim  '((t :inherit shadow)) "")
(setq-default mode-line-format
  '((:eval (cond (buffer-read-only (propertize " READ ONLY " 'face 'guru-bad))
                 ((buffer-modified-p) (propertize " UNSAVED " 'face 'guru-bad))
                 (t (propertize " saved " 'face 'guru-ok))))
    " " (:eval (propertize (buffer-name) 'face 'guru-name))
    (:eval (when vc-mode
             (propertize (concat "  " (substring-no-properties vc-mode 1)) 'face 'guru-dim)))
    mode-line-format-right-align
    (:eval (propertize (format-mode-line "%m  ") 'face 'guru-dim))
    (:eval (propertize (format-mode-line " %l:%c  %p ") 'face 'guru-pos))))
endef

define cheat
{t}guru27s{x} {d}──────────────────────────────────────────────{x}

 {d}edit{x}    {k}vi{x} FILE      nvim, our setup
         {k}mi{x} FILE      micro, the friendly one
         {k}em{x} FILE      emacs, the simple one {d}(C-s save, C-q quit){x}

 {d}menu{x}    {k}alt-h{x}        this menu {d}(q closes it){x}

 {d}split{x}   {k}|{x} beside   {k}-{x} below        {d}(nvim){x}
         {k}alt-|{x}        {k}alt--{x}        {d}(micro){x}
         {k}ctrl-arrows{x} move between splits

 {d}files{x}   {k}:Lex{x}         file tree beside {d}(nvim; :q closes it){x}

 {d}make{x}    {k}help{x}  {k}install{x}  {k}sh{x}  {k}push{x}   {d}(work as plain commands too){x}
{d}────────────────────────────────────────────────────{x}
endef
