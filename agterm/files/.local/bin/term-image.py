#!/usr/bin/env python3
"""Show a PNG in the terminal (kitty graphics protocol), fitted to the window; Esc or q closes.

Used by mermaid-overlay.py inside a Rex overlay. Usage: term-image.py IMAGE.png
"""
import base64
import fcntl
import struct
import sys
import termios
import tty


def png_size(data):
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    return struct.unpack(">II", data[16:24])


def window():
    """Columns, rows and the pixel size of one cell (a guess when the terminal reports none)."""
    rows, cols, xpx, ypx = struct.unpack("HHHH", fcntl.ioctl(sys.stdout.fileno(), termios.TIOCGWINSZ, b"\0" * 8))
    cell_w = xpx / cols if xpx and cols else 8.0
    cell_h = ypx / rows if ypx and rows else 16.0
    return cols, rows, cell_w, cell_h


def fit(width, height, cols, rows, cell_w, cell_h):
    """Cells to draw in: the largest box that keeps the aspect, never larger than the image itself."""
    room_w, room_h = (cols - 2) * cell_w, (rows - 2) * cell_h
    scale = min(room_w / width, room_h / height, 1.0)
    return max(1, round(width * scale / cell_w)), max(1, round(height * scale / cell_h))


def draw(data, c, r):
    payload = base64.b64encode(data).decode()
    chunks = [payload[i:i + 4096] for i in range(0, len(payload), 4096)]
    out = sys.stdout
    out.write("\033[2J\033[H\033[?25l\n ")
    for i, chunk in enumerate(chunks):
        head = f"f=100,a=T,q=2,c={c},r={r}," if i == 0 else ""
        out.write(f"\033_G{head}m={1 if i < len(chunks) - 1 else 0};{chunk}\033\\")
    out.write("\r\n\n \033[2mEsc — закрыть\033[0m")
    out.flush()


def main():
    data = open(sys.argv[1], "rb").read()
    width, height = png_size(data)
    c, r = fit(width, height, *window())
    draw(data, c, r)
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        while sys.stdin.read(1) not in ("\x1b", "q", "\x03"):
            pass
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)
        sys.stdout.write("\033_Ga=d\033\\\033[?25h")
        sys.stdout.flush()


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, IndexError) as error:
        print(f"term-image: {error}", file=sys.stderr)
        input("Enter — закрыть")
        sys.exit(1)
