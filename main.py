#!/usr/bin/env python3
"""THE MOONLIGHT SHOP, No. 8 - a shopfront drawn with the standard library only.

The building itself is a giant golden crescent moon cradling a warm shop
that sells bottled moonlight: glowing jars fill the arched window, the
sign names the shop, and the number 8 sits on the arched door.
Writes a 600x800 portrait PNG to /output/entry.png (or argv[1]).
"""
import math
import os
import random
import struct
import sys
import zlib

W, H = 600, 800

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def set(self, x, y, color, alpha=1.0):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            if alpha >= 1.0:
                self.px[i], self.px[i + 1], self.px[i + 2] = color
            elif alpha > 0.0:
                a = alpha
                self.px[i] = int(self.px[i] * (1 - a) + color[0] * a)
                self.px[i + 1] = int(self.px[i + 1] * (1 - a) + color[1] * a)
                self.px[i + 2] = int(self.px[i + 2] * (1 - a) + color[2] * a)

    def rect(self, x, y, w, h, color, alpha=1.0):
        for yy in range(max(0, y), min(self.h, y + h)):
            for xx in range(max(0, x), min(self.w, x + w)):
                self.set(xx, yy, color, alpha)

    def vgrad(self, x, y, w, h, top, bottom):
        for yy in range(y, y + h):
            t = (yy - y) / max(1, h - 1)
            c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
            self.rect(x, yy, w, 1, c)

    def ellipse(self, cx, cy, rx, ry, color, alpha=1.0):
        for yy in range(int(cy - ry), int(cy + ry) + 1):
            t = (yy - cy) / ry if ry else 0
            if abs(t) > 1:
                continue
            half = rx * math.sqrt(1 - t * t)
            for xx in range(int(cx - half), int(cx + half) + 1):
                self.set(xx, yy, color, alpha)

    def circle(self, cx, cy, r, color, alpha=1.0):
        self.ellipse(cx, cy, r, r, color, alpha)

    def ring(self, cx, cy, r, thick, color, alpha=1.0):
        for yy in range(int(cy - r - thick), int(cy + r + thick) + 1):
            for xx in range(int(cx - r - thick), int(cx + r + thick) + 1):
                d = math.hypot(xx - cx, yy - cy)
                if r - thick / 2 <= d <= r + thick / 2:
                    self.set(xx, yy, color, alpha)

    def polygon(self, pts, color, alpha=1.0):
        ys = [p[1] for p in pts]
        for yy in range(max(0, int(min(ys))), min(self.h, int(max(ys)) + 1)):
            nodes = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yy < y2) or (y2 <= yy < y1):
                    nodes.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                for xx in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                    self.set(xx, yy, color, alpha)

    def line(self, x1, y1, x2, y2, thick, color, alpha=1.0):
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1)) + 1)
        r = thick / 2
        for i in range(steps + 1):
            t = i / steps
            self.ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, r, color, alpha)

    def polyline(self, pts, thick, color, alpha=1.0):
        for i in range(len(pts) - 1):
            self.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
                      thick, color, alpha)

    def rounded_rect(self, x, y, w, h, r, color, alpha=1.0):
        self.rect(x + r, y, w - 2 * r, h, color, alpha)
        self.rect(x, y + r, w, h - 2 * r, color, alpha)
        for cx, cy in ((x + r, y + r), (x + w - r - 1, y + r),
                       (x + r, y + h - r - 1), (x + w - r - 1, y + h - r - 1)):
            self.circle(cx, cy, r, color, alpha)

    def arch(self, x, y, w, h, color, alpha=1.0):
        """Rectangle with a semicircular top; (x, y) is the top-left."""
        r = w / 2
        self.ellipse(x + r, y + r, r, r, color, alpha)
        self.rect(x, int(y + r), w, int(h - r), color, alpha)

    def crescent(self, cx, cy, r, cut_dx, cut_dy, cut_r, color, alpha=1.0):
        for yy in range(int(cy - r), int(cy + r) + 1):
            for xx in range(int(cx - r), int(cx + r) + 1):
                if (math.hypot(xx - cx, yy - cy) <= r and
                        math.hypot(xx - (cx + cut_dx), yy - (cy + cut_dy)) > cut_r):
                    self.set(xx, yy, color, alpha)

    def glow(self, cx, cy, r, color, strength=0.35):
        steps = 42
        for i in range(steps, 0, -1):
            self.circle(cx, cy, r * i / steps, color, strength / steps * 1.6)

    def save_png(self, path):
        raw = bytearray()
        stride = self.w * 3
        for yy in range(self.h):
            raw.append(0)
            raw += self.px[yy * stride:(yy + 1) * stride]

        def chunk(tag, data):
            c = struct.pack(">I", len(data)) + tag + data
            return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
               + chunk(b"IEND", b""))
        with open(path, "wb") as f:
            f.write(png)
        return len(png)

