"""One Image: The Cat Is Innocent.

A flat, bold single-frame gag drawn with the standard library only:
a prim orange cat with a tilted halo sits beside a trail of bright-blue
pawprints that leads straight from a tipped-over paint can to its one
blue paw.  Rendered at 2x and downsampled for clean edges, then written
as a 1024x1024 PNG to /output/entry.png (or ./entry.png locally).
"""

import math
import os
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024 * S
px = bytearray(W * H * 3)


def C(hexstr):
    return tuple(int(hexstr[i:i + 2], 16) for i in (0, 2, 4))


CREAM = C("f6e7c8")
WALL_D = C("ecd9ae")
FLOOR = C("b96a44")
FLOOR_D = C("a55a38")
RUG = C("7fb3a3")
RUG_D = C("679c8b")
ORANGE = C("f29a38")
ORANGE_D = C("d97c22")
ORANGE_L = C("f7b25e")
CREAM_FUR = C("fff1d6")
PINK = C("f6a8b8")
INK = C("33302e")
BLUE = C("2456e6")
BLUE_D = C("1a3fa8")
BLUE_L = C("5b83f2")
SILVER = C("cfd4d9")
SILVER_D = C("9aa3ab")
GOLD = C("f2c230")
WHITE = C("ffffff")


def put(x, y, col):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(col)


def rect(x0, y0, x1, y1, col):
    x0, y0, x1, y1 = int(x0 * S), int(y0 * S), int(x1 * S), int(y1 * S)
    row = bytes(col) * max(0, x1 - x0)
    for y in range(max(0, y0), min(H, y1)):
        i = (y * W + max(0, x0)) * 3
        px[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, col, rot=0.0):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    cr, sr = math.cos(rot), math.sin(rot)
    ext = math.hypot(rx, ry)
    for y in range(int(cy - ext), int(cy + ext) + 1):
        for x in range(int(cx - ext), int(cx + ext) + 1):
            dx, dy = x - cx, y - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            if u * u + v * v <= 1.0:
                put(x, y, col)


def ring(cx, cy, rx, ry, width, col, rot=0.0):
    cx, cy, rx, ry, width = cx * S, cy * S, rx * S, ry * S, width * S
    cr, sr = math.cos(rot), math.sin(rot)
    ext = math.hypot(rx, ry) + width
    for y in range(int(cy - ext), int(cy + ext) + 1):
        for x in range(int(cx - ext), int(cx + ext) + 1):
            dx, dy = x - cx, y - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            d = abs(math.hypot(u, v) - 1.0) * min(rx, ry)
            if d <= width / 2:
                put(x, y, col)


def poly(points, col):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            for x in range(int(a), int(b) + 1):
                put(x, y, col)


def line(x1, y1, x2, y2, width, col):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * S))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                width / 2, width / 2, col)


def arc(cx, cy, rx, ry, a0, a1, width, col):
    steps = 90
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], width, col)
        prev = p


def paw(cx, cy, size, rot, col):
    """One pawprint: a pad plus four toes, rotated by rot radians."""
    cr, sr = math.cos(rot), math.sin(rot)

    def place(dx, dy, rx, ry):
        ellipse(cx + dx * cr - dy * sr, cy + dx * sr + dy * cr,
                rx, ry, col, rot)

    place(0, size * 0.28, size * 0.52, size * 0.42)
    for dx, dy, r in ((-0.62, -0.34, 0.24), (-0.22, -0.58, 0.26),
                      (0.22, -0.58, 0.26), (0.62, -0.34, 0.24)):
        place(dx * size, dy * size, r * size, r * size * 1.25)


