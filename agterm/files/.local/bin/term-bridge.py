#!/usr/bin/env python3
"""One terminal layer for the agterm and Rex keybinding scripts.

The scripts above it never name a terminal. They ask this module to open an overlay over the pane
the key was pressed in, paste or type into that pane, read it, or post a message, and the module
does it through agtermctl or the rex CLI, whichever terminal started the script.

    agterm  a keymap custom command, so $AGT_SESSION_ID, $AGT_PANE, $AGT_PANE_ID, $AGT_SOCKET
            and $AGT_SELECTION describe the pane
    Rex     an action from ~/.config/rex/codeflow.lua, which sets $REX_ORIGIN_BLOCK to the pane and,
            for commands that read the selection, $REX_SAVED_CLIPBOARD to a file holding the
            clipboard from before the action copied the selection onto it

Usable as a module (import by path, see load() in the callers) and as a CLI for shell scripts:

    term-bridge.py overlay [--size PCT] [--bg COLOR] [--env K=V]... -- CMD...   exit status of CMD
    term-bridge.py paste [--clipboard-fallback] < TEXT    bracketed paste, not submitted
    term-bridge.py type < TEXT                            typed as is
    term-bridge.py enter
    term-bridge.py text [--lines N]
    term-bridge.py selection | copied | cwd | name | key | busy | kind
    term-bridge.py notify MESSAGE [--title TITLE]

paste exits 3 when the pane cannot be pasted into (agterm's split and scratch panes); with
--clipboard-fallback the text is left on the clipboard instead and a message says so.
Python 3.9 compatible: hooks and helpers may run under /usr/bin/python3.
"""

from __future__ import annotations

import argparse
import atexit
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import time

SHELLS = {"zsh", "-zsh", "bash", "-bash", "fish", "-fish", "sh", "-sh", "dash", "login"}
CANNOT_PASTE = 3


class BridgeError(Exception):
    pass


def _run(cmd, stdin=None, check=True):
    try:
        res = subprocess.run(cmd, input=stdin, capture_output=True, text=True)
    except OSError as err:
        raise BridgeError(f"{cmd[0]}: {err}")
    if check and res.returncode != 0:
        lines = (res.stderr or res.stdout or "").strip().splitlines()
        raise BridgeError(lines[-1] if lines else f"{Path(cmd[0]).name} exited {res.returncode}")
    return res


def _clipboard():
    return _run(["/usr/bin/pbpaste"], check=False).stdout


def _set_clipboard(text):
    _run(["/usr/bin/pbcopy"], stdin=text, check=False)


def _find(name, *fallbacks):
    for candidate in (os.environ.get(name.upper().replace("-", "_")) or "", shutil.which(name) or "", *fallbacks):
        if candidate and os.access(candidate, os.X_OK):
            return candidate
    return name


class Agterm:
    kind = "agterm"

    def __init__(self, env):
        self.sid = env["AGT_SESSION_ID"]
        self.pane = env.get("AGT_PANE") or "left"
        self.pane_id = env.get("AGT_PANE_ID") or ""
        self.socket = env.get("AGT_SOCKET") or ""
        self.ctl = _find("agtermctl", "/usr/local/bin/agtermctl", "/opt/homebrew/bin/agtermctl")

    def _ctl(self, *args, stdin=None, check=True):
        cmd = [self.ctl, *args] + (["--socket", self.socket] if self.socket else [])
        return _run(cmd, stdin=stdin, check=check)

    def _pane_args(self):
        if self.pane_id:
            return ["--pane-id", self.pane_id]
        return ["--pane", self.pane] if self.pane in ("left", "right", "scratch") else []

    def _node(self):
        tree = json.loads(self._ctl("tree", "--json").stdout)["result"]["tree"]
        for workspace in tree.get("workspaces", []):
            for node in workspace.get("sessions", []):
                if node.get("id") == self.sid:
                    return node
        return {}

    def key(self):
        return f"{self.sid}.{self.pane}"

    def overlay(self, command, size=95, bg="", env=None):
        if env:
            command = ["/usr/bin/env", *[f"{k}={v}" for k, v in env.items()], *command]
        args = ["session", "overlay", "open", shlex.join(command), "--block",
                "--size-percent", str(size), "--target", self.sid]
        if bg:
            args += ["--background-color", bg]
        res = self._ctl(*args, check=False)
        if res.returncode not in (0, 2, 10) and re.search(r"overlay already open|not realized|no such session",
                                                          res.stderr + res.stdout):
            raise BridgeError((res.stderr or res.stdout).strip().splitlines()[-1])
        return res.returncode

    def paste(self, text, clipboard_fallback=False):
        # `session paste` reads the clipboard and only reaches the session's main pane
        if self.pane in ("right", "scratch"):
            if clipboard_fallback:
                _set_clipboard(text)
                self.notify(f"Текст в буфере обмена: вставь его в панель {self.pane}.")
                return 0
            return CANNOT_PASTE
        saved = _clipboard()
        try:
            _set_clipboard(text)
            self._ctl("session", "paste", "--target", self.sid)
        finally:
            _set_clipboard(saved)
        return 0

    def type(self, text):
        self._ctl("session", "type", "--stdin", "--target", self.sid, *self._pane_args(), stdin=text)

    def enter(self):
        self.type("\n")

    def text(self, lines=50):
        args = ["session", "text", "--target", self.sid, "--lines", str(lines)]
        if self.pane in ("left", "right", "scratch"):
            args += ["--pane", self.pane]
        return self._ctl(*args).stdout

    def selection(self):
        return os.environ.get("AGT_SELECTION", "")

    def copied(self):
        return _clipboard()

    def cwd(self):
        return os.environ.get("AGT_SESSION_PWD") or self._node().get("cwd") or ""

    def name(self):
        return os.environ.get("AGT_SESSION_NAME") or self._node().get("name") or ""

    def busy(self):
        key = {"left": "foreground", "right": "splitForeground"}.get(self.pane)
        if key is None:
            return "unknown"
        return "yes" if self._node().get(key) else "no"

    def notify(self, message, title="codeflow"):
        self._ctl("notify", message, "--title", title, "--target", self.sid, check=False)


