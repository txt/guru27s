# src/Makefile: python tools for every project under src/.
# A project's own Makefile (e.g. src/learn/Makefile) is one line:
#     include ../Makefile
SHELL := bash
.SILENT:

E := $(shell printf '\033')#   colours: $R red ... $X back to normal
R := $(E)[31m
Y := $(E)[33m
X := $(E)[0m

##
## make [target]     (run in src/ or any src/xxx/)
##

help: ## show this help
	printf "$R"; sed -n 's/^##//p' $(MAKEFILE_LIST); printf "$X"
	awk -F':.*## ' '/^[a-z~$$]/ && NF == 2 { printf \
	   "  $(Y)%-16s$(X) %s\n", $$1, $$2 }' $(MAKEFILE_LIST)

push: ## add, commit (msg="..." or else make diff's), push
	git add .
	m="$(msg)"; m="$${m:-$$($(MAKE) -s diff)}"; \
	read -p "msg [$$m]: " r; m="$${r:-$$m}"; \
	git commit -m "$$m" || true
	git push
	git status

diff: ## stage this dir; one-line commit message for it (claude)
	git add .
	git diff --cached --quiet && echo "nothing to commit" || \
	git diff --cached | claude -p --tools "" -- \
	  'one-line commit message, imperative, under 60 chars, no quotes'

Open := $(shell [ $$(uname) = Darwin ] && echo open || \
          { command -v wslview || command -v xdg-open; })

pdfs: $(patsubst %.py,$(HOME)/tmp/%.pdf,$(wildcard *.py)) ## every *.py here to ~/tmp/*.pdf

~/tmp/X.pdf: ## X.py to ~/tmp/X.pdf: colour, 3 columns, line numbers


$(HOME)/tmp/%.pdf: %.py
	mkdir -p $(dir $@)
	a2ps -q -Br -M letter -l 82 --columns 3 --line-numbers=1 --borders=no \
	  --pro=color --pretty-print=python \
	  --header="" --left-footer="$<" --right-footer="page %s./%s#" \
	  -o - $< | ps2pdf - $@
	$(Open) "$@"