# ---------------------------------------------------------------- font
# Hand-defined 5x7 bitmap glyphs, '#' = ink.
FONT = {
    'A': [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    'B': ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    'C': [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    'D': ["###..", "#..#.", "#...#", "#...#", "#...#", "#..#.", "###.."],
    'E': ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    'F': ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    'G': [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    'H': ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    'I': [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    'J': ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    'K': ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    'L': ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    'M': ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    'N': ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    'O': [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    'P': ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    'Q': [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    'R': ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    'S': [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    'T': ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    'U': ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    'V': ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    'W': ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    'X': ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    'Y': ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    'Z': ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    '0': [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    '1': ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    '2': [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    '3': ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    '4': ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    '5': ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    '6': [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    '7': ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    '8': [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    '9': [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    ' ': ["....."] * 7,
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    '&': [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    '.': [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    '-': [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    '!': ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
}

def text_width(s, sx, spacing):
    return len(s) * (5 * sx + spacing) - spacing if s else 0

def draw_text(cv, s, cx, y, sx, sy, color, spacing=None, shadow=None):
    """Draw text centred horizontally on cx, top at y. Rounded ink blocks."""
    if spacing is None:
        spacing = sx + 1
    x = int(cx - text_width(s, sx, spacing) / 2)
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[' '])
        for row, line in enumerate(glyph):
            for col, bit in enumerate(line):
                if bit == '#':
                    bx, by = x + col * sx, y + row * sy
                    if shadow:
                        cv.rect(bx + 2, by + 3, sx + 1, sy + 1, shadow)
                    cv.rect(bx, by, sx + 1, sy + 1, color)
        x += 5 * sx + spacing

# ---------------------------------------------------------------- palette
INK = (38, 26, 64)          # deep plum outline
SKY_TOP = (16, 18, 58)
SKY_MID = (52, 36, 104)
SKY_LOW = (24, 74, 96)
MOON = (250, 199, 84)
MOON_DARK = (224, 150, 46)
MOON_PALE = (255, 230, 150)
WALL = (26, 96, 104)        # deep teal facade
WALL_DARK = (18, 70, 80)
CREAM = (255, 240, 205)
SIGN_BG = (44, 24, 78)
SIGN_GOLD = (255, 214, 110)
AWNING_A = (224, 84, 96)    # coral
AWNING_B = (255, 240, 205)
DOOR = (150, 52, 84)        # raspberry door
WINDOW_GLOW = (255, 196, 96)
PAVEMENT = (74, 72, 104)
PAVEMENT_DARK = (54, 52, 82)

def star(cv, cx, cy, r, color, alpha=1.0):
    cv.polygon([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
                (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
                (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
                (cx - r * 0.28, cy - r * 0.28)], color, alpha)

def jar(cv, cx, base_y, w, h, liquid, glow_color):
    """A corked bottle/jar of light standing with its base at base_y."""
    x = int(cx - w / 2)
    neck_w = max(6, w // 3)
    # halo
    cv.glow(cx, base_y - h / 2, w * 1.15, glow_color, 0.30)
    # body
    cv.rounded_rect(x, base_y - h, w, h, 7, (255, 248, 225))
    cv.rounded_rect(x + 3, base_y - h + 8, w - 6, h - 11, 5, liquid)
    # neck + cork
    cv.rect(int(cx - neck_w / 2), base_y - h - 9, neck_w, 11, (255, 248, 225))
    cv.rounded_rect(int(cx - neck_w / 2) - 2, base_y - h - 16, neck_w + 4, 9, 3,
                    (176, 116, 64))
    # little crescent on the glass
    cv.crescent(cx, base_y - h / 2 + 2, min(9, w // 3), 4, -3,
                min(7, w // 3 - 1), (255, 250, 220))
    # highlight
    cv.line(x + 6, base_y - h + 12, x + 6, base_y - 12, 3, (255, 255, 255), 0.55)
    # outline hints
    cv.line(x + 1, base_y - 2, x + w - 1, base_y - 2, 3, INK, 0.35)

def lantern(cv, cx, top_y, color):
    cv.line(cx, top_y, cx, top_y + 16, 3, INK)
    cv.glow(cx, top_y + 34, 34, color, 0.4)
    cv.polygon([(cx - 13, top_y + 18), (cx + 13, top_y + 18), (cx + 9, top_y + 48),
                (cx - 9, top_y + 48)], color)
    cv.polygon([(cx - 13, top_y + 18), (cx + 13, top_y + 18), (cx, top_y + 10)],
               INK)
    cv.circle(cx, top_y + 33, 6, (255, 252, 230))
    cv.line(cx - 9, top_y + 48, cx + 9, top_y + 48, 4, INK)

def cat(cv, cx, base_y, color):
    """Simple sitting-cat silhouette."""
    cv.ellipse(cx, base_y - 16, 17, 18, color)          # body
    cv.circle(cx - 2, base_y - 42, 13, color)           # head
    cv.polygon([(cx - 14, base_y - 48), (cx - 12, base_y - 62),
                (cx - 4, base_y - 52)], color)          # ear
    cv.polygon([(cx + 2, base_y - 52), (cx + 9, base_y - 62),
                (cx + 11, base_y - 47)], color)        # ear
    # curled tail
    pts = [(cx + 14, base_y - 6), (cx + 30, base_y - 4), (cx + 38, base_y - 14),
           (cx + 36, base_y - 28)]
    cv.polyline(pts, 7, color)
    cv.ellipse(cx, base_y - 2, 20, 5, color)            # haunch/base

def draw():
    cv = Canvas(W, H)
    rng = random.Random(8)

    # ---- night sky -------------------------------------------------
    cv.vgrad(0, 0, W, 470, SKY_TOP, SKY_MID)
    cv.vgrad(0, 470, W, 210, SKY_MID, SKY_LOW)
    for _ in range(150):
        x, y = rng.uniform(6, W - 6), rng.uniform(6, 430)
        r = rng.choice([1.2, 1.6, 2.0, 2.6])
        cv.circle(x, y, r, (255, 250, 220), rng.uniform(0.35, 0.95))
    for (x, y, r) in [(70, 70, 11), (520, 60, 13), (555, 170, 9),
                      (45, 215, 8), (480, 250, 8), (120, 40, 8)]:
        cv.glow(x, y, r * 2.2, (255, 240, 180), 0.25)
        star(cv, x, y, r, (255, 246, 205))

    # ---- the giant crescent moon that IS the building --------------
    cv.glow(215, 300, 265, (255, 205, 90), 0.30)
    cv.crescent(228, 292, 212, 84, -52, 182, INK)          # outline pass
    cv.crescent(228, 292, 205, 84, -52, 178, MOON)
    cv.crescent(222, 286, 198, 84, -52, 178, MOON_PALE, 0.55)
    # craters on the crescent's belly
    for (x, y, r) in [(88, 330, 17), (112, 408, 13), (72, 250, 11),
                      (140, 470, 10), (96, 160, 9)]:
        cv.circle(x, y, r, MOON_DARK, 0.45)
        cv.circle(x - 3, y - 3, r * 0.7, MOON_PALE, 0.35)
    star(cv, 300, 96, 15, (255, 246, 205))
    cv.glow(300, 96, 34, (255, 240, 180), 0.3)

    # ---- facade ------------------------------------------------------
    # main wall block tucked into the crescent's curve
    cv.rounded_rect(122, 352, 392, 330, 16, INK)
    cv.rounded_rect(128, 358, 380, 324, 14, WALL)
    # subtle wall shading + brick hints
    cv.vgrad(128, 358, 380, 324, WALL, WALL_DARK)
    for row in range(6):
        y = 392 + row * 48
        cv.line(140, y, 496, y, 2, (255, 255, 255), 0.05)
    # plinth
    cv.rect(122, 656, 392, 26, INK)
    cv.rect(128, 656, 380, 20, (96, 52, 92))

    # ---- sign board --------------------------------------------------
    cv.rounded_rect(72, 292, 456, 92, 18, INK)
    cv.rounded_rect(78, 298, 444, 80, 15, SIGN_BG)
    cv.rounded_rect(86, 306, 428, 64, 12, SIGN_GOLD)
    cv.rounded_rect(90, 310, 420, 56, 10, SIGN_BG)
    draw_text(cv, "THE MOONLIGHT SHOP", 300, 318, 4, 6, SIGN_GOLD,
              spacing=3, shadow=(20, 10, 44))
    # crescent finial crowning the sign
    cv.line(300, 294, 300, 272, 5, INK)
    cv.crescent(300, 252, 23, 10, -6, 19, INK)
    cv.crescent(300, 252, 20, 10, -6, 17, MOON)
    star(cv, 318, 238, 8, (255, 246, 205))

    # ---- awning --------------------------------------------------------
    awn_x, awn_y, awn_w = 112, 392, 412
    stripes = 12
    sw = awn_w / stripes
    for i in range(stripes):
        col = AWNING_A if i % 2 == 0 else AWNING_B
        x0 = awn_x + i * sw
        cv.polygon([(x0, awn_y), (x0 + sw, awn_y),
                    (x0 + sw - 4, awn_y + 40), (x0 + 4, awn_y + 40)], col)
        cv.circle(x0 + sw / 2, awn_y + 40, sw / 2 - 2, col)   # scallop
    cv.line(awn_x, awn_y, awn_x + awn_w, awn_y, 5, INK)
    for i in range(stripes + 1):
        x0 = awn_x + i * sw
        cv.line(x0, awn_y + 2, x0 + (4 if i else 0), awn_y + 38, 2, INK, 0.25)

    # ---- big arched window full of bottled moonlight -----------------
    win_x, win_y, win_w, win_h = 146, 448, 216, 196
    cv.arch(win_x - 7, win_y - 7, win_w + 14, win_h + 14, INK)
    cv.arch(win_x, win_y, win_w, win_h, (255, 226, 160))
    # warm interior gradient (clipped roughly by re-drawing the arch frame)
    for yy in range(win_y, win_y + win_h):
        t = (yy - win_y) / win_h
        c = tuple(int((255, 232, 170)[i] + ((255, 176, 92)[i] - (255, 232, 170)[i]) * t)
                  for i in range(3))
        if yy < win_y + win_w / 2:
            dy = (yy - (win_y + win_w / 2)) / (win_w / 2)
            half = (win_w / 2) * math.sqrt(max(0.0, 1 - dy * dy))
            cv.rect(int(win_x + win_w / 2 - half), yy, int(2 * half), 1, c)
        else:
            cv.rect(win_x, yy, win_w, 1, c)
    # shelves of glowing jars
    shelf_rows = [
        (win_y + 78, [(178, 34, 52, (255, 176, 64)), (224, 30, 46, (64, 200, 190)),
                      (268, 36, 56, (244, 114, 150)), (318, 30, 46, (150, 130, 255))]),
        (win_y + 140, [(182, 32, 50, (110, 220, 160)), (230, 36, 58, (255, 150, 80)),
                       (280, 30, 46, (90, 170, 255)), (324, 32, 52, (255, 205, 80))]),
        (win_y + 192, [(196, 38, 60, (255, 190, 70)), (254, 34, 54, (70, 205, 200)),
                       (312, 38, 62, (240, 120, 170))]),
    ]
    for shelf_y, jars in shelf_rows:
        for (cx, w, h, col) in jars:
            jar(cv, cx, shelf_y, w, h, col, col)
        cv.rect(win_x + 8, shelf_y, win_w - 16, 7, (120, 72, 48))
        cv.rect(win_x + 8, shelf_y, win_w - 16, 3, (170, 110, 70))
    # window frame mullions over the glass
    cv.line(win_x + win_w / 2, win_y + 6, win_x + win_w / 2, win_y + win_h, 7, INK)
    cv.line(win_x, win_y + 108, win_x + win_w, win_y + 108, 6, INK)
    # glass shine
    cv.polygon([(win_x + 26, win_y + win_h - 8), (win_x + 78, win_y + 30),
                (win_x + 108, win_y + 30), (win_x + 56, win_y + win_h - 8)],
               (255, 255, 255), 0.14)

    # ---- arched door with the number 8 -------------------------------
    door_x, door_y, door_w, door_h = 396, 446, 96, 222
    cv.arch(door_x - 7, door_y - 7, door_w + 14, door_h + 14, INK)
    cv.arch(door_x, door_y, door_w, door_h, DOOR)
    cv.arch(door_x + 12, door_y + 62, door_w - 24, door_h - 84, (126, 40, 70))
    # round window in the door, glowing
    cv.circle(door_x + door_w / 2, door_y + 52, 27, INK)
    cv.circle(door_x + door_w / 2, door_y + 52, 22, WINDOW_GLOW)
    cv.crescent(door_x + door_w / 2, door_y + 52, 13, 5, -3, 11, (255, 250, 220))
    cv.line(door_x + door_w / 2, door_y + 30, door_x + door_w / 2, door_y + 74, 4, INK)
    cv.line(door_x + door_w / 2 - 22, door_y + 52, door_x + door_w / 2 + 22,
            door_y + 52, 4, INK)
    # knob
    cv.circle(door_x + door_w - 16, door_y + 128, 7, SIGN_GOLD)
    cv.circle(door_x + door_w - 18, door_y + 126, 2.5, (255, 255, 255))
    # number plaque beside the door, big and clear
    px, py = 384, 470
    cv.glow(px, py, 40, (255, 220, 140), 0.35)
    cv.circle(px, py, 30, INK)
    cv.circle(px, py, 26, CREAM)
    cv.ring(px, py, 26, 4, SIGN_GOLD)
    draw_text(cv, "8", px, py - 21, 6, 6, INK, spacing=0)
    # step
    cv.rounded_rect(door_x - 12, door_y + door_h + 4, door_w + 24, 14, 5,
                    (96, 92, 128))

    # ---- hanging lanterns + string of star lights ---------------------
    lantern(cv, 128, 428, (255, 170, 80))
    lantern(cv, 508, 428, (110, 220, 200))
    # hanging bottle sign on a bracket off the sign board's right end:
    # one glowing bottle of moonlight, readable from down the street
    cv.line(516, 306, 562, 306, 6, INK)
    cv.line(516, 330, 562, 306, 4, INK)
    cv.circle(562, 306, 5, SIGN_GOLD)
    cv.line(562, 306, 562, 330, 3, INK)
    jar(cv, 562, 402, 46, 58, (255, 190, 70), (255, 205, 90))

    # ---- pavement ------------------------------------------------------
    cv.rect(0, 678, W, H - 678, PAVEMENT)
    cv.vgrad(0, 678, W, H - 678, (88, 84, 120), PAVEMENT_DARK)
    cv.rect(0, 678, W, 6, (150, 144, 180))
    # warm light spilling from window and door, layered for a soft edge
    for i in range(5):
        spread = i * 16
        cv.polygon([(150 - spread, 680), (360 + spread, 680),
                    (420 + spread, 792), (80 - spread, 792)],
                   (255, 190, 90), 0.045)
        cv.polygon([(400 - spread, 680), (490 + spread, 680),
                    (540 + spread, 780), (380 - spread, 780)],
                   (255, 170, 110), 0.035)
    # cobblestones
    for row in range(4):
        y = 700 + row * 26
        offset = 26 if row % 2 else 0
        for col_i in range(12):
            x = col_i * 54 + offset - 10
            cv.ellipse(x + 24, y, 24, 10, (255, 255, 255), 0.045)
            cv.ring(x + 24, y, 10, 2, INK, 0.07)
    # puddle reflecting the moon
    cv.ellipse(225, 758, 74, 15, (70, 110, 170), 0.75)
    cv.ellipse(225, 758, 74, 15, (160, 200, 255), 0.25)
    cv.crescent(225, 758, 13, 6, -2, 11, MOON_PALE, 0.9)
    for (x, y) in [(179, 754), (271, 762), (203, 766)]:
        star(cv, x, y, 5, (255, 246, 205), 0.8)

    # cat on the pavement, watching the jars
    cat(cv, 548, 726, (30, 24, 58))
    cv.circle(540, 686, 2.4, (255, 220, 130))   # eyes catching the light
    cv.circle(549, 686, 2.4, (255, 220, 130))

    # crate of bottled moonlight on the pavement, left of the shop
    cv.ellipse(94, 736, 46, 8, INK, 0.35)
    jar(cv, 78, 692, 28, 44, (255, 190, 70), (255, 190, 70))
    jar(cv, 110, 692, 26, 40, (90, 205, 200), (90, 205, 200))
    cv.rounded_rect(56, 690, 76, 44, 4, (140, 92, 58))
    cv.line(56, 704, 132, 704, 3, (100, 62, 38))
    cv.line(56, 718, 132, 718, 3, (100, 62, 38))
    cv.line(94, 690, 94, 734, 3, (100, 62, 38))

    # soft vignette to finish the frame
    for i in range(26):
        a = 0.012 * (26 - i)
        cv.rect(i, 0, 1, H, (8, 6, 30), a)
        cv.rect(W - 1 - i, 0, 1, H, (8, 6, 30), a)
        cv.rect(0, i, W, 1, (8, 6, 30), a)
        cv.rect(0, H - 1 - i, W, 1, (8, 6, 30), a)

    return cv

def main():
    if len(sys.argv) > 1:
        out = sys.argv[1]
    elif os.path.isdir("/output") or _try_makedirs("/output"):
        out = "/output/entry.png"
    else:
        out = "entry.png"
    parent = os.path.dirname(os.path.abspath(out))
    os.makedirs(parent, exist_ok=True)
    size = draw().save_png(out)
    print(f"wrote {out} ({W}x{H}, {size} bytes)")

def _try_makedirs(path):
    try:
        os.makedirs(path, exist_ok=True)
        return os.path.isdir(path) and os.access(path, os.W_OK)
    except OSError:
        return False

if __name__ == "__main__":
    main()