class Rex:
    kind = "rex"

    def __init__(self, env):
        self.block = env.get("REX_ORIGIN_BLOCK") or env["REX_BLOCK"]
        self.saved = env.get("REX_SAVED_CLIPBOARD") or ""
        self.rex = _find("rex", str(Path(env.get("REX_BIN_DIR", "")) / "rex"), str(
            Path.home() / "Library/Application Support/com.superlogical.rex/RexServer/Versions/Current"
            / "Rex Server.app/Contents/MacOS/rex"))
        self._selection = None
        if self.saved:
            atexit.register(lambda path=Path(self.saved): path.unlink(missing_ok=True))

    def _rex(self, *args, stdin=None, check=True):
        return _run([self.rex, *args], stdin=stdin, check=check)

    def _json(self, *args):
        return json.loads(self._rex(*args).stdout or "null")

    def key(self):
        return "rex-" + self.block.split(":", 1)[-1]

    def overlay(self, command, size=95, bg="", env=None):
        window = self._json("block", "inspect", self.block, "--json")["block"]["window_id"]
        margin = round((100 - max(10, min(100, size))) / 200, 4)
        options = {"command": list(command), "exit": {"on_completion": True}}
        cwd = self.cwd()
        if cwd:
            options["cwd"] = cwd
        if env:
            options["env"] = dict(env)
        if bg:
            options["theme"] = {"background": bg}
        args = {"window_id": window, "bounds": [margin, margin, 1 - 2 * margin, 1 - 2 * margin], "focus": True,
                "layout": {"block": {"flavor": "com.superlogical.terminal.shell", "label": "overlay",
                                     "options": options}}}
        made = json.loads(self._rex("api", "call", "-s", self.block, "session.new_layer", json.dumps(args)).stdout)
        block = made["block_ids"][0]
        while True:
            res = self._rex("wait", block, "--for", "24h", "--json", check=False)
            try:
                return int(json.loads(res.stdout).get("exit_code", 0))
            except (ValueError, AttributeError, TypeError):
                if "timed out" not in (res.stderr + res.stdout).lower():
                    return 0  # gone without an exit record: treat it as a plain close

    def paste(self, text, clipboard_fallback=False):
        args = {"block_id": self.block, "event": {"type": "paste", "payload": {"text": text}}}
        self._rex("api", "call", "-s", self.block, "block.event", json.dumps(args))
        return 0

    def type(self, text):
        self._rex("send", "-b", self.block, stdin=text)

    def enter(self):
        self._rex("send-key", "-b", self.block, "enter")

    def text(self, lines=50):
        out = self._rex("capture", "-b", self.block, "--trim", "--unwrap").stdout
        return "\n".join(out.splitlines()[-lines:])

    def selection(self):
        """The terminal selection, else what the program in the pane copied in the last minute.

        The action emptied the clipboard and queued pane.copy, so a terminal selection shows up there.
        Programs with their own mouse selection, such as Claude Code, copy it themselves on release
        (OSC 52); Rex keeps that copy for about a minute and clipboard_read returns the latest.
        """
        if self._selection is None:
            text = ""
            if self.saved:
                deadline = time.monotonic() + 0.6
                while time.monotonic() < deadline:
                    text = _clipboard()
                    if text:
                        break
                    time.sleep(0.05)
                _set_clipboard(Path(self.saved).read_text() if Path(self.saved).exists() else "")
                if not text.strip():
                    text = self._program_copy()
            self._selection = text
        return self._selection

    def _program_copy(self):
        parts, args = [], {}
        for _ in range(64):  # 48 KiB per part
            res = self._rex("block", "call", "-b", self.block, "clipboard_read", json.dumps(args), check=False)
            try:
                reply = json.loads(res.stdout)
            except ValueError:
                return ""
            parts.append(reply.get("data") or "")
            if reply.get("eof", True) or not reply.get("data"):
                break
            args = {"id": reply.get("id", 0),
                    "offset": args.get("offset", 0) + len(reply["data"].encode())}
        return "".join(parts)

    def copied(self):
        """The clipboard as it was before the action, e.g. text Claude copied on mouse release."""
        if self.saved and Path(self.saved).exists():
            return Path(self.saved).read_text()
        return _clipboard()

    def cwd(self):
        res = self._rex("block", "call", "-b", self.block, "pwd", check=False)
        try:
            url = json.loads(res.stdout).get("pwd") or ""
        except ValueError:
            return ""
        path = re.sub(r"^file://[^/]*", "", url)
        return path if os.path.isdir(path) else ""

    def name(self):
        res = self._rex("block", "call", "-b", self.block, "title", check=False)
        try:
            return json.loads(res.stdout).get("title") or ""
        except ValueError:
            return ""

    def busy(self):
        try:
            proc = self._json("block", "call", "-b", self.block, "process")
        except (BridgeError, ValueError):
            return "unknown"
        child, front = proc.get("child") or {}, proc.get("foreground") or {}
        if not child or proc.get("last_exit") is not None:
            return "no"
        if front and front.get("pid") != child.get("pid"):
            return "yes"
        return "no" if Path(child.get("name") or "").name in SHELLS else "yes"

    def notify(self, message, title="codeflow"):
        script = f"display notification {json.dumps(message)} with title {json.dumps(title)}"
        _run(["/usr/bin/osascript", "-e", script], check=False)


