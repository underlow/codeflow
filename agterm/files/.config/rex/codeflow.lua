-- CodeFlow: the agterm keymap commands, for Rex. Loaded from ~/.config/rex/init.lua; installed by
-- agterm/restore.py from the CodeFlow repository, so edit it there and install again.
--
-- Each action starts the same script agterm runs, detached, with the pane it was pressed in:
--   REX_ORIGIN_BLOCK / REX_ORIGIN_SESSION  the pane and its session (term-bridge.py reads them)
--   REX_SAVED_CLIPBOARD                    for commands that read the selection: a file with the
--                                          clipboard from before the action copied the selection
-- Output goes to /tmp/codeflow-rex.log.

local HOME = os.getenv("HOME") or ""
local REX_DIR = HOME .. "/Library/Application Support/com.superlogical.rex/RexServer/Versions/Current/Rex Server.app/Contents/MacOS"
local PATH = table.concat({ HOME .. "/.local/bin", "/opt/homebrew/bin", "/usr/local/bin", REX_DIR,
  "/usr/bin", "/bin", "/usr/sbin", "/sbin" }, ":")
local LOG = "/tmp/codeflow-rex.log"
local UTF8 = { LANG = "en_US.UTF-8", LC_ALL = "en_US.UTF-8" }

local function launch(ctx, argv, extra)
  if not ctx.block_id then
    rex.log("warn", "codeflow: no pane to act on")
    return
  end
  local env = { PATH = PATH, REX_ORIGIN_BLOCK = ctx.block_id, REX_ORIGIN_SESSION = ctx.session_id,
    LANG = UTF8.LANG, LC_ALL = UTF8.LC_ALL }
  for k, v in pairs(extra or {}) do env[k] = v end
  local cmd = { "/bin/sh", "-c", 'exec "$@" >>"' .. LOG .. '" 2>&1', "codeflow" }
  for _, a in ipairs(argv) do cmd[#cmd + 1] = a end
  local h, err = rex.exec.start(cmd, { detach = true, env = env, stdout = false, stderr = false })
  if h == nil then rex.log("error", "codeflow: " .. tostring(err)) end
end

-- Rex keeps the selection in the app, so copy it to the clipboard: save the clipboard, empty it,
-- queue pane.copy (it runs once this action returns), and let the script wait for the copy.
local function with_selection(ctx, argv)
  local saved = rex.exec({ "/usr/bin/pbpaste" }, { env = UTF8 })
  local file = os.tmpname()
  local f = io.open(file, "w")
  if f then
    f:write(saved and saved.stdout or "")
    f:close()
  end
  rex.exec({ "/usr/bin/pbcopy" }, { stdin = "", env = UTF8 })
  local ok, err = pcall(rex.client.queue, "pane.copy")
  if not ok then rex.log("warn", "codeflow: pane.copy: " .. tostring(err)) end
  launch(ctx, argv, { REX_SAVED_CLIPBOARD = file })
end

rex.action{
  name = "annotate_replies", title = "Annotate replies", category = "CodeFlow",
  description = "Claude's replies since your last prompt in revdiff; the notes go back to the prompt",
  run = function(ctx) launch(ctx, { HOME .. "/.local/bin/agterm-annotate/annotate-replies.sh" }) end,
}
rex.action{
  name = "annotate", title = "Annotate", category = "CodeFlow",
  description = "The selection, or the pane's last 50 lines, in revdiff; the notes go back to the pane",
  run = function(ctx) with_selection(ctx, { "python3", HOME .. "/.local/bin/annotate-pane.py" }) end,
}
rex.action{
  name = "claude_recap", title = "Claude Recap", category = "CodeFlow",
  description = "A short summary of what the Claude session in this pane was working on",
  run = function(ctx) launch(ctx, { "/bin/zsh", HOME .. "/.config/agterm/scripts/claude-recap-open.zsh" }) end,
}
rex.action{
  name = "yazi", title = "Yazi", category = "CodeFlow",
  description = "Yazi over the pane; Shift+Enter types the hovered path into it",
  run = function(ctx) launch(ctx, { "/bin/zsh", HOME .. "/.config/agterm/scripts/yazi-overlay.zsh" }) end,
}
rex.action{
  name = "mermaid", title = "Mermaid", category = "CodeFlow",
  description = "The selected Mermaid source as a diagram over the pane",
  run = function(ctx) with_selection(ctx, { "python3", HOME .. "/.config/agterm/scripts/mermaid-overlay.py" }) end,
}

rex.bind("cmd+ctrl+alt+shift+e", "annotate_replies")
rex.bind("cmd+ctrl+alt+shift+x", "annotate")
rex.bind("cmd+ctrl+alt+shift+a>y", "yazi")
rex.bind("cmd+ctrl+alt+shift+a>m", "mermaid")
