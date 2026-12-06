# SPDX-License-Identifier: MIT
"""The World in One Picture -- Sunday 6 December 2026.

A pure-stdlib Python program that draws a newspaper front page summing up
6 December 2026's world news and writes it to /output/entry.png (or
$MAKEFUN_OUTPUT_DIR/entry.png outside the grader). No network, no files
read, no randomness: the same bytes come out of every run.

Stories (all reported on 6 December 2026):
  lead   US military executes Fort Hood gunman Nidal Hasan by firing squad,
         the first US military execution in 65 years.
  China  26 killed in an expressway tunnel fire in eastern China.
  Pak.   8 killed in a militant attack on the Reko Diq gold mine, Balochistan.
  Gaza   a new storm threatens Gaza after earlier storms hit 220,000 people.
  Ukr.   Ukrainian missiles and drones hit the Redkino chemical plant, Tver.
  UK     MI6 chief warns of AI-boosted Russian lies in an election year.
  Sport  Judd Trump faces Wu Yize in the UK Championship snooker final.
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 243, 234)
INK = (22, 26, 36)
NAVY = (16, 36, 74)
NAVY_SOFT = (28, 54, 104)
RED = (176, 32, 32)
GOLD = (198, 158, 40)
GREY = (108, 112, 122)
LINE = (60, 64, 76)
WHITE = (255, 255, 255)
CREAM = (232, 226, 208)
ORANGE = (214, 96, 20)
TEAL = (16, 110, 110)
GREEN = (34, 120, 60)
SKY = (90, 140, 190)
SLATE = (84, 96, 116)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows, one 5-bit value per row, bit 4 = leftmost pixel.
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
    ".": (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    ",": (0x00, 0x00, 0x00, 0x00, 0x0C, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    "-": (0x00, 0x00, 0x00, 0x1F, 0x00, 0x00, 0x00),
    ":": (0x00, 0x0C, 0x00, 0x00, 0x00, 0x0C, 0x00),
    ";": (0x00, 0x0C, 0x00, 0x00, 0x0C, 0x04, 0x08),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "/": (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    "%": (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "+": (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    "=": (0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "*": (0x00, 0x04, 0x15, 0x0E, 0x15, 0x04, 0x00),
    '"': (0x0A, 0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00),
}


def text_width(text, scale):
    """Pixel width of text at the given scale (6 px per char cell)."""
    return len(text) * 6 * scale


def draw_text(px, x, y, text, scale, color):
    """Draw uppercase text (chars outside the font render as space)."""
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits & (0x10 >> col):
                    for dy in range(scale):
                        for dx in range(scale):
                            px[y + row * scale + dy][cx + col * scale + dx] = color
        cx += 6 * scale
    return cx


def wrap(text, scale, max_width):
    """Greedy word wrap; returns a list of lines fitting max_width."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_text_block(px, x, y, text, scale, color, max_width, line_gap=4):
    """Draw wrapped text; returns the y just below the last line."""
    for line in wrap(text, scale, max_width):
        draw_text(px, x, y, line, scale, color)
        y += 7 * scale + line_gap
    return y


# ------------------------------------------------------------------- canvas
def new_canvas():
    return [[PAPER for _ in range(W)] for _ in range(H)]


def rect(px, x, y, w, h, color):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    for yy in range(y0, y1):
        row = px[yy]
        for xx in range(x0, x1):
            row[xx] = color


def rect_border(px, x, y, w, h, color, t=2):
    rect(px, x, y, w, t, color)
    rect(px, x, y + h - t, w, t, color)
    rect(px, x, y, t, h, color)
    rect(px, x + w - t, y, t, h, color)


def hline(px, x, y, w, color, t=1):
    rect(px, x, y, w, t, color)


def line(px, x0, y0, x1, y1, color, t=1):
    """Bresenham line with square thickness t."""
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    half = t // 2
    while True:
        for oy in range(-half, half + 1):
            for ox in range(-half, half + 1):
                xx, yy = x0 + ox, y0 + oy
                if 0 <= xx < W and 0 <= yy < H:
                    px[yy][xx] = color
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy


