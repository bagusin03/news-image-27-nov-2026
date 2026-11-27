#!/usr/bin/env python3
"""news-image-20261127: one front-page image summing up Friday 27 November 2026.

Pure Python 3.13 standard library only. No network, no files read, no randomness,
no clock: the same bytes come out of every run. Draws a newspaper front page
("THE WORLD TODAY") with the day's verified stories, all first reported on
27 November 2026 in at least one time zone (overnight Thu/Fri in Asia-Pacific,
i.e. Thu evening in the US/Europe):

  * Drone strike in Kuwait kills two Italians; Iran denies responsibility
    (NYT/BBC/NDTV, 27 Nov)
  * Israel kills 10 people in Gaza; Hamas weighs its response (Reuters, 27 Nov)
  * Gerard Depardieu ordered to stand trial for alleged rape of an actress
    in 2018 (BBC, 27 Nov)
  * World Chess Championship, Geneva: Gukesh-Sindarov Game 3 ends in a
    60-move draw; scores level 1.5-1.5 (Chess.com/ChessBase, 27 Nov)
  * Thanksgiving storm: Macy's parade postponed for the first time, over
    500,000 homes without power (Newstalk ZB morning edition, 27 Nov)

Output: /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png), 1024x1024 PNG.
"""

import binascii
import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 227)
INK = (20, 33, 61)
RED = (193, 39, 45)
BLUE = (29, 111, 184)
SKY = (178, 216, 240)
DUSK = (232, 190, 140)
TEAL = (14, 124, 123)
GOLD = (232, 163, 23)
ORANGE = (232, 106, 23)
FLAME = (245, 158, 11)
GREEN = (46, 125, 50)
GREY = (107, 114, 128)
LIGHTGREY = (210, 208, 198)
WHITE = (255, 255, 255)
BLACK = (12, 12, 12)
SEA = (23, 92, 140)
SEALIGHT = (64, 148, 196)
BROWN = (120, 72, 32)
NIGHT = (16, 24, 64)
STORM = (90, 100, 120)

