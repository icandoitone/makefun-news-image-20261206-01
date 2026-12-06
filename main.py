#!/usr/bin/env python3
"""news-image-20261206: "The World in One Image" - Sunday 6 December 2026.

Draws a front-page editorial illustration summing up the day's world news
with pure Python standard library only (zlib, struct, os). No network, no
third-party packages. Writes entry.png, deterministically, to
$MAKEFUN_OUTPUT_DIR (default: ./output).

Stories depicted (all reported 5-6 December 2026):
  1. Fort Hood shooter Nidal Hasan executed by firing squad (hero panel)
  2. Militant attack on the Reko Diq gold mine, Pakistan - 8 killed
  3. Expressway tunnel fire in Fujian, China - 26 killed
  4. US F-16 down near the Strait of Hormuz - pilot rescued by drone boat
  5. Trump names UN ambassador Mike Waltz as White House press secretary
Footer strip: John Bolton jailed for six months; Brentford 1-1 Man City;
Isack Hadjar takes his first F1 pole in Abu Dhabi.
"""

import os
import struct
import zlib

# --------------------------------------------------------------------------
# 5x7 bitmap font (A-Z, 0-9, space and common punctuation)
# Each glyph is 7 rows of 5 pixels; "#" is on, "." is off.
# --------------------------------------------------------------------------
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", "01100", "01100"),
    ",": (".....", ".....", ".....", ".....", "01100", "00100", "01000"),
    "-": (".....", ".....", ".....", "01110", ".....", ".....", "....."),
    ":": (".....", "01100", "01100", ".....", "01100", "01100", "....."),
    ";": (".....", "01100", "01100", ".....", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", ".....", ".....", ".....", "....."),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "!": ("00100", "00100", "00100", "00100", "00100", ".....", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", ".....", "00100"),
    "+": (".....", "00100", "00100", "11111", "00100", "00100", "....."),
    "=": (".....", ".....", "11111", ".....", "11111", ".....", "....."),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "*": (".....", "00100", "10101", "01110", "10101", "00100", "....."),
}