def detect(env=None):
    env = os.environ if env is None else env
    if env.get("REX_ORIGIN_BLOCK"):
        return Rex(env)
    if env.get("AGT_SESSION_ID"):
        return Agterm(env)
    if env.get("REX_BLOCK"):
        return Rex(env)
    raise BridgeError("не знаю, из какого терминала запущено: нет ни $REX_ORIGIN_BLOCK, ни $AGT_SESSION_ID")


def main(argv):
    parser = argparse.ArgumentParser(prog="term-bridge.py")
    sub = parser.add_subparsers(dest="action", required=True)
    overlay = sub.add_parser("overlay")
    overlay.add_argument("--size", type=int, default=95)
    overlay.add_argument("--bg", default="")
    overlay.add_argument("--env", action="append", default=[])
    overlay.add_argument("command", nargs=argparse.REMAINDER)
    paste = sub.add_parser("paste")
    paste.add_argument("--clipboard-fallback", action="store_true")
    text = sub.add_parser("text")
    text.add_argument("--lines", type=int, default=50)
    notify = sub.add_parser("notify")
    notify.add_argument("message")
    notify.add_argument("--title", default="codeflow")
    for name in ("type", "enter", "selection", "copied", "cwd", "name", "key", "busy", "kind"):
        sub.add_parser(name)
    args = parser.parse_args(argv)

    term = detect()
    if args.action == "overlay":
        command = args.command[1:] if args.command[:1] == ["--"] else args.command
        if not command:
            parser.error("overlay needs a command after --")
        env = dict(item.split("=", 1) for item in args.env)
        return term.overlay(command, size=args.size, bg=args.bg, env=env)
    if args.action == "paste":
        return term.paste(sys.stdin.read(), clipboard_fallback=args.clipboard_fallback)
    if args.action == "type":
        term.type(sys.stdin.read())
    elif args.action == "enter":
        term.enter()
    elif args.action == "text":
        sys.stdout.write(term.text(args.lines))
    elif args.action == "notify":
        term.notify(args.message, args.title)
    else:
        value = term.kind if args.action == "kind" else getattr(term, args.action)()
        sys.stdout.write(value + ("\n" if args.action not in ("selection", "copied") else ""))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except BridgeError as error:
        print(f"term-bridge: {error}", file=sys.stderr)
        sys.exit(1)
