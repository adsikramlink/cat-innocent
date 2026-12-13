#!/usr/bin/env python3
"""One Image: The Cat Is Innocent.

A perfectly composed cat sits grooming one paw, halo-still, eyes half
closed in blameless serenity. Behind it, a trail of wet pawprints leads
straight from a tipped-over, empty fishbowl to the cat's own paws, and a
single orange fish tail sticks out of the corner of its mouth. One clue,
solved at thumbnail size. Drawn procedurally, stdlib only (own PNG
encoder: zlib + struct), 1024x1024.
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            px[i + k] = int(px[i + k] * (1 - a) + c[k] * a)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        row = bytes(c) * (min(W, x1) - max(0, x0))
        i = (y * W + max(0, x0)) * 3
        px[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c, a=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        for x in range(int(cx - dx), int(cx + dx) + 1):
            if a >= 1:
                put(x, y, c)
            else:
                blend(x, y, c, a)


def ring(cx, cy, rx, ry, thick, c):
    for y in range(int(cy - ry - thick), int(cy + ry + thick) + 1):
        for x in range(int(cx - rx - thick), int(cx + rx + thick) + 1):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if 1.0 <= d <= (1 + thick / min(rx, ry)) ** 2:
                put(x, y, c)


def line(x0, y0, x1, y1, thick, c):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s // steps
        y = y0 + (y1 - y0) * s // steps
        ellipse(x, y, thick, thick, c)


def tri(p1, p2, p3, c):
    minx = min(p1[0], p2[0], p3[0]); maxx = max(p1[0], p2[0], p3[0])
    miny = min(p1[1], p2[1], p3[1]); maxy = max(p1[1], p2[1], p3[1])
    d = (p2[1] - p3[1]) * (p1[0] - p3[0]) + (p3[0] - p2[0]) * (p1[1] - p3[1])
    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            a = ((p2[1] - p3[1]) * (x - p3[0]) + (p3[0] - p2[0]) * (y - p3[1])) / d
            b = ((p3[1] - p1[1]) * (x - p3[0]) + (p1[0] - p3[0]) * (y - p3[1])) / d
            if a >= 0 and b >= 0 and a + b <= 1:
                put(x, y, c)


# --- room: warm wall, floorboards, rug -----------------------------------
rect(0, 0, W, 700, (250, 238, 214))
rect(0, 700, W, H, (196, 140, 92))
for i in range(6):
    rect(0, 700 + i * 56, W, 704 + i * 56, (172, 118, 72))
ellipse(512, 880, 470, 130, (178, 84, 84))
ellipse(512, 880, 410, 104, (196, 104, 100))
ellipse(512, 880, 340, 78, (178, 84, 84))

# window light patch
for y in range(90, 430):
    for x in range(90, 330):
        blend(x, y, (255, 250, 220), 0.55)
rect(90, 90, 330, 104, (150, 110, 80)); rect(90, 416, 330, 430, (150, 110, 80))
rect(90, 90, 104, 430, (150, 110, 80)); rect(316, 90, 330, 430, (150, 110, 80))
rect(203, 90, 217, 430, (150, 110, 80)); rect(90, 253, 330, 267, (150, 110, 80))

# --- tipped, empty fishbowl (left) ---------------------------------------
ellipse(238, 806, 150, 34, (120, 80, 60), 0.35)          # shadow
ring(238, 716, 118, 108, 7, (140, 200, 225))             # glass bowl
ellipse(238, 716, 112, 102, (190, 230, 245), 0.35)
ellipse(238, 640, 66, 20, (120, 185, 215))               # rim opening
ellipse(238, 640, 52, 14, (90, 160, 200))
# spilled water puddle
ellipse(330, 838, 190, 36, (130, 195, 230), 0.8)
ellipse(430, 866, 120, 24, (130, 195, 230), 0.65)
ellipse(300, 820, 60, 14, (200, 235, 250), 0.9)
# little castle ornament knocked out of the bowl
rect(392, 790, 442, 846, (150, 150, 165))
tri((392, 790), (417, 748), (442, 790), (200, 90, 90))
rect(410, 814, 426, 846, (90, 90, 105))

# --- wet pawprint trail: bowl -> cat --------------------------------------
def paw(cx, cy, s, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    def rot(dx, dy):
        return int(cx + dx * ca - dy * sa), int(cy + dx * sa + dy * ca)
    x, y = rot(0, 6 * s)
    ellipse(x, y, 17 * s, 14 * s, (90, 160, 205), 0.85)
    for dx, dy in [(-20, -8), (-7, -16), (7, -16), (20, -8)]:
        x, y = rot(dx * s, dy * s)
        ellipse(x, y, 7 * s, 9 * s, (90, 160, 205), 0.85)

trail = [(420, 872, 0.9, 0.4), (505, 838, 0.95, -0.3), (575, 884, 1.0, 0.35),
         (648, 842, 1.0, -0.25), (712, 888, 1.05, 0.3)]
for cx, cy, s, a in trail:
    paw(cx, cy, s, a)

# --- the cat: serene, seated, grooming ------------------------------------
CAT = (245, 166, 84)       # ginger
DARK = (214, 128, 54)
CREAM = (255, 240, 220)
ellipse(760, 916, 190, 36, (120, 80, 60), 0.35)          # shadow
# tail curled neatly around, tip twitching (the only tell)
for t in range(41):
    ang = math.radians(200 - t * 4.2)
    x = int(760 + 185 * math.cos(ang)); y = int(884 + 62 * math.sin(ang))
    ellipse(x, y, 26, 22, CAT)
ellipse(575, 838, 30, 24, DARK)
# body: upright loaf of innocence
ellipse(760, 760, 150, 175, CAT)
ellipse(760, 800, 96, 128, CREAM)
for i, yy in enumerate(range(640, 760, 34)):              # back stripes
    line(648, yy, 700, yy + 16, 7, DARK)
    line(872, yy, 820, yy + 16, 7, DARK)
# front legs straight down, paws together (wet!)
rect(700, 812, 742, 916, CAT); rect(778, 812, 820, 916, CAT)
ellipse(721, 920, 34, 18, CREAM); ellipse(799, 920, 34, 18, CREAM)
paw(721, 924, 0.8, 0.1); paw(799, 924, 0.8, -0.1)
# raised paw mid-lick
line(676, 720, 620, 612, 30, CAT)
ellipse(614, 600, 36, 30, CREAM)
paw(614, 598, 0.75, 0.2)
# head
tri((648, 470), (668, 348), (724, 438), CAT)              # ears
tri((872, 470), (852, 348), (796, 438), CAT)
tri((666, 448), (678, 378), (708, 432), (248, 180, 180))
tri((854, 448), (842, 378), (812, 432), (248, 180, 180))
ellipse(760, 520, 138, 122, CAT)
ellipse(760, 566, 84, 62, CREAM)                          # muzzle
for dx in (-46, 0, 46):                                   # forehead stripes
    line(760 + dx, 412, 760 + dx, 452, 6, DARK)
# closed, blameless eyes (serene arcs)
for ex in (696, 824):
    for t in range(21):
        ang = math.radians(15 + t * 7.5)
        put(int(ex + 30 * math.cos(ang)), int(512 + 20 * math.sin(ang)), (70, 45, 30))
        put(int(ex + 30 * math.cos(ang)), int(514 + 20 * math.sin(ang)), (70, 45, 30))
# nose + tiny contented mouth
tri((748, 552), (772, 552), (760, 566), (232, 120, 130))
line(760, 566, 760, 578, 3, (120, 70, 60))
line(760, 578, 738, 590, 3, (120, 70, 60))
line(760, 578, 782, 590, 3, (120, 70, 60))
# whiskers, immaculate
for sgn in (-1, 1):
    for dy in (-14, 0, 14):
        line(760 + sgn * 52, 562 + dy // 2, 760 + sgn * 168, 552 + dy, 2, (255, 255, 255))
# THE clue: one small orange fish tail poking from the mouth corner
tri((796, 584), (858, 548), (846, 612), (250, 120, 40))
tri((796, 584), (846, 612), (812, 622), (240, 100, 30))
line(796, 584, 850, 580, 3, (200, 80, 20))
# halo of innocence (suspiciously perfect, freshly polished)
ring(760, 330, 86, 22, 9, (250, 205, 70))
ring(760, 330, 86, 22, 4, (255, 230, 130))

# --- write PNG (stdlib encoder) -------------------------------------------
raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff))

png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 9))
       + chunk(b"IEND", b""))
os.makedirs("/output", exist_ok=True)
with open("/output/entry.png", "wb") as f:
    f.write(png)
print("wrote /output/entry.png", len(png), "bytes")