def scene():
    # Room: warm wall, plank floor, a rug the evidence crosses.
    rect(0, 0, 1024, 700, CREAM)
    rect(0, 700, 1024, 1024, FLOOR)
    for i, y in enumerate(range(712, 1024, 52)):
        rect(0, y, 1024, y + 5, FLOOR_D)
    rect(0, 688, 1024, 706, WALL_D)
    ellipse(540, 905, 470, 105, RUG)
    ellipse(540, 905, 400, 82, RUG_D)
    ellipse(540, 905, 330, 60, RUG)
    # A plain picture frame on the wall, slightly crooked.
    poly([(96, 120), (330, 104), (338, 300), (104, 316)], SILVER_D)
    poly([(116, 140), (312, 126), (318, 282), (124, 296)], C("bfe0ea"))
    ellipse(215, 205, 52, 40, C("8fc7dd"))
    poly([(150, 292), (215, 210), (282, 288)], C("7fb3a3"))

    # Tipped paint can, bottom-left, mouth toward the cat.
    ellipse(215, 838, 150, 42, BLUE_D)          # spill shadow edge
    ellipse(225, 830, 145, 40, BLUE)            # spill
    ellipse(330, 845, 90, 26, BLUE)
    ellipse(140, 812, 70, 22, BLUE_L)
    poly([(120, 700), (300, 742), (282, 842), (104, 796)], SILVER)
    poly([(132, 728), (292, 766), (284, 812), (124, 772)], BLUE)
    ellipse(300, 792, 34, 54, SILVER_D, rot=-0.22)
    ellipse(300, 792, 25, 44, BLUE_D, rot=-0.22)
    ellipse(300, 792, 16, 32, BLUE, rot=-0.22)
    ellipse(112, 748, 20, 52, SILVER, rot=-0.22)
    line(150, 712, 268, 742, 7, SILVER_D)

    # The giveaway: blue pawprints marching from the can to the cat.
    trail = [(405, 898, 46, -0.35), (505, 940, 50, 0.3), (600, 894, 52, -0.3)]
    for x, y, size, rot in trail:
        paw(x, y, size, rot, BLUE)

    # Cat, sitting primly at right, tail curled round with a blue tip.
    arc(812, 800, 150, 92, -0.4, 2.5, 46, ORANGE)
    arc(812, 800, 150, 92, 2.05, 2.5, 46, BLUE)
    ellipse(720, 690, 178, 205, ORANGE)         # body
    ellipse(720, 742, 112, 142, CREAM_FUR)      # belly
    for x, y, rot in ((580, 620, 0.5), (862, 620, -0.5)):
        ellipse(x, y, 34, 13, ORANGE_D, rot=rot)
    # Front legs together, paws side by side: one orange, one dipped blue.
    rect(648, 742, 700, 892, ORANGE)
    rect(742, 742, 794, 892, ORANGE)
    ellipse(674, 900, 46, 30, ORANGE_L)
    ellipse(768, 900, 46, 30, BLUE)
    for dx in (-18, 0, 18):
        line(674 + dx, 882, 674 + dx, 902, 5, ORANGE_D)
        line(768 + dx, 882, 768 + dx, 902, 5, BLUE_D)

    # Head: ears, wide innocent eyes looking up and away from the can.
    poly([(578, 392), (600, 238), (700, 330)], ORANGE)
    poly([(862, 392), (840, 238), (740, 330)], ORANGE)
    poly([(606, 366), (618, 282), (668, 336)], PINK)
    poly([(834, 366), (822, 282), (772, 336)], PINK)
    ellipse(720, 430, 172, 152, ORANGE)
    for x in (668, 720, 772):
        line(x, 292, x, 338, 13, ORANGE_D)
    ellipse(720, 512, 104, 72, CREAM_FUR)       # muzzle
    # Raised brows and big round eyes, pupils up-left: who, me?
    arc(648, 398, 46, 26, math.pi * 1.08, math.pi * 1.92, 10, ORANGE_D)
    arc(792, 398, 46, 26, math.pi * 1.08, math.pi * 1.92, 10, ORANGE_D)
    ellipse(648, 448, 42, 48, WHITE)
    ellipse(792, 448, 42, 48, WHITE)
    ellipse(634, 430, 19, 24, INK)
    ellipse(778, 430, 19, 24, INK)
    ellipse(628, 420, 7, 9, WHITE)
    ellipse(772, 420, 7, 9, WHITE)
    # Nose with a blue smudge, small round mouth, whiskers.
    poly([(700, 500), (740, 500), (720, 524)], PINK)
    ellipse(736, 496, 15, 10, BLUE, rot=0.5)
    ring(720, 548, 17, 15, 7, INK)
    for y, dy in ((500, -16), (522, 0), (544, 16)):
        line(626, y, 512, y + dy, 6, INK)
        line(814, y, 928, y + dy, 6, INK)
    ellipse(612, 522, 30, 17, PINK)             # blush
    ellipse(828, 522, 30, 17, PINK)
    # Tilted halo, trying a little too hard.
    ring(726, 212, 108, 32, 17, GOLD, rot=-0.13)
    ring(726, 212, 108, 32, 6, C("ffe08a"), rot=-0.13)


def write_png(path):
    out = bytearray()
    for y in range(1024):
        out.append(0)
        for x in range(1024):
            r = g = b = 0
            for dy in range(S):
                base = ((y * S + dy) * W + x * S) * 3
                for dx in range(S):
                    i = base + dx * 3
                    r += px[i]
                    g += px[i + 1]
                    b += px[i + 2]
            n = S * S
            out += bytes((r // n, g // n, b // n))

    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(out), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)


if __name__ == "__main__":
    scene()
    target = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    if os.path.isdir("/output"):
        os.makedirs("/output", exist_ok=True)
    write_png(target)
