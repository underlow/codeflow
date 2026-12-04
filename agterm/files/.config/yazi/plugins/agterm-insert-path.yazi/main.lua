-- Shift+Enter in the Yazi overlay: hand the hovered path to yazi-overlay.zsh through $YAZI_PICK and quit.
local hovered = ya.sync(function()
  local h = cx.active.current.hovered
  return h and tostring(h.url)
end)

return {
  entry = function()
    local path = hovered()
    local target = os.getenv("YAZI_PICK")
    if not path then return end
    if not target or target == "" then
      ya.notify { title = "Insert path", content = "Работает только в оверлее Yazi (Hyper+A, затем Y)", level = "warn", timeout = 5 }
      return
    end
    local file, err = io.open(target, "w")
    if not file then
      ya.notify { title = "Insert path", content = tostring(err), level = "error", timeout = 5 }
      return
    end
    file:write(path)
    file:close()
    ya.emit("quit", {})
  end,
}