def circle(px, cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if 0 <= xx < W and 0 <= yy < H:
                if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                    px[yy][xx] = color


def ring(px, cx, cy, r, color, t=3):
    for yy in range(cy - r - t, cy + r + t + 1):
        for xx in range(cx - r - t, cx + r + t + 1):
            if 0 <= xx < W and 0 <= yy < H:
                d2 = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
                if (r - t) * (r - t) <= d2 <= (r + t) * (r + t):
                    px[yy][xx] = color


def triangle(px, pts, color):
    (x0, y0), (x1, y1), (x2, y2) = pts
    ymin, ymax = min(y0, y1, y2), max(y0, y1, y2)
    for yy in range(ymin, ymax + 1):
        xs = []
        for (ax, ay), (bx, by) in (((x0, y0), (x1, y1)),
                                   ((x1, y1), (x2, y2)),
                                   ((x2, y2), (x0, y0))):
            if ay == by:
                continue
            if min(ay, by) <= yy < max(ay, by):
                xs.append(ax + (yy - ay) * (bx - ax) / (by - ay))
        if len(xs) >= 2:
            xa, xb = int(min(xs)), int(max(xs))
            for xx in range(max(0, xa), min(W, xb + 1)):
                if 0 <= yy < H:
                    px[yy][xx] = color


# ------------------------------------------------------------------ PNG out
def write_png(px, path):
    raw = bytearray()
    for row in px:
        raw.append(0)
        for (r, g, b) in row:
            raw += bytes((r, g, b))

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


# ------------------------------------------------------------- illustrations
def draw_flag(px, x, y, w, h):
    """Small US flag: 13 stripes, blue canton with star dots."""
    stripe = max(1, h // 13)
    for i in range(13):
        rect(px, x, y + i * stripe, w, stripe,
             (178, 34, 52) if i % 2 == 0 else WHITE)
    cw, ch = w * 2 // 5, stripe * 7
    rect(px, x, y, cw, ch, NAVY)
    for r in range(4):
        for c in range(5):
            circle(px, x + 8 + c * (cw - 14) // 4, y + 7 + r * (ch - 12) // 3,
                   2, WHITE)


def draw_courthouse(px, x, y, w, h):
    """Courthouse: pediment, columns, steps."""
    rect(px, x, y + h - 14, w, 14, SLATE)               # steps
    rect(px, x + 6, y + h - 26, w - 12, 12, NAVY_SOFT)  # base
    col_w = (w - 40) // 4
    for i in range(4):
        cx = x + 20 + i * (col_w + 4)
        rect(px, cx, y + 52, col_w, h - 78, WHITE)
        rect(px, cx - 3, y + 46, col_w + 6, 6, WHITE)
    triangle(px, [(x, y + 52), (x + w, y + 52), (x + w // 2, y + 6)], NAVY)
    circle(px, x + w // 2, y + 34, 8, GOLD)


def draw_lead_art(px, x, y, w, h):
    """Lead illustration: a large US flag, centred, on a pale panel."""
    rect(px, x, y, w, h, CREAM)
    rect_border(px, x, y, w, h, NAVY, 3)
    fw = w - 60
    fh = fw * 10 // 19
    draw_flag(px, x + 30, y + (h - fh) // 2, fw, fh)


def draw_flame(px, cx, cy, s):
    """Stylised flame: outer, mid and inner tongues."""
    triangle(px, [(cx - 26 * s // 10, cy + 22 * s // 10),
                  (cx + 26 * s // 10, cy + 22 * s // 10),
                  (cx, cy - 26 * s // 10)], ORANGE)
    triangle(px, [(cx - 15 * s // 10, cy + 22 * s // 10),
                  (cx + 15 * s // 10, cy + 22 * s // 10),
                  (cx + 4 * s // 10, cy - 12 * s // 10)], RED)
    triangle(px, [(cx - 7 * s // 10, cy + 22 * s // 10),
                  (cx + 7 * s // 10, cy + 22 * s // 10),
                  (cx, cy + 2 * s // 10)], GOLD)


def draw_mountains(px, x, y, w, h):
    triangle(px, [(x, y + h), (x + w // 2, y + 8), (x + w, y + h)], SLATE)
    triangle(px, [(x + w // 3, y + h), (x + w * 2 // 3, y + h // 3),
                  (x + w, y + h)], (70, 76, 92))
    triangle(px, [(x + w // 2 - 10, y + 22), (x + w // 2 + 10, y + 22),
                  (x + w // 2, y + 8)], WHITE)
    line(px, x + 8, y + h - 6, x + w - 8, y + 10, (60, 44, 28), 4)
    line(px, x + 8, y + 10, x + w - 8, y + h - 6, (60, 44, 28), 4)


def draw_storm(px, x, y, w, h):
    circle(px, x + w // 3, y + h // 3, 22, SLATE)
    circle(px, x + w // 2, y + h // 4, 26, (96, 108, 128))
    circle(px, x + w * 2 // 3, y + h // 3, 22, SLATE)
    rect(px, x + w // 3 - 20, y + h // 3, w // 3 + 40, 18, (96, 108, 128))
    for i in range(5):
        rx = x + 14 + i * 14
        line(px, rx, y + h - 26, rx - 8, y + h - 6, SKY, 3)


def draw_drone(px, cx, cy, s):
    rect(px, cx - 16 * s // 10, cy - 8 * s // 10, 32 * s // 10, 16 * s // 10,
         INK)
    circle(px, cx, cy, 6 * s // 10, RED)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ax = cx + sx * 26 * s // 10
            ay = cy + sy * 16 * s // 10
            line(px, cx, cy, ax, ay, INK, 3)
            circle(px, ax, ay, 9 * s // 10, GREY)
            hline(px, ax - 12 * s // 10, ay, 24 * s // 10, GREY, 2)


def draw_magnifier(px, cx, cy, s):
    ring(px, cx - 6, cy - 6, 22 * s // 10, NAVY, 4)
    line(px, cx + 10, cy + 10, cx + 26, cy + 26, NAVY, 5)
    draw_text(px, cx - 16, cy - 14, "AI", 2, RED)


def draw_snooker(px, x, y, w, h):
    rect(px, x, y, w, h, GREEN)
    rect_border(px, x, y, w, h, (120, 72, 20), 4)
    balls = [(RED, 0), (GOLD, 1), ((20, 20, 20), 2), (SKY, 3), (WHITE, 4)]
    for i, (col, _) in enumerate(balls):
        circle(px, x + 16 + i * 13, y + h // 2, 6, col)
    line(px, x + w - 8, y + 8, x + 16, y + h // 2 - 4, (200, 160, 90), 3)
    circle(px, x + 16, y + h // 2, 6, WHITE)


ICONS = {
    "flame": draw_flame,
    "mountains": draw_mountains,
    "storm": draw_storm,
    "drone": draw_drone,
    "magnifier": draw_magnifier,
    "snooker": draw_snooker,
}


# ------------------------------------------------------------------- layout
def draw_card(px, x, y, w, h, kicker, accent, headline, summary, icon):
    rect(px, x, y, w, h, WHITE)
    rect_border(px, x, y, w, h, LINE, 2)
    rect(px, x + 2, y + 2, w - 4, 26, accent)
    draw_text(px, x + 12, y + 9, kicker, 2, WHITE)
    tx = x + 14
    tw = w - 118
    ty = draw_text_block(px, tx, y + 38, headline, 3, INK, tw, line_gap=3)
    draw_text_block(px, tx, ty + 2, summary, 2, GREY, tw, line_gap=3)
    ix, iy = x + w - 96, y + 40
    if icon == "flame":
        draw_flame(px, ix + 40, iy + 44, 10)
    elif icon == "mountains":
        draw_mountains(px, ix, iy + 6, 80, 78)
    elif icon == "storm":
        draw_storm(px, ix, iy + 6, 80, 78)
    elif icon == "drone":
        draw_drone(px, ix + 40, iy + 44, 10)
    elif icon == "magnifier":
        draw_magnifier(px, ix + 40, iy + 44, 10)
    elif icon == "snooker":
        draw_snooker(px, ix, iy + 16, 80, 56)


def build_page():
    px = new_canvas()

    # Masthead
    rect(px, 0, 0, W, 148, NAVY)
    title = "THE WORLD IN ONE PICTURE"
    draw_text(px, (W - text_width(title, 5)) // 2, 22, title, 5, WHITE)
    hline(px, 60, 82, W - 120, GOLD, 3)
    date = "SUNDAY, 6 DECEMBER 2026"
    draw_text(px, (W - text_width(date, 4)) // 2, 100, date, 4, GOLD)
    hline(px, 0, 148, W, GOLD, 4)

    # Lead story
    lx, ly, lw, lh = 28, 168, 968, 236
    rect(px, lx, ly, lw, lh, WHITE)
    rect_border(px, lx, ly, lw, lh, NAVY, 3)
    rect(px, lx + 3, ly + 3, lw - 6, 30, RED)
    draw_text(px, lx + 16, ly + 11, "UNITED STATES  -  LEAD STORY", 2, WHITE)
    headline = "FORT HOOD GUNMAN EXECUTED BY FIRING SQUAD"
    hy = draw_text_block(px, lx + 16, ly + 48, headline, 4, INK, 560,
                         line_gap=4)
    summary = ("FORMER ARMY MAJOR NIDAL HASAN IS PUT TO DEATH AT FORT "
               "HOOD, TEXAS. THE FIRST US MILITARY EXECUTION IN 65 YEARS. "
               "HE KILLED 13 PEOPLE IN THE 2009 ATTACK.")
    draw_text_block(px, lx + 16, hy + 8, summary, 2, GREY, 560, line_gap=3)
    draw_lead_art(px, lx + 616, ly + 44, 320, 176)

    # Story grid: 2 columns x 3 rows
    cards = [
        ("CHINA", RED,
         "TUNNEL FIRE KILLS 26 IN CHINA",
         "A TRUCK CATCHES FIRE IN AN EXPRESSWAY TUNNEL IN EASTERN CHINA.",
         "flame"),
        ("PAKISTAN", (120, 72, 20),
         "8 KILLED IN ATTACK ON GOLD MINE",
         "GUNMEN HIT THE REKO DIQ MINE IN BALOCHISTAN. DOZENS HELD HOSTAGE.",
         "mountains"),
        ("GAZA", TEAL,
         "GAZA BRACES FOR A NEW STORM",
         "EARLIER STORMS HIT 220,000 PEOPLE AND DAMAGED 103,000 TENTS.",
         "storm"),
        ("UKRAINE", NAVY_SOFT,
         "UKRAINE HITS RUSSIAN CHEMICAL PLANT",
         "MISSILES AND DRONES STRIKE THE REDKINO PLANT IN TVER OVERNIGHT.",
         "drone"),
        ("UNITED KINGDOM", SLATE,
         "MI6 WARNS OF AI-BOOSTED RUSSIAN LIES",
         "THE SPY CHIEF WARNS OF LIES SPREAD IN AN ELECTION YEAR.",
         "magnifier"),
        ("SPORT", GREEN,
         "TRUMP FACES WU YIZE IN SNOOKER FINAL",
         "JUDD TRUMP MEETS THE NEW WORLD NUMBER ONE IN THE UK FINAL.",
         "snooker"),
    ]
    gx, gy = 28, 424
    cw, chh, gap = 476, 172, 16
    for i, (kicker, accent, headline, summary, icon) in enumerate(cards):
        cx = gx + (i % 2) * (cw + gap)
        cy = gy + (i // 2) * (chh + gap)
        draw_card(px, cx, cy, cw, chh, kicker, accent, headline, summary,
                  icon)

    # Footer
    fy = 972
    hline(px, 28, fy, W - 56, GOLD, 3)
    foot = "WORLD NEWS IN ONE IMAGE  -  6 DECEMBER 2026  -  MAKE.FUN"
    draw_text(px, (W - text_width(foot, 2)) // 2, fy + 12, foot, 2, GREY)
    return px


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(build_page(), path)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
