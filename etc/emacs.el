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