# --------------------------------------------------------------------------
# Canvas: an RGB image buffer with simple procedural drawing helpers.
# --------------------------------------------------------------------------
class Canvas:
    def __init__(self, w, h, bg=(245, 239, 224)):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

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

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            for a in range(t):
                for b in range(t):
                    self.set(x + a, y + b, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def fill_circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else -1
            if dx >= 0:
                self.fill_rect(cx - dx, yy, 2 * dx + 1, 1, c)

    def fill_polygon(self, pts, c):
        # Scanline polygon fill.
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    if y1 != y0:
                        xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[k]), y, max(1, int(xs[k + 1]) - int(xs[k])), 1, c)

    def fill_triangle(self, a, b, c_, col):
        self.fill_polygon([a, b, c_], col)

    def text(self, s, x, y, scale, c):
        """Draw text with the 5x7 font; returns the width in pixels."""
        cx = x
        for ch in s:
            g = FONT.get(ch.upper(), FONT["?"])
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, c)
            cx += 6 * scale
        return cx - x - scale if s else 0

    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale if s else 0

    def text_center(self, s, cx, y, scale, c):
        w = self.text_width(s, scale)
        return self.text(s, cx - w // 2, y, scale, c)


# --------------------------------------------------------------------------
# Colours
# --------------------------------------------------------------------------
NAVY = (20, 33, 61)
NAVY_D = (12, 20, 38)
RED = (200, 40, 32)
WHITE = (255, 255, 255)
PAPER = (245, 239, 224)
INK = (24, 24, 24)
GOLD = (212, 160, 40)
ORANGE = (232, 110, 20)
FLAME = (245, 180, 40)
SKY = (140, 190, 220)
SKY_D = (70, 110, 150)
SEA = (30, 90, 140)
SEA_D = (18, 60, 100)
SAND = (205, 175, 120)
SAND_D = (170, 135, 85)
GREY = (90, 90, 90)
GREY_L = (200, 200, 200)
BLACK = (10, 10, 10)
GREEN_D = (40, 90, 60)

W, H = 1024, 1024


def draw_flag(cv, x, y, w, h):
    """Simple US flag: red/white stripes + blue canton with star dots."""
    stripe = max(1, h // 13)
    for i in range(13):
        col = RED if i % 2 == 0 else WHITE
        cv.fill_rect(x, y + i * stripe, w, stripe, col)
    cw, ch = int(w * 0.4), stripe * 7
    cv.fill_rect(x, y, cw, ch, (40, 60, 130))
    for r in range(4):
        for c in range(5):
            cv.fill_circle(x + 8 + c * (cw - 14) // 4,
                           y + 7 + r * (ch - 12) // 3, 2, WHITE)


def panel_frame(cv, x, y, w, h):
    cv.rect(x, y, w, h, INK, 4)


def label_band(cv, x, y, w, h, lines, accent=RED):
    """White caption band at the bottom of a panel; lines = [(text, scale)]."""
    band_h = 8 + sum(7 * s + 6 for s, _ in [(sc, t) for t, sc in lines]) + 8
    cv.fill_rect(x + 4, y + h - 4 - band_h, w - 8, band_h, WHITE)
    cv.fill_rect(x + 4, y + h - 4 - band_h, w - 8, 5, accent)
    ty = y + h - 4 - band_h + 11
    for text, scale in lines:
        cv.text(text, x + 14, ty, scale, INK)
        ty += 7 * scale + 6


def scene_fort_hood(cv, x, y, w, h):
    """Hero panel: dusk sky, US flag, firing-squad silhouettes."""
    # Dusk sky bands.
    bands = [(58, 66, 96), (74, 78, 108), (96, 92, 116), (122, 106, 118),
             (150, 122, 116)]
    bh = (h - 120) // len(bands)
    for i, col in enumerate(bands):
        cv.fill_rect(x, y + i * bh, w, bh + 1, col)
    # Low sun.
    cv.fill_circle(x + w - 120, y + 70, 34, (235, 170, 90))
    cv.fill_circle(x + w - 120, y + 70, 26, (245, 200, 120))
    # Flag on a pole, left.
    pole_x = x + 70
    cv.fill_rect(pole_x, y + 40, 6, h - 170, (60, 50, 40))
    draw_flag(cv, pole_x + 6, y + 44, 190, 104)
    # Ground.
    gy = y + h - 120
    cv.fill_rect(x, gy, w, 120, (38, 34, 30))
    cv.fill_rect(x, gy, w, 6, (70, 62, 52))
    # Three rifleman silhouettes, rifles raised to the shoulder.
    for i, sx in enumerate((w // 2 - 130, w // 2 - 20, w // 2 + 90)):
        bx = x + sx
        cv.fill_circle(bx + 14, gy - 92, 13, BLACK)          # head
        cv.fill_rect(bx + 2, gy - 78, 24, 52, BLACK)         # torso
        cv.fill_rect(bx - 6, gy - 26, 12, 26, BLACK)         # legs L
        cv.fill_rect(bx + 22, gy - 26, 12, 26, BLACK)        # legs R
        cv.line(bx + 8, gy - 66, bx + 66, gy - 84, BLACK, 5)  # rifle
        cv.fill_rect(bx + 58, gy - 88, 16, 6, BLACK)         # barrel tip
    # Muzzle flash star.
    fx, fy = x + w // 2 + 66, gy - 88
    cv.fill_polygon([(fx, fy - 14), (fx + 5, fy - 4), (fx + 15, fy - 2),
                     (fx + 5, fy + 4), (fx + 2, fy + 14), (fx - 4, fy + 5),
                     (fx - 14, fy + 2), (fx - 5, fy - 5)], (255, 220, 80))
    label_band(cv, x, y, w, h, [("FORT HOOD SHOOTER EXECUTED", 3),
                             ("FIRING SQUAD - FIRST IN 65 YEARS", 2)])


def scene_pakistan(cv, x, y, w, h):
    """Reko Diq gold mine, Balochistan: desert, headframe, gold."""
    cv.fill_rect(x, y, w, h, (235, 205, 150))
    cv.fill_circle(x + w - 46, y + 42, 26, (245, 220, 130))  # sun
    # Mountains.
    cv.fill_polygon([(x, y + 110), (x + 90, y + 40), (x + 180, y + 110)],
                    (170, 135, 85))
    cv.fill_polygon([(x + 130, y + 110), (x + 230, y + 30), (x + 320, y + 110)],
                    (150, 115, 70))
    # Mine headframe, standing on the desert floor just above the caption.
    hx, hy = x + 48, y + 148
    cv.line(hx, hy, hx + 34, hy - 78, (60, 45, 30), 6)
    cv.line(hx + 68, hy, hx + 34, hy - 78, (60, 45, 30), 6)
    cv.line(hx + 7, hy - 26, hx + 61, hy - 26, (60, 45, 30), 4)
    cv.line(hx + 14, hy - 50, hx + 54, hy - 50, (60, 45, 30), 4)
    cv.fill_rect(hx + 28, hy - 84, 12, 12, (60, 45, 30))
    # Gold nuggets on the ground.
    for gx, gy, r in ((x + 210, y + 138, 12), (x + 250, y + 146, 9),
                      (x + 185, y + 146, 8)):
        cv.fill_circle(gx, gy, r, GOLD)
        cv.fill_circle(gx - 3, gy - 3, r // 2, (240, 200, 90))
    cv.fill_rect(x, y + 150, w, 12, SAND_D)
    label_band(cv, x, y, w, h, [("PAKISTAN MINE ATTACK", 2),
                             ("8 KILLED IN BALOCHISTAN", 2)], accent=GOLD)


def scene_china_tunnel(cv, x, y, w, h):
    """Expressway tunnel fire in Fujian: black arch, flames, smoke."""
    cv.fill_rect(x, y, w, h, (120, 125, 130))
    # Road.
    cv.fill_rect(x, y + h - 70, w, 70, (60, 60, 62))
    cv.fill_rect(x + w // 2 - 4, y + h - 66, 8, 8, WHITE)
    cv.fill_rect(x + w // 2 - 4, y + h - 44, 8, 8, WHITE)
    # Tunnel mouth: dark arch with a flat top.
    tx, tw = x + 40, w - 80
    cv.fill_polygon([(tx, y + h - 70), (tx, y + 64),
                     (tx + tw // 3, y + 30), (tx + 2 * tw // 3, y + 30),
                     (tx + tw, y + 64), (tx + tw, y + h - 70)], BLACK)
    # Flames inside the arch.
    for fx, fh, col in ((tx + 60, 90, ORANGE), (tx + 110, 120, FLAME),
                        (tx + 160, 80, ORANGE), (tx + 200, 105, FLAME)):
        cv.fill_triangle((fx, y + h - 70), (fx + 26, y + h - 70),
                         (fx + 13, y + h - 70 - fh), col)
        cv.fill_triangle((fx + 8, y + h - 70), (fx + 20, y + h - 70),
                         (fx + 14, y + h - 70 - fh // 2), (255, 240, 120))
    # Smoke.
    for sx, sy, r in ((tx + 90, y + 40, 14), (tx + 150, y + 28, 18),
                      (tx + 210, y + 44, 12)):
        cv.fill_circle(sx, sy, r, (80, 80, 82))
    label_band(cv, x, y, w, h, [("CHINA TUNNEL FIRE", 2),
                             ("26 KILLED IN FUJIAN", 2)], accent=ORANGE)


def scene_hormuz(cv, x, y, w, h):
    """F-16 down over the Strait of Hormuz; drone boat rescues the pilot."""
    cv.fill_rect(x, y, w, h, SKY)
    cv.fill_circle(x + w - 60, y + 46, 24, (250, 230, 140))
    # Clouds.
    for cx, cy in ((x + 60, y + 50), (x + 150, y + 34), (x + 300, y + 60)):
        cv.fill_circle(cx, cy, 16, WHITE)
        cv.fill_circle(cx + 18, cy + 4, 12, WHITE)
    # Sea.
    sy = y + h - 110
    cv.fill_rect(x, sy, w, 110, SEA)
    for wx in range(0, w, 60):
        cv.line(x + wx, sy + 30, x + wx + 34, sy + 30, (120, 190, 230), 3)
        cv.line(x + wx + 20, sy + 70, x + wx + 54, sy + 70, (120, 190, 230), 3)
    # Jet diving, smoke trail.
    cv.line(x + 60, y + 40, x + 210, y + 110, (200, 200, 200), 5)
    cv.fill_polygon([(x + 210, y + 108), (x + 290, y + 128), (x + 240, y + 140),
                     (x + 214, y + 132)], (40, 45, 55))       # fuselage
    cv.fill_polygon([(x + 236, y + 118), (x + 258, y + 96), (x + 268, y + 122)],
                    (40, 45, 55))                             # wing
    cv.fill_polygon([(x + 214, y + 112), (x + 200, y + 96), (x + 222, y + 118)],
                    (40, 45, 55))                             # tail
    cv.fill_circle(x + 292, y + 130, 5, ORANGE)               # flame
    # Drone boat with rescued pilot.
    bx, by = x + w - 170, sy + 44
    cv.fill_polygon([(bx, by), (bx + 110, by), (bx + 96, by + 22),
                     (bx + 14, by + 22)], (240, 240, 240))
    cv.fill_rect(bx + 40, by - 16, 30, 16, (200, 40, 32))
    cv.fill_circle(bx + 55, by - 24, 7, (255, 200, 140))      # pilot head
    cv.fill_rect(bx + 48, by - 18, 14, 14, ORANGE)            # life vest
    cv.line(bx + 20, by + 26, bx + 90, by + 26, WHITE, 3)     # wake
    label_band(cv, x, y, w, h, [("F-16 DOWN IN HORMUZ", 2),
                             ("PILOT RESCUED BY DRONE BOAT", 2)], accent=SEA)


def scene_waltz(cv, x, y, w, h):
    """White House podium: Waltz named press secretary."""
    cv.fill_rect(x, y, w, h, NAVY)
    # Curtain folds.
    for cx in range(x + 10, x + w, 46):
        cv.line(cx, y, cx + 18, y + h - 120, (28, 46, 84), 4)
    # Small flag behind the podium.
    draw_flag(cv, x + w - 150, y + 26, 110, 60)
    # Seal circle.
    cv.fill_circle(x + 90, y + 60, 34, GOLD)
    cv.fill_circle(x + 90, y + 60, 27, WHITE)
    cv.text("WH", x + 90 - 21, y + 60 - 11, 3, NAVY)
    # Podium.
    px = x + w // 2 - 110
    cv.fill_polygon([(px, y + h - 120), (px + 220, y + h - 120),
                     (px + 200, y + h - 60), (px + 20, y + h - 60)],
                    (120, 85, 50))
    cv.fill_rect(px - 8, y + h - 128, 236, 12, (150, 110, 65))
    # Speaker: head, shoulders, microphone.
    cv.fill_circle(x + w // 2, y + h - 190, 22, (235, 200, 170))
    cv.fill_polygon([(x + w // 2 - 52, y + h - 128), (x + w // 2 + 52, y + h - 128),
                     (x + w // 2 + 34, y + h - 168), (x + w // 2 - 34, y + h - 168)],
                    (30, 30, 34))
    cv.fill_rect(x + w // 2 - 26, y + h - 168, 52, 10, WHITE)  # collar
    cv.fill_rect(x + w // 2 - 5, y + h - 168, 10, 26, RED)     # tie
    cv.line(x + w // 2 + 60, y + h - 128, x + w // 2 + 40, y + h - 168, BLACK, 4)
    cv.fill_circle(x + w // 2 + 40, y + h - 172, 8, BLACK)
    label_band(cv, x, y, w, h, [("WALTZ NAMED PRESS SECRETARY", 2),
                             ("TRUMP PICKS UN AMBASSADOR", 2)], accent=NAVY)


def build():
    cv = Canvas(W, H, PAPER)

    # --- Masthead -------------------------------------------------------
    cv.fill_rect(0, 0, W, 92, NAVY)
    cv.fill_rect(0, 92, W, 6, RED)
    cv.text_center("SUNDAY 6 DECEMBER 2026", W // 2, 18, 5, WHITE)
    cv.text_center("THE WORLD IN ONE IMAGE", W // 2, 58, 3, (200, 210, 230))

    # --- Panels ---------------------------------------------------------
    # Hero: Fort Hood (top-left, dominant).
    hx, hy, hw, hh = 24, 112, 640, 448
    scene_fort_hood(cv, hx, hy, hw, hh)
    panel_frame(cv, hx, hy, hw, hh)
    # Pakistan mine (top-right).
    px, py, pw, ph = 680, 112, 320, 218
    scene_pakistan(cv, px, py, pw, ph)
    panel_frame(cv, px, py, pw, ph)
    # China tunnel fire (mid-right).
    cx, cy, cw, ch = 680, 342, 320, 218
    scene_china_tunnel(cv, cx, cy, cw, ch)
    panel_frame(cv, cx, cy, cw, ch)
    # F-16 Hormuz (bottom-left).
    fx, fy, fw, fh = 24, 576, 478, 252
    scene_hormuz(cv, fx, fy, fw, fh)
    panel_frame(cv, fx, fy, fw, fh)
    # Waltz podium (bottom-right).
    wx, wy, ww, wh = 518, 576, 482, 252
    scene_waltz(cv, wx, wy, ww, wh)
    panel_frame(cv, wx, wy, ww, wh)

    # --- Footer strip ---------------------------------------------------
    fy = 844
    cv.fill_rect(0, fy, W, H - fy, NAVY_D)
    cv.fill_rect(0, fy, W, 4, GOLD)
    cv.text("ALSO TODAY", 24, fy + 22, 3, GOLD)
    cv.text("BOLTON JAILED 6 MONTHS", 24, fy + 58, 2, WHITE)
    cv.text("BRENTFORD 1-1 MAN CITY - CHELSEA 3-0 LIVERPOOL", 24, fy + 92, 2, WHITE)
    cv.text("HADJAR TAKES FIRST F1 POLE IN ABU DHABI", 24, fy + 126, 2, WHITE)
    # Right side of the footer: the day, restated.
    cv.text("6 DEC", W - 24 - cv.text_width("6 DEC 2026", 5), fy + 30, 5, WHITE)
    cv.text("2026", W - 24 - cv.text_width("2026", 5), fy + 78, 5, GOLD)
    return cv


def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build())
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)
    print(f"wrote {len(data)} bytes to {os.path.join(out_dir, 'entry.png')}")


if __name__ == "__main__":
    main()