# ------------------------------------------------------- hand-drawn 5x7 font
FONT = {
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'B': ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    'C': ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    'D': ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    'G': ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    'I': ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    'J': ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    'K': ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    'M': ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'P': ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    'Q': ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    'U': ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    'V': ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    'W': ["10001", "10001", "10001", "10101", "10101", "10101", "01010"],
    'X': ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    'Y': ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    'Z': ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    '0': ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    '1': ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    '2': ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    '3': ["11111", "00010", "00100", "00010", "00001", "10001", "01110"],
    '4': ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    '5': ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    '6': ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    '7': ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    '8': ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    '9': ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    ' ': ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    '.': ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ',': ["00000", "00000", "00000", "00000", "01100", "00100", "01000"],
    ':': ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    '-': ["00000", "00000", "00000", "01110", "00000", "00000", "00000"],
    '!': ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    '?': ["01110", "10001", "00001", "00110", "00100", "00000", "00100"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    '(': ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ')': ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    '&': ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    '/': ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    '%': ["11001", "11010", "00010", "00100", "01000", "01011", "10011"],
    '$': ["00100", "01111", "10100", "01110", "00101", "11110", "00100"],
    '+': ["00000", "00100", "00100", "01110", "00100", "00100", "00000"],
    '=': ["00000", "00000", "11111", "00000", "11111", "00000", "00000"],
    '*': ["00000", "10101", "01110", "11111", "01110", "10101", "00000"],
    '"': ["01010", "01010", "00000", "00000", "00000", "00000", "00000"],
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def wrap_text(s, max_w, scale):
    """Greedy word wrap; returns list of lines fitting max_w pixels."""
    lines = []
    for raw in s.split("\n"):
        words = raw.split(" ")
        cur = ""
        for wd in words:
            trial = wd if not cur else cur + " " + wd
            if text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
    return lines

# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 3)
        r, g, b = bg
        for i in range(0, len(self.buf), 3):
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = r, g, b

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                j = base + (xx - x0) * 3
                self.buf[j], self.buf[j + 1], self.buf[j + 2] = c

    def border(self, x, y, w, h, c, t=3):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, wd=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        r = max(1, wd // 2)
        while True:
            self.circle(x, y, r, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for dy in range(-ry, ry + 1):
            dx = int(rx * math.sqrt(max(0.0, 1.0 - (dy * dy) / float(ry * ry))))
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def poly(self, pts, c):
        """Filled polygon via scanline."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if y0 == y1:
                    continue
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.rect(int(math.ceil(xs[k])), y,
                          int(math.floor(xs[k + 1])) - int(math.ceil(xs[k])) + 1, 1, c)

    def text(self, x, y, s, c, scale=2):
        cx = x
        for ch in s.upper():
            g = FONT.get(ch, FONT[' '])
            for row in range(7):
                for col in range(5):
                    if g[row][col] == '1':
                        self.rect(cx + col * scale, y + row * scale, scale, scale, c)
            cx += 6 * scale
        return cx

    def text_center(self, cx, y, s, c, scale=2):
        self.text(cx - text_width(s, scale) // 2, y, s, c, scale)

    def para(self, x, y, s, c, max_w, scale=2, leading=None):
        lh = leading if leading is not None else 9 * scale
        for line in wrap_text(s, max_w, scale):
            self.text(x, y, line, c, scale)
            y += lh
        return y


def panel(cv, x, y, w, h, tag, tag_color=RED):
    cv.rect(x, y, w, h, WHITE)
    cv.border(x, y, w, h, INK, 3)
    cv.rect(x, y, w, 26, INK)
    cv.text(x + 10, y + 5, tag, WHITE, 2)

# ------------------------------------------------------------------- scenes
def draw_kuwait_scene(cv, x, y, w, h):
    """Night sky over Kuwait City: towers, a drone, an explosion burst."""
    cv.rect(x, y, w, h, NIGHT)
    for sx, sy in ((x + 30, y + 16), (x + 90, y + 30), (x + 220, y + 14),
                   (x + 300, y + 26), (x + 420, y + 18), (x + 520, y + 28)):
        cv.circle(sx, sy, 2, WHITE)
    cv.circle(x + w - 40, y + 20, 14, (240, 230, 190))
    # towers, lit windows
    for tx, th, tw in ((x + 20, 64, 34), (x + 70, 84, 30), (x + 120, 56, 40),
                       (x + 380, 72, 34), (x + 430, 58, 30), (x + 480, 80, 36)):
        cv.rect(tx, y + h - th, tw, th, (40, 48, 90))
        for wy in range(y + h - th + 8, y + h - 8, 12):
            for wx in range(tx + 6, tx + tw - 6, 12):
                cv.rect(wx, wy, 5, 6, GOLD)
    # drone, centre sky
    dx, dy = x + w // 2, y + 34
    cv.rect(dx - 34, dy, 68, 6, WHITE)
    cv.circle(dx - 34, dy + 3, 8, WHITE)
    cv.circle(dx + 34, dy + 3, 8, WHITE)
    cv.rect(dx - 8, dy + 6, 16, 10, RED)
    cv.circle(dx, dy + 20, 3, RED)
    # explosion burst over the towers, right
    ex, ey = x + 330, y + 52
    for ang in range(0, 360, 30):
        rad = math.radians(ang)
        cv.line(ex, ey, int(ex + 22 * math.cos(rad)), int(ey + 22 * math.sin(rad)),
                ORANGE, 5)
    cv.circle(ex, ey, 13, FLAME)
    cv.circle(ex, ey, 6, WHITE)
    cv.circle(ex - 22, ey - 16, 10, GREY)
    cv.circle(ex + 8, ey - 22, 12, GREY)
    cv.circle(ex + 24, ey - 10, 8, GREY)


def draw_gaza_scene(cv, x, y, w, h):
    """Dusk skyline in Gaza: damaged blocks, smoke columns, red sun."""
    cv.rect(x, y, w, h, DUSK)
    cv.circle(x + w - 44, y + 20, 15, RED)
    # broken skyline
    for bx, bh, bw in ((x + 10, 44, 44), (x + 60, 60, 36), (x + 102, 38, 40),
                       (x + 220, 52, 40), (x + 266, 66, 38), (x + 310, 46, 44)):
        cv.rect(bx, y + h - bh, bw, bh, (70, 60, 70))
        cv.poly([(bx, y + h - bh), (bx + bw // 2, y + h - bh - 10),
                 (bx + bw, y + h - bh)], (70, 60, 70))
    # smoke columns
    for sx, sy, sr in ((x + 80, y + 14, 11), (x + 96, y + 26, 9),
                       (x + 290, y + 18, 12), (x + 308, y + 30, 9)):
        cv.circle(sx, sy, sr, GREY)
    # rubble at the base
    cv.poly([(x + 150, y + h), (x + 180, y + h - 22), (x + 210, y + h)], GREY)
    cv.poly([(x + 200, y + h), (x + 230, y + h - 16), (x + 258, y + h)], LIGHTGREY)


def draw_chess_scene(cv, x, y, w, h):
    """Chess board mid-game: 8x8 squares, kings, a clock showing 6 seconds."""
    cv.rect(x, y, w, h, (232, 214, 180))
    bx, by, s = x + 14, y + 4, 9
    for r in range(8):
        for c in range(8):
            col = WHITE if (r + c) % 2 == 0 else INK
            cv.rect(bx + c * s, by + r * s, s, s, col)
    # white king, black king, pawns between
    cv.circle(bx + 4 * s + 4, by + 7 * s + 4, 4, GOLD)
    cv.circle(bx + 4 * s + 4, by + 0 * s + 4, 4, RED)
    cv.circle(bx + 3 * s + 4, by + 6 * s + 4, 3, GOLD)
    cv.circle(bx + 5 * s + 4, by + 1 * s + 4, 3, RED)
    cv.circle(bx + 2 * s + 4, by + 3 * s + 4, 3, GOLD)
    cv.circle(bx + 5 * s + 4, by + 4 * s + 4, 3, RED)
    # clock, right of the board
    cx = x + w - 78
    cv.rect(cx, y + 14, 64, 44, WHITE)
    cv.border(cx, y + 14, 64, 44, INK, 3)
    cv.text(cx + 8, y + 24, "0:06", RED, 2)
    cv.text(cx + 6, y + 44, "SEC", INK, 1)


def draw_court_scene(cv, x, y, w, h):
    """Courthouse facade with columns, scales of justice and a gavel."""
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + w - 40, y + 18, 15, GOLD)
    cv.poly([(x + 20, y + 46), (x + w // 2, y + 8), (x + w - 20, y + 46)], INK)
    cv.rect(x + 20, y + 46, w - 40, 8, INK)
    for cx in range(x + 44, x + w - 40, 52):
        cv.rect(cx, y + 54, 16, h - 54, WHITE)
        cv.rect(cx, y + 54, 16, 5, INK)
        cv.rect(cx, y + h - 8, 16, 5, INK)
    cv.rect(x, y + h - 6, w, 6, INK)
    # scales of justice, left
    sx, sy = x + 52, y + h - 52
    cv.line(sx, sy - 26, sx, sy + 12, GOLD, 4)
    cv.line(sx - 22, sy - 26, sx + 22, sy - 26, GOLD, 4)
    cv.line(sx - 22, sy - 26, sx - 28, sy - 6, GOLD, 3)
    cv.line(sx + 22, sy - 26, sx + 28, sy - 6, GOLD, 3)
    cv.ellipse(sx - 28, sy - 4, 12, 4, GOLD)
    cv.ellipse(sx + 28, sy - 4, 12, 4, GOLD)
    # gavel, right
    gx, gy = x + w - 92, y + h - 34
    cv.rect(gx, gy, 34, 14, BROWN)
    cv.rect(gx - 8, gy - 4, 50, 5, BROWN)
    cv.line(gx + 42, gy + 4, gx + 66, gy - 14, BROWN, 5)


def draw_storm_scene(cv, x, y, w, h):
    """Thanksgiving storm over New York: grey clouds, rain, a parade balloon."""
    cv.rect(x, y, w, h, STORM)
    # storm clouds
    for cx, cy, cr in ((x + 60, y + 22, 26), (x + 110, y + 14, 30),
                       (x + 330, y + 20, 28), (x + 380, y + 12, 24)):
        cv.circle(cx, cy, cr, GREY)
        cv.circle(cx + 24, cy + 6, cr - 6, GREY)
    # lightning bolt
    cv.poly([(x + 200, y + 10), (x + 214, y + 10), (x + 202, y + 34),
             (x + 216, y + 34), (x + 196, y + 62), (x + 204, y + 36),
             (x + 192, y + 36)], GOLD)
    # rain streaks
    for rx in range(x + 20, x + w - 10, 26):
        cv.line(rx, y + 60, rx - 6, y + 78, SEALIGHT, 2)
    # parade balloon, grounded: big round balloon with a face
    bx, by = x + w // 2, y + h - 58
    cv.ellipse(bx, by, 52, 38, RED)
    cv.circle(bx - 18, by - 8, 5, WHITE)
    cv.circle(bx + 18, by - 8, 5, WHITE)
    cv.circle(bx - 18, by - 8, 2, INK)
    cv.circle(bx + 18, by - 8, 2, INK)
    cv.ellipse(bx, by + 12, 16, 6, INK)
    # ropes to the ground
    cv.line(bx - 40, by + 24, bx - 52, y + h - 4, WHITE, 2)
    cv.line(bx + 40, by + 24, bx + 52, y + h - 4, WHITE, 2)
    # street, bottom
    cv.rect(x, y + h - 10, w, 10, INK)


# ------------------------------------------------------------------- layout
def build():
    cv = Canvas(W, H, PAPER)
    # masthead
    cv.rect(0, 0, W, 8, RED)
    cv.text_center(W // 2, 18, "THE WORLD TODAY", INK, 6)
    cv.rect(12, 88, W - 24, 3, INK)
    cv.rect(12, 96, W - 24, 36, RED)
    cv.text_center(W // 2, 104, "FRIDAY 27 NOVEMBER 2026", WHITE, 3)
    cv.text_center(W // 2, 136, "THE DAY'S WORLD NEWS - IN ONE PICTURE", INK, 1)

    # ---- row 1: lead Kuwait + Gaza + Chess
    panel(cv, 12, 156, 600, 366, "STRIKE - KUWAIT")
    draw_kuwait_scene(cv, 15, 185, 594, 110)
    cv.rect(36, 302, 552, 66, RED)
    cv.text(52, 314, "DRONE KILLS 2", WHITE, 4)
    cv.text(52, 346, "ITALIANS IN KUWAIT", WHITE, 2)
    cv.text(36, 378, "IRAN DENIES", INK, 3)
    cv.text(36, 406, "THE ATTACK", INK, 3)
    cv.para(36, 442, "Two Italian workers are killed in a drone strike in Kuwait; Tehran denies responsibility.",
            INK, 552, 2)

    panel(cv, 624, 156, 388, 182, "WAR - GAZA")
    draw_gaza_scene(cv, 627, 185, 382, 80)
    cv.text(636, 270, "ISRAEL KILLS 10", INK, 3)
    cv.text(636, 298, "IN GAZA", INK, 3)
    cv.para(636, 326, "Hamas weighs its response to the strike.", INK, 364, 1)

    panel(cv, 624, 350, 388, 172, "SPORT - GENEVA")
    draw_chess_scene(cv, 627, 379, 382, 80)
    cv.text(636, 464, "GAME 3: DRAW", INK, 3)
    cv.text(636, 492, "60 MOVES, 1.5-1.5", INK, 2)
    cv.text(636, 510, "Gukesh holds Sindarov in Geneva.", INK, 1)

    # ---- row 2: Depardieu + storm, two wide panels
    panel(cv, 12, 534, 494, 266, "COURT - PARIS")
    draw_court_scene(cv, 15, 563, 488, 110)
    cv.text(24, 680, "DEPARDIEU TO", INK, 3)
    cv.text(24, 708, "STAND TRIAL", INK, 3)
    cv.para(24, 742, "French court orders trial over alleged rape of an actress in 2018.",
            INK, 470, 2)

    panel(cv, 518, 534, 494, 266, "WEATHER - NEW YORK")
    draw_storm_scene(cv, 521, 563, 488, 110)
    cv.text(530, 680, "STORM HALTS", INK, 3)
    cv.text(530, 708, "THE PARADE", INK, 3)
    cv.para(530, 742, "Macy's Thanksgiving parade postponed; 500,000 homes lose power.",
            INK, 470, 2)

    # ---- row 3: also today strip
    panel(cv, 12, 812, 1000, 150, "ALSO TODAY")
    cv.text(24, 852, "EU LEADERS SPLIT OVER BUDGET AND $49BN UKRAINE LOAN", INK, 2)
    cv.text(24, 878, "TRUMP SEEKS PROBE INTO 'FAKE' US GDP AFTER 4.3% REVISION", INK, 2)
    cv.text(24, 904, "EBOLA IN CONGO PASSES 12,000 CASES; AID WORKERS LEAVE", INK, 2)
    cv.text(24, 930, "NEPAL DECLARES 4,000 LANDSLIDE MISSING VICTIMS DEAD", INK, 2)

    # footer
    cv.rect(12, 974, W - 24, 3, INK)
    cv.text_center(W // 2, 986, "KUWAIT - GAZA - PARIS - GENEVA - NEW YORK", INK, 2)
    return cv


# ---------------------------------------------------------------- PNG writer
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw.extend(cv.buf[y * cv.w * 3:(y + 1) * cv.w * 3])
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = encode_png(build())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print(f"wrote {path}: {len(data)} bytes, {W}x{H}")


if __name__ == "__main__":
    main()
