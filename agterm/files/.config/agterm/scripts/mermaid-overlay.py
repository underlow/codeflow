#!/usr/bin/env python3
"""Show the selected Mermaid source as a diagram over the pane.

agterm: an HTML overlay with zoom and the source. Rex has no HTML overlay, so the diagram is drawn
in a terminal overlay: as text by termaid (instant), or, when termaid cannot draw it, as a PNG from
mmdc (several seconds: it starts Chrome) shown by term-image.py. Esc closes it.
"""
import hashlib
import html
import importlib.util
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import textwrap
import time
import termios
import tty

VERSION = "11.12.1"
SHA256 = "198b19442f86f0b46a17e56d3abf744c3a28a3427e66fa8dada3b589a77babcc"
URL = f"https://cdn.jsdelivr.net/npm/mermaid@{VERSION}/dist/mermaid.min.js"


def source_from_selection(selection):
    lines = selection.strip().splitlines()
    if lines and lines[0].strip().lower() in {"mermaid", "```mermaid", "~~~mermaid"}:
        opener = lines.pop(0).strip()
        if opener.startswith(("```", "~~~")) and lines and lines[-1].strip() == opener[:3]:
            lines.pop()
    source = textwrap.dedent("\n".join(lines)).strip()
    if not source:
        raise ValueError("Выделите код Mermaid в терминале и вызовите команду ещё раз.")
    return source


def library_path():
    cache = Path.home() / "Library/Caches/agterm-mermaid"
    cache.mkdir(parents=True, exist_ok=True)
    target = cache / f"mermaid-{VERSION}.min.js"
    if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest() == SHA256:
        return target
    # Download to a unique file; interrupted or simultaneous launches cannot poison the cache.
    with tempfile.TemporaryDirectory(dir=cache) as directory:
        download = Path(directory) / "mermaid.js"
        subprocess.run(["/usr/bin/curl", "-fsSL", "--connect-timeout", "10", "--max-time", "60",
                        URL, "-o", str(download)], check=True)
        if hashlib.sha256(download.read_bytes()).hexdigest() != SHA256:
            raise ValueError("Не совпала контрольная сумма библиотеки Mermaid.")
        download.replace(target)
    return target


def page(source):
    template = Path(__file__).with_name("mermaid-overlay.html").read_text()
    # Selected terminal output is text, never executable HTML or JavaScript.
    return template.replace("<!-- MERMAID_SOURCE -->", html.escape(source))


def load_bridge():
    path = Path.home() / ".local/bin/term-bridge.py"
    spec = importlib.util.spec_from_file_location("term_bridge", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def selected_source(term):
    selection = term.selection()
    if selection.strip():
        return source_from_selection(selection)
    # Claude's fullscreen renderer owns its selection and normally copies it on release.
    # Accept only recognisable diagram text, never an unrelated clipboard value.
    copied = term.copied()
    if copied.strip():
        source = source_from_selection(copied)
        definition = "\n".join(line for line in source.splitlines() if not line.lstrip().startswith("%%")).lstrip()
        if re.match(r"(?:flowchart|graph|sequenceDiagram|classDiagram|stateDiagram(?:-v2)?|erDiagram|"
                    r"journey|gantt|pie|quadrantChart|requirementDiagram|gitGraph|mindmap|timeline|"
                    r"zenuml|sankey-beta|xychart(?:-beta)?|block-beta|packet-beta|architecture-beta|"
                    r"kanban|radar-beta|treemap-beta)\b", definition):
            return source
    raise ValueError("В Claude Code выделите код, нажмите Ctrl+Shift+C и снова вызовите Mermaid. "
                     "Либо выделите код с зажатым Shift, чтобы выделение прочитал терминал.")


def find_mmdc():
    for candidate in (os.environ.get("MMDC") or "", shutil.which("mmdc") or "",
                      str(Path.home() / ".config/herdr-app/tools/mermaid/node_modules/.bin/mmdc")):
        if candidate and os.access(candidate, os.X_OK):
            return candidate
    raise ValueError("Для Mermaid в Rex нужен mmdc (npm i -g @mermaid-js/mermaid-cli) или MMDC с путём к нему.")


LOCK = Path(tempfile.gettempdir()) / "rex-mermaid.lock"


def show_rex(term, source):
    """Open the overlay at once and render inside it; a second press while it is open does nothing."""
    try:
        LOCK.mkdir()
    except FileExistsError:
        if time.time() - LOCK.stat().st_mtime < 600:
            return
        LOCK.touch()
    try:
        with tempfile.TemporaryDirectory(prefix="rex-mermaid-") as directory:
            diagram = Path(directory) / "diagram.mmd"
            diagram.write_text(source)
            term.overlay([sys.executable, "-I", str(Path(__file__).resolve()), "--render", str(diagram)], size=95)
    finally:
        LOCK.rmdir()


def wait_for_escape(hint):
    print(f"\n  \033[2m{hint}\033[0m", end="", flush=True)
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        while sys.stdin.read(1) not in ("\x1b", "q", "\x03"):
            pass
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)


