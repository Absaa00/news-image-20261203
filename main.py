#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""news-image-20261203 — The World Today, Thursday 3 December 2026.

A one-page newspaper front page summing up 3 December 2026's world news
in a single 1024x1024 PNG. Pure Python 3 stdlib only: no Pillow, no
network, no randomness, no timestamps. Two runs write byte-identical
output (fixed strings, fixed geometry, zlib level 9, no ancillary chunks).

Stories (all real, reported 3 Dec 2026):
  1. Warren Buffett dead at 96 — Berkshire Hathaway, $1.2T, $350B cash
  2. Kim Jong Un in Beijing — first state visit to China in 15 years
  3. India Lok Sabha passes Delimitation Bill 363-166 — 850 seats
  4. Russian strikes kill 24 across Ukraine — German embassy in Kyiv hit
  5. Brent crude tops $96 a barrel on Strait of Hormuz shipping fears
  6. US House passes Epstein files bill — now on Trump's desk
In brief: 50 migrants dead off Mauritania; Michael Caine dead at 93;
Messi's Miami out of the MLS playoffs; India GDP +7.9%; Oxford word of
the year "slopaganda".

Usage: python3 main.py [--output-dir DIR]   (default: /output)
"""
import argparse
import os
import struct
import sys
import zlib

W, H = 1024, 1024

PAPER = (246, 241, 227)
INK = (20, 20, 20)
RED = (163, 22, 33)
BLUE = (31, 78, 121)
GOLD = (150, 110, 40)
GREY = (96, 90, 78)
LIGHT = (232, 225, 203)
DARKRED = (120, 16, 24)
GREEN = (44, 104, 52)
WHITE = (255, 255, 255)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 cells ('#' = ink). Uppercase only; text is
# upper-cased at render time. One column of spacing between characters.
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
    "N": ("#   #", "##  #", "# # #", "#  ##", "#   #", "#   #", "#   #"),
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
    "0": (" ### ", "#   #", "#  ##", "# # #", "##  #", "#   #", " ### "),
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
    ".": ("     ", "     ", "     ", "     ", "     ", "     ", " ##  "),
    ",": ("     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "),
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
    "%": ("##  #", "## # ", "   # ", "  #  ", " #   ", "# ## ", "#  ##"),
    "$": ("  #  ", " ####", "# #  ", " ### ", "  # #", "#### ", "  #  "),
    "&": (" ##  ", "#  # ", "#  # ", " #   ", "# # #", "#  # ", " ## #"),
    "+": ("     ", "  #  ", "  #  ", " ### ", "  #  ", "  #  ", "     "),
    "=": ("     ", "     ", " ### ", "     ", " ### ", "     ", "     "),
    "*": ("     ", " # # ", " ### ", "#####", " ### ", " # # ", "     "),
    "\u2022": ("     ", "     ", " ### ", " ### ", " ### ", "     ", "     "),
    "\u2014": ("     ", "     ", "     ", "#####", "     ", "     ", "     "),
    "\u2019": ("  #  ", "  #  ", " #   ", "     ", "     ", "     ", "     "),
}

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c, t=1):
        self.fill_rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill_rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            self.fill_rect(x - t // 2, y - t // 2, t, t, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, c, filled=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if filled:
                    if d2 <= r * r:
                        self.set(xx, yy, c)
                else:
                    if r * r - 2 * r <= d2 <= r * r:
                        self.set(xx, yy, c)

    def star(self, cx, cy, r, c):
        # 5-point starburst: 10 spokes from the centre.
        import math
        for k in range(10):
            ang = -math.pi / 2 + k * math.pi / 5
            rr = r if k % 2 == 0 else r // 2
            x1 = cx + int(rr * math.cos(ang))
            y1 = cy + int(rr * math.sin(ang))
            self.line(cx, cy, x1, y1, c, 2)
        self.circle(cx, cy, max(2, r // 5), c)

    def text_width(self, s, scale):
        return sum(6 for _ in s) * scale - scale

    def draw_text(self, x, y, s, scale, c, align="left"):
        s = s.upper()
        w = self.text_width(s, scale)
        if align == "center":
            x -= w // 2
        elif align == "right":
            x -= w
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == "#":
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, c)
            cx += 6 * scale
        return w

    def wrap(self, s, scale, max_w):
        words = s.upper().split()
        lines, cur = [], ""
        for word in words:
            trial = (cur + " " + word).strip()
            if self.text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


def encode_png(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


# ---------------------------------------------------------------- layout
def panel(cv, x, y, w, h, kicker, headline, sub, accent, visual):
    """One newspaper panel: kicker, headline, sub-text, visual strip."""
    cv.fill_rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, h, INK, 2)
    cv.fill_rect(x + 2, y + 2, w - 4, 26, accent)
    cv.draw_text(x + 12, y + 8, kicker, 2, WHITE)
    # headline, up to 2 lines, scale 4 then 3
    hx, hy = x + 12, y + 38
    maxw = w - 24
    lines = cv.wrap(headline, 4, maxw)
    sc = 4
    if len(lines) > 2:
        lines = cv.wrap(headline, 3, maxw)
        sc = 3
    for ln in lines[:2]:
        cv.draw_text(hx, hy, ln, sc, INK)
        hy += 7 * sc + 6
    # sub text, scale 2, max 2 lines so it never touches the visual strip
    sy = hy + 2
    for ln in cv.wrap(sub, 2, maxw)[:2]:
        cv.draw_text(x + 12, sy, ln, 2, INK)
        sy += 16
    # visual strip at the bottom of the panel
    vy = y + h - 62
    cv.hline(x + 2, vy - 6, w - 4, INK, 1)
    visual(cv, x + 12, vy, w - 24, 56)


def draw_bars(cv, x, y, w, h, values, color, labels=None):
    n = len(values)
    bw = w // n
    mx = max(values)
    for i, v in enumerate(values):
        bh = max(4, int((v / mx) * (h - 14)))
        bx = x + i * bw + 4
        cv.fill_rect(bx, y + h - bh, bw - 8, bh, color)
        if labels:
            cv.draw_text(bx + (bw - 8) // 2, y + h - 12, labels[i], 1, INK,
                         align="center")


def draw_flag(cv, x, y, w, h, c, star_c):
    cv.fill_rect(x, y, w, h, c)
    cv.rect(x, y, w, h, INK, 1)
    cv.star(x + w // 2, y + h // 2, min(w, h) // 3, star_c)


# ---------------------------------------------------------------- visuals
def vis_buffett(cv, x, y, w, h):
    # Rising Berkshire bars + the years 1930-2026.
    vals = [18, 30, 26, 44, 58, 74, 96]
    draw_bars(cv, x, y, w - 150, h, vals, BLUE)
    cv.draw_text(x + w - 140, y - 6, "1930", 2, GREY)
    cv.draw_text(x + w - 140, y + 14, "2026", 2, GREY)
    cv.draw_text(x + w - 140, y + 30, "96 YRS", 2, RED)


def vis_kim(cv, x, y, w, h):
    # Two flags: China and North Korea, "15 YEARS" between them.
    fw = 92
    draw_flag(cv, x + 8, y + 4, fw, 44, RED, GOLD)
    cv.draw_text(x + 118, y + 6, "15", 4, RED)
    cv.draw_text(x + 118, y + 34, "YEARS", 2, INK)
    draw_flag(cv, x + w - fw - 8, y + 4, fw, 44, BLUE, WHITE)


def vis_india(cv, x, y, w, h):
    # Vote bars: 363 for, 166 against.
    cv.draw_text(x, y + 2, "FOR 363", 2, GREEN)
    cv.fill_rect(x + 92, y + 2, 200, 14, GREEN)
    cv.draw_text(x, y + 26, "AGAINST 166", 2, RED)
    cv.fill_rect(x + 92, y + 26, 92, 14, RED)
    cv.draw_text(x + 300, y + 2, "850", 4, INK)
    cv.draw_text(x + 300, y + 32, "SEATS", 2, INK)


def vis_kyiv(cv, x, y, w, h):
    # Skyline under a blast starburst; "24" dead.
    base = y + h - 12
    heights = [26, 40, 18, 46, 30, 38, 22]
    bw = (w - 130) // len(heights)
    for i, hh in enumerate(heights):
        cv.fill_rect(x + i * bw, base - hh, bw - 4, hh, INK)
    cv.star(x + w - 90, y + 16, 14, RED)
    cv.draw_text(x + w - 132, y + 36, "24 KILLED", 2, RED)


def vis_oil(cv, x, y, w, h):
    # Oil barrel + rising price arrow past $96.
    bx, by = x + 6, y + 2
    cv.fill_rect(bx, by, 64, 48, INK)
    cv.fill_rect(bx + 4, by + 4, 56, 10, GOLD)
    cv.draw_text(bx + 8, by + 20, "OIL", 3, WHITE)
    cv.line(x + 100, y + 46, x + 200, y + 26, RED, 3)
    cv.line(x + 200, y + 26, x + 300, y + 6, RED, 3)
    cv.line(x + 300, y + 6, x + 288, y + 8, RED, 3)
    cv.line(x + 300, y + 6, x + 296, y + 18, RED, 3)
    cv.draw_text(x + 320, y + 2, "$96+", 4, RED)
    cv.draw_text(x + 320, y + 32, "BRENT", 2, INK)


def vis_epstein(cv, x, y, w, h):
    # Stack of files + Capitol dome.
    for i in range(3):
        fx = x + 6 + i * 10
        cv.fill_rect(fx, y + 44 - i * 10, 110, 10, WHITE)
        cv.rect(fx, y + 44 - i * 10, 110, 10, INK, 1)
        cv.hline(fx + 6, y + 48 - i * 10, 60, GREY, 1)
    cv.draw_text(x + 150, y + 2, "FILES", 3, INK)
    cv.draw_text(x + 150, y + 26, "RELEASED?", 2, RED)
    # small dome
    dx = x + w - 90
    cv.fill_rect(dx, y + 30, 70, 22, BLUE)
    for i in range(5):
        cv.fill_rect(dx + 6 + i * 13, y + 30, 4, 22, WHITE)
    cv.circle(dx + 35, y + 30, 18, BLUE)
    cv.fill_rect(dx + 17, y + 30, 36, 4, BLUE)


def render():
    cv = Canvas(W, H, PAPER)
    cv.rect(0, 0, W, H, INK, 6)
    cv.rect(10, 10, W - 20, H - 20, INK, 1)

    # ---- masthead
    cv.draw_text(512, 26, "THURSDAY 3 DECEMBER 2026  \u2022  ONE PAGE  \u2022  SIX STORIES",
                 2, GREY, align="center")
    cv.draw_text(512, 48, "THE WORLD TODAY", 7, INK, align="center")
    cv.fill_rect(24, 104, 976, 4, INK)
    cv.fill_rect(24, 112, 976, 1, INK)

    # ---- lead story: Buffett
    lx, ly, lw, lh = 24, 122, 976, 190
    cv.fill_rect(lx, ly, lw, lh, WHITE)
    cv.rect(lx, ly, lw, lh, INK, 2)
    cv.fill_rect(lx + 2, ly + 2, lw - 4, 28, DARKRED)
    cv.draw_text(lx + 14, ly + 9, "THE ORACLE OF OMAHA  \u2022  1930-2026", 2, WHITE)
    cv.draw_text(lx + 14, ly + 42, "BUFFETT DEAD AT 96", 6, INK)
    lead_sub = ("THE WORLD MOURNS THE GREATEST INVESTOR. BERKSHIRE HATHAWAY "
                "IS A $1.2 TRILLION GIANT WITH OVER $350 BILLION IN CASH.")
    sy = ly + 96
    for ln in cv.wrap(lead_sub, 2, 560)[:4]:
        cv.draw_text(lx + 14, sy, ln, 2, INK)
        sy += 16
    cv.draw_text(lx + 14, ly + 164,
                 '"KINDNESS IS COSTLESS, BUT ALSO PRICELESS." - DAVID SOLOMON, GOLDMAN SACHS',
                 1, GREY)
    # lead visual: rising bars on the right
    vx = lx + 620
    cv.vline(vx - 12, ly + 40, lh - 52, INK, 1)
    vis_buffett(cv, vx, ly + 44, lw - 634, lh - 56)

    # ---- row A
    panel(cv, 24, 324, 481, 184, "BEIJING",
          "KIM IN BEIJING",
          "FIRST STATE VISIT TO CHINA IN 15 YEARS. XI VOWS DEEPER TIES.",
          RED, vis_kim)
    panel(cv, 519, 324, 481, 184, "NEW DELHI",
          "INDIA VOTES 850",
          "LOK SABHA PASSES THE DELIMITATION BILL 363-166. 850 SEATS, "
          "33% FOR WOMEN.",
          BLUE, vis_india)

    # ---- row B
    panel(cv, 24, 520, 481, 184, "KYIV",
          "KYIV UNDER FIRE",
          "RUSSIAN STRIKES KILL 24 ACROSS UKRAINE. GERMAN EMBASSY IN "
          "KYIV HIT.",
          INK, vis_kyiv)
    panel(cv, 519, 520, 481, 184, "ENERGY",
          "OIL TOPS $96",
          "BRENT CLIMBS PAST $96 A BARREL AS HORMUZ SHIPPING FEARS GROW.",
          GOLD, vis_oil)

    # ---- row C: Epstein + In Brief
    panel(cv, 24, 716, 481, 184, "WASHINGTON",
          "EPSTEIN FILES BILL",
          "HOUSE VOTES TO FORCE RELEASE OF EPSTEIN FILES. NOW ON "
          "TRUMP'S DESK.",
          BLUE, vis_epstein)

    bx, by, bw, bh = 519, 716, 481, 184
    cv.fill_rect(bx, by, bw, bh, LIGHT)
    cv.rect(bx, by, bw, bh, INK, 2)
    cv.fill_rect(bx + 2, by + 2, bw - 4, 26, INK)
    cv.draw_text(bx + 12, by + 8, "IN BRIEF", 2, WHITE)
    brief = [
        "50 MIGRANTS DEAD OFF MAURITANIA",
        "MICHAEL CAINE DEAD AT 93",
        "MESSI'S MIAMI OUT OF MLS PLAYOFFS",
        "INDIA GDP GROWS 7.9% IN Q2",
        "WORD OF 2026: 'SLOPAGANDA'",
    ]
    byy = by + 38
    for item in brief:
        cv.draw_text(bx + 12, byy + 3, "\u2022", 2, RED)
        for ln in cv.wrap(item, 2, bw - 40)[:2]:
            cv.draw_text(bx + 30, byy, ln, 2, INK)
            byy += 16
        byy += 6

    # ---- footer ticker + sources
    cv.fill_rect(24, 912, 976, 2, INK)
    cv.draw_text(512, 922,
                 "SENSEX -852 TO 83,630  \u2022  INDIA-NZ TEST DRAWN 0-0  \u2022  "
                 "GUKESH DRAWS GAME 7",
                 2, INK, align="center")
    cv.draw_text(512, 950,
                 "SOURCES: BERKSHIRE HATHAWAY, BBC, REUTERS, WSJ, BARRON'S, THE HINDU",
                 1, GREY, align="center")
    cv.draw_text(512, 968, "THE WORLD TODAY  \u2022  PAGE 1 OF 1  \u2022  PRICELESS, LIKE KINDNESS",
                 1, GREY, align="center")
    return cv


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output-dir", default=os.environ.get(
        "MAKEFUN_OUTPUT_DIR", os.environ.get("OUTPUT_DIR", "/output")))
    args = ap.parse_args()
    png = encode_png(render())
    os.makedirs(args.output_dir, exist_ok=True)
    dst = os.path.join(args.output_dir, "entry.png")
    with open(dst, "wb") as f:
        f.write(png)
    print("wrote %s (%d bytes)" % (dst, len(png)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
