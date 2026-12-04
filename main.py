#!/usr/bin/env python3
"""Render a newspaper front page summing up Thursday 3 December 2026.

Pure standard library: the image is drawn pixel by pixel into an RGB
buffer and written out as a PNG with zlib. No network, no randomness,
no timestamps, so two runs write identical bytes.

Layout (1024 x 1024):
  masthead, lead obituary (Buffett), then six short stories in two
  rows of three, an "also today" strip and a footer line.
"""

import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 242, 231)
INK = (24, 24, 22)
NAVY = (20, 33, 61)
NAVY_LT = (38, 58, 96)
GOLD = (176, 141, 58)
RED = (158, 34, 28)
TEAL = (14, 92, 86)
SKY = (120, 164, 196)
GREY = (110, 104, 92)
WHITE = (250, 248, 242)

# ---------------------------------------------------------------- font
# A 5x7 bitmap font, drawn from scratch. Each glyph is seven rows of
# five characters; '#' is a set pixel. Only capitals, digits and a
# small set of punctuation are needed: all copy is upper-cased first.

FONT = {
    "A": (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "B": ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    "C": (" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"),
    "D": ("#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "),
    "E": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    "F": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    "G": (" ####", "#    ", "#    ", "# ###", "#   #", "#   #", " ### "),
    "H": ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "I": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"),
    "J": ("  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "),
    "K": ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    "L": ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    "M": ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    "N": ("#   #", "##  #", "##  #", "# # #", "#  ##", "#  ##", "#   #"),
    "O": (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "P": ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    "Q": (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    "R": ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    "S": (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    "T": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    "U": ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "V": ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    "W": ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    "X": ("#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"),
    "Y": ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    "Z": ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    "0": (" ### ", "#  ##", "# # #", "##  #", "#   #", "#   #", " ### "),
    "1": ("  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    "2": (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    "3": ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    "4": ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    "5": ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    "6": (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    "7": ("#####", "    #", "   # ", "   # ", "  #  ", "  #  ", "  #  "),
    "8": (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    "9": (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
    " ": ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
    ".": ("     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "),
    ",": ("     ", "     ", "     ", "     ", " ##  ", " ##  ", " #   "),
    ":": ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", "     "),
    ";": ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", " #   "),
    "!": ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "),
    "?": (" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "),
    "'": ("  #  ", "  #  ", " #   ", "     ", "     ", "     ", "     "),
    '"': (" # # ", " # # ", "     ", "     ", "     ", "     ", "     "),
    "-": ("     ", "     ", "     ", " ### ", "     ", "     ", "     "),
    "(": ("   # ", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   # "),
    ")": (" #   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", " #   "),
    "/": ("    #", "    #", "   # ", "  #  ", " #   ", "#    ", "#    "),
    "%": ("##  #", "## # ", "  #  ", " #   ", "#  ##", "#  ##", "     "),
    "&": (" ##  ", "#  # ", "# #  ", " #   ", "# # #", "#  # ", " ## #"),
    "+": ("     ", "  #  ", "  #  ", " ### ", "  #  ", "  #  ", "     "),
    "=": ("     ", "     ", " ### ", "     ", " ### ", "     ", "     "),
    "$": ("  #  ", " ### ", "#   #", " ### ", "#   #", " ### ", "  #  "),
}


def glyph_width(scale):
    return 5 * scale + scale


def text_width(text, scale):
    return len(text) * glyph_width(scale) - scale


def wrap_text(text, scale, max_width):
    """Split text into lines that fit max_width pixels at the scale."""
    words = text.upper().split(" ")
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if text_width(trial, scale) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


# ---------------------------------------------------------------- canvas

class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, color):
        self.fill_rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.fill_rect(x, y, 1, h, color)

    def rect(self, x, y, w, h, color, t=1):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            half = int((r * r - (yy - cy) * (yy - cy)) ** 0.5)
            self.fill_rect(cx - half, yy, half * 2 + 1, 1, color)

    def circle(self, cx, cy, r, color):
        # Midpoint circle outline.
        x = 0
        y = r
        d = 1 - r
        while x <= y:
            for px, py in (
                (cx + x, cy + y), (cx - x, cy + y),
                (cx + x, cy - y), (cx - x, cy - y),
                (cx + y, cy + x), (cx - y, cy + x),
                (cx + y, cy - x), (cx - y, cy - x),
            ):
                self.set(px, py, color)
            if d < 0:
                d += 2 * x + 3
            else:
                d += 2 * (x - y) + 5
                y -= 1
            x += 1

    def fill_polygon(self, points, color):
        """Scanline fill for a simple polygon given as (x, y) pairs."""
        if not points:
            return
        ymin = min(p[1] for p in points)
        ymax = max(p[1] for p in points)
        n = len(points)
        for y in range(ymin, ymax + 1):
            xs = []
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[i]), y, int(xs[i + 1]) - int(xs[i]) + 1, 1, color)

    def draw_glyph(self, x, y, ch, scale, color):
        rows = FONT.get(ch)
        if rows is None:
            rows = FONT["?"]
        for r, row in enumerate(rows):
            for c, bit in enumerate(row):
                if bit == "#":
                    self.fill_rect(x + c * scale, y + r * scale, scale, scale, color)

    def draw_text(self, x, y, text, scale, color):
        for ch in text.upper():
            self.draw_glyph(x, y, ch, scale, color)
            x += glyph_width(scale)
        return x

    def draw_text_centred(self, cx, y, text, scale, color):
        w = text_width(text, scale)
        self.draw_text(cx - w // 2, y, text, scale, color)

    def draw_para(self, x, y, text, scale, color, max_width, leading=None):
        if leading is None:
            leading = 7 * scale + 3
        lines = wrap_text(text, scale, max_width)
        for line in lines:
            self.draw_text(x, y, line, scale, color)
            y += leading
        return y


# ---------------------------------------------------------------- icons
# Small flat scenes drawn inside a 96x64 box at (x, y).

def icon_tanker(c, x, y):
    c.fill_rect(x, y, 96, 64, (214, 228, 238))
    c.fill_rect(x, y + 44, 96, 20, (38, 84, 124))
    c.fill_rect(x + 14, y + 34, 68, 10, (30, 30, 30))
    c.fill_rect(x + 58, y + 24, 12, 10, (30, 30, 30))
    c.fill_polygon([(x + 30, y + 34), (x + 40, y + 8), (x + 50, y + 34)], (232, 116, 28))
    c.fill_polygon([(x + 44, y + 34), (x + 52, y + 16), (x + 60, y + 34)], (240, 178, 44))
    c.fill_circle(x + 74, y + 14, 9, (250, 248, 242))


def icon_kyiv(c, x, y):
    c.fill_rect(x, y, 96, 64, (226, 214, 196))
    c.fill_rect(x + 8, y + 22, 22, 42, (52, 52, 58))
    c.fill_rect(x + 36, y + 12, 24, 52, (70, 66, 60))
    c.fill_rect(x + 66, y + 28, 22, 36, (52, 52, 58))
    for bx, by in ((12, 28), (20, 28), (12, 40), (20, 40), (42, 20), (50, 20),
                   (42, 34), (50, 34), (42, 48), (50, 48), (70, 34), (78, 34)):
        c.fill_rect(x + bx, y + by, 4, 5, (240, 200, 90))
    c.fill_polygon([(x + 44, y + 12), (x + 52, y + 2), (x + 60, y + 12)], (240, 178, 44))
    c.fill_circle(x + 82, y + 10, 7, (232, 116, 28))


def icon_climate(c, x, y):
    c.fill_rect(x, y, 96, 64, (244, 224, 196))
    c.fill_circle(x + 78, y + 12, 10, (240, 178, 44))
    import math as _math
    for k in range(8):
        ang = k * _math.pi / 4
        c.line(x + 78 + int(12 * _math.cos(ang)), y + 12 + int(12 * _math.sin(ang)),
               x + 78 + int(17 * _math.cos(ang)), y + 12 + int(17 * _math.sin(ang)),
               (240, 178, 44))
    c.fill_rect(x + 22, y + 8, 12, 40, (250, 248, 242))
    c.rect(x + 22, y + 8, 12, 40, INK, 2)
    c.fill_circle(x + 28, y + 50, 9, (158, 34, 28))
    c.fill_rect(x + 25, y + 30, 6, 18, (158, 34, 28))
    c.fill_rect(x + 8, y + 56, 40, 2, (158, 34, 28))


def icon_chip(c, x, y):
    c.fill_rect(x, y, 96, 64, (214, 226, 214))
    c.fill_rect(x + 28, y + 14, 40, 36, (30, 42, 54))
    c.rect(x + 28, y + 14, 40, 36, GOLD, 2)
    c.fill_rect(x + 40, y + 26, 16, 12, GOLD)
    for k in range(5):
        c.fill_rect(x + 32 + k * 7, y + 6, 3, 8, INK)
        c.fill_rect(x + 32 + k * 7, y + 50, 3, 8, INK)
        c.fill_rect(x + 20, y + 18 + k * 7, 8, 3, INK)
        c.fill_rect(x + 68, y + 18 + k * 7, 8, 3, INK)
    c.draw_text(x + 30, y + 52, "AI", 1, INK)


def icon_ballot(c, x, y):
    c.fill_rect(x, y, 96, 64, (226, 220, 232))
    c.fill_rect(x + 24, y + 26, 48, 32, (250, 248, 242))
    c.rect(x + 24, y + 26, 48, 32, INK, 2)
    c.fill_rect(x + 38, y + 26, 20, 4, INK)
    c.fill_polygon([(x + 36, y + 26), (x + 44, y + 12), (x + 62, y + 8),
                    (x + 70, y + 14), (x + 52, y + 26)], WHITE)
    c.rect(x + 36, y + 8, 34, 18, INK, 1)
    c.line(x + 42, y + 20, x + 48, y + 14, RED)
    c.line(x + 48, y + 14, x + 62, y + 22, RED)


def icon_medal(c, x, y):
    c.fill_rect(x, y, 96, 64, (238, 226, 200))
    c.fill_circle(x + 48, y + 36, 18, GOLD)
    c.circle(x + 48, y + 36, 18, (120, 92, 30))
    c.circle(x + 48, y + 36, 13, (120, 92, 30))
    c.draw_text(x + 44, y + 30, "N", 2, (120, 92, 30))
    c.fill_polygon([(x + 38, y + 20), (x + 44, y + 4), (x + 48, y + 20)], (158, 34, 28))
    c.fill_polygon([(x + 48, y + 20), (x + 54, y + 4), (x + 60, y + 20)], (20, 33, 61))


def icon_coin(c, x, y, s):
    """Large coin with a rising chart, for the lead panel."""
    c.fill_rect(x, y, s, s, (232, 222, 200))
    c.rect(x, y, s, s, INK, 2)
    c.fill_circle(x + s // 2, y + s // 2 - 18, 78, GOLD)
    c.circle(x + s // 2, y + s // 2 - 18, 78, (120, 92, 30))
    c.circle(x + s // 2, y + s // 2 - 18, 64, (120, 92, 30))
    c.draw_text(x + s // 2 - 30, y + s // 2 - 62, "$", 9, (120, 92, 30))
    pts = [(x + 24, y + s - 46), (x + 84, y + s - 66), (x + 144, y + s - 56),
           (x + 204, y + s - 84), (x + 264, y + s - 96)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        c.line(ax, ay, bx, by, RED)
        c.line(ax, ay + 1, bx, by + 1, RED)
    for px, py in pts:
        c.fill_circle(px, py, 4, RED)
    c.draw_text(x + 24, y + s - 30, "BERKSHIRE $1.2 TN", 2, INK)


# ---------------------------------------------------------------- stories

STORIES_ROW1 = [
    ("THE IRAN WAR", "TANKER HITS MINE IN HORMUZ",
     "AN OIL TANKER EXPLODED AND CAUGHT FIRE AFTER STRIKING A SEA MINE "
     "AS IT LEFT THE STRAIT OF HORMUZ, IRAN'S GUARD NAVY SAID.",
     icon_tanker, TEAL),
    ("WAR IN UKRAINE", "14 KILLED IN KYIV AND KHARKIV",
     "RUSSIAN STRIKES KILLED AT LEAST 14 PEOPLE IN KYIV AND KHARKIV, "
     "UKRAINE SAID, HITTING A SHOPPING CENTRE IN KYIV.",
     icon_kyiv, RED),
    ("CLIMATE", "WORLD PASSES 2C MARK",
     "GLOBAL TEMPERATURES TOPPED 2C ABOVE PRE-INDUSTRIAL LEVELS IN "
     "NOVEMBER, A FIRST ON RECORD, COPERNICUS DATA SHOWED.",
     icon_climate, (176, 110, 20)),
]

STORIES_ROW2 = [
    ("WASHINGTON", "NVIDIA CHIEF GRILLED ON CHINA",
     "JENSEN HUANG FACED THE U.S. SENATE OVER CHINA, AI CHIPS AND EXPORT "
     "CONTROLS, AS LAWMAKERS PRESSED NVIDIA.",
     icon_chip, NAVY_LT),
    ("ISRAEL", "EISENKOT NEARS THE TOP JOB",
     "PRIME MINISTER-ELECT GADI EISENKOT MOVED CLOSER TO OUSTING BENJAMIN "
     "NETANYAHU AFTER ALLIES DEFIED A VETO.",
     icon_ballot, TEAL),
    ("OSLO", "NOBEL PEACE CHIEF OUSTED",
     "NORWAY'S GOVERNING LABOUR PARTY REMOVED JORGEN WATNE FRYDNES, HEAD "
     "OF THE NOBEL PEACE PRIZE COMMITTEE.",
     icon_medal, (120, 92, 30)),
]


def draw_story(c, x, y, w, kicker, headline, body, icon, accent):
    c.fill_rect(x, y, w, 3, accent)
    icon(c, x, y + 10)
    c.draw_text(x + 108, y + 12, kicker, 2, accent)
    c.draw_para(x, y + 84, headline, 3, INK, w, leading=24)
    head_lines = wrap_text(headline, 3, w)
    body_y = y + 84 + len(head_lines) * 24 + 6
    c.draw_para(x, body_y, body, 2, INK, w, leading=17)


def build():
    c = Canvas(W, H, PAPER)

    # ---- masthead
    c.fill_rect(0, 0, W, 122, NAVY)
    c.draw_text_centred(W // 2, 16, "THE WORLD", 8, WHITE)
    c.hline(36, 96, W - 72, GOLD)
    c.draw_text_centred(W // 2, 102, "THURSDAY 3 DECEMBER 2026  -  THE DAY IN ONE PAGE", 2, GOLD)

    # ---- lead story: Buffett obituary
    lx, lw = 36, 596
    c.draw_text(lx, 140, "OBITUARY", 2, RED)
    c.draw_text(lx, 162, "BUFFETT DIES AT 96", 5, INK)
    c.draw_para(lx, 214,
                "THE ORACLE OF OMAHA, WHO BUILT BERKSHIRE HATHAWAY INTO A "
                "$1.2 TRILLION EMPIRE, IS DEAD", 2, NAVY_LT, lw, leading=17)
    c.draw_para(lx, 268,
                "WARREN BUFFETT, THE WORLD'S MOST ADMIRED INVESTOR, DIED "
                "PEACEFULLY ON TUESDAY AT 96, BERKSHIRE HATHAWAY SAID. "
                "TRIBUTES POURED IN FROM WORLD LEADERS AND WALL STREET AS "
                "SHARES IN THE $1.2 TRILLION COMPANY ROSE. GREG ABEL, CHIEF "
                "EXECUTIVE SINCE THE END OF 2025, LEADS THE COMPANY; "
                "HOWARD BUFFETT CHAIRS ITS BOARD.", 2, INK, lw, leading=17)
    icon_coin(c, 660, 140, 296)

    # ---- divider
    c.fill_rect(36, 448, W - 72, 2, INK)

    # ---- story rows
    col_w = 296
    xs = [36, 364, 692]
    for x, (kicker, headline, body, icon, accent) in zip(xs, STORIES_ROW1):
        draw_story(c, x, 466, col_w, kicker, headline, body, icon, accent)
    c.fill_rect(36, 700, W - 72, 1, GREY)
    for x, (kicker, headline, body, icon, accent) in zip(xs, STORIES_ROW2):
        draw_story(c, x, 716, col_w, kicker, headline, body, icon, accent)

    # ---- also-today strip
    c.fill_rect(0, 946, W, 50, NAVY)
    c.draw_text(36, 960, "ALSO TODAY:", 2, GOLD)
    c.draw_para(196, 956,
                "GERMANY SUMMONS RUSSIA'S ENVOY - NEPAL DECLARES 4,000 "
                "FLOOD MISSING DEAD - HOUTHI MISSILE HITS RIYADH",
                2, WHITE, W - 232, leading=17)

    # ---- footer
    c.draw_text_centred(W // 2, 1004,
                        "ALL EVENTS REPORTED ON THURSDAY 3 DECEMBER 2026",
                        2, GREY)
    return c


# ---------------------------------------------------------------- PNG out

def chunk(ctype, data):
    out = struct.pack(">I", len(data)) + ctype + data
    out += struct.pack(">I", zlib.crc32(ctype + data) & 0xFFFFFFFF)
    return out


def write_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(build(), path)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