def show_text(diagram):
    """termaid's drawing, or False when termaid is missing or cannot draw this diagram."""
    termaid = shutil.which("termaid") or "/opt/homebrew/bin/termaid"
    if not os.access(termaid, os.X_OK):
        return False
    columns, rows = shutil.get_terminal_size()
    result = subprocess.run([termaid, "--width", str(columns - 4), str(diagram)],
                            capture_output=True, text=True, timeout=30)
    drawing = result.stdout.rstrip("\n")
    if result.returncode != 0 or not drawing.strip():
        return False
    lines = drawing.splitlines()
    if len(lines) + 4 <= rows and max(len(line) for line in lines) <= columns - 2:
        print("\n" + "\n".join("  " + line for line in lines))
        wait_for_escape("Esc — закрыть")
    else:
        # too big for the overlay: a pager scrolls both ways; q closes it
        subprocess.run(["/usr/bin/less", "-RS", "-~", "--prompt=q — закрыть, стрелки — прокрутка"],
                       input=drawing + "\n", text=True)
    return True


def render_and_show(diagram):
    """Runs inside the overlay: termaid as text, else mmdc to PNG shown by term-image.py."""
    try:
        if show_text(diagram):
            return
    except (OSError, subprocess.TimeoutExpired):
        pass
    print("\n  Рисую диаграмму картинкой (запускается Chrome)…", flush=True)
    png = diagram.with_suffix(".png")
    try:
        command = [find_mmdc(), "-i", str(diagram), "-o", str(png), "-b", "white", "-s", "2", "-q"]
        chrome = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
        if not os.environ.get("PUPPETEER_EXECUTABLE_PATH") and chrome.exists():
            config = diagram.with_name("puppeteer.json")
            config.write_text(json.dumps({"executablePath": str(chrome)}))
            command += ["-p", str(config)]
        result = subprocess.run(command, capture_output=True, text=True, timeout=120)
        if result.returncode != 0 or not png.exists():
            lines = (result.stderr or result.stdout).strip().splitlines()
            raise ValueError(next((l for l in lines if "Error" in l), lines[0] if lines else "mmdc failed"))
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        print(f"\n  Mermaid: {error}\n\n  Enter — закрыть", flush=True)
        input()
        return
    viewer = Path.home() / ".local/bin/term-image.py"
    os.execv(sys.executable, [sys.executable, "-I", str(viewer), str(png)])


def main():
    bridge = load_bridge()
    try:
        term = bridge.detect()
    except bridge.BridgeError as error:
        raise ValueError(str(error))
    try:
        source = selected_source(term)
        if term.kind == "rex":
            show_rex(term, source)
        else:
            show_agterm(term, source)
    except (ValueError, bridge.BridgeError) as error:
        if term.kind == "rex":  # agterm shows stderr itself (--error-hud in keymap.conf)
            term.notify(str(error), "Mermaid")
        raise ValueError(str(error))


def show_agterm(term, source):
    session, socket = term.sid, term.socket
    library = library_path()
    with tempfile.TemporaryDirectory(prefix="agterm-mermaid-") as directory:
        root = Path(directory)
        shutil.copyfile(library, root / "mermaid.min.js")
        document = root / "diagram.html"
        document.write_text(page(source))
        result = subprocess.run([
            term.ctl, "session", "overlay", "open", "--html", str(document),
            "--cwd", directory, "--js", "--block", "--size-percent", "95",
            "--target", session, *(["--socket", socket] if socket else []),
        ], stdout=subprocess.DEVNULL)
        # --block returns 2 for normal dismissal; preserve genuine open failures.
        if result.returncode not in (0, 2):
            raise ValueError("Не удалось открыть Mermaid: проверьте, не занят ли оверлей.")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--render"]:
        render_and_show(Path(sys.argv[2]))
        sys.exit(0)
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
        print(f"Mermaid: {error}", file=sys.stderr)
        sys.exit(1)
