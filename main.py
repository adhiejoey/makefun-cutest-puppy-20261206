#!/usr/bin/env python3
"""Draw the Cutest Puppy — make.fun bounty.

Procedural cartoon puppy portrait, drawn entirely with code.
STDLIB ONLY (math, os, struct, sys, zlib). No network, no files read.
Writes exactly one PNG to $MAKEFUN_OUTPUT_DIR/entry.png (900x900, <1 MiB).
Deterministic: no randomness, no clock — two runs are byte-identical.
"""
import math
import os
import struct
import sys
import zlib

W, H = 900, 900

# ---------------------------------------------------------------- palette
CREAM_TOP = (255, 244, 220)
PEACH_BOT = (255, 213, 176)
BACKDROP = (255, 232, 172)
FUR = (238, 194, 128)        # golden cream head/body
FUR_DARK = (146, 94, 52)     # floppy ears / outline
FUR_MID = (196, 138, 82)     # ear inner / shading
MUZZLE = (255, 247, 230)
NOSE = (176, 74, 90)         # heart-shaped nose, dark rose
TONGUE = (244, 130, 152)
TONGUE_DARK = (226, 98, 124)
BLUSH = (244, 150, 150)
EYE_DARK = (52, 34, 26)
EYE_BROWN = (110, 66, 38)
BOW = (240, 110, 150)
BOW_DARK = (214, 74, 120)
WHITE = (255, 255, 255)
SHADOW = (210, 140, 90)
INK = (90, 52, 32)

# ---------------------------------------------------------------- canvas
px = bytearray(W * H * 3)


def _idx(x, y):
    return (y * W + x) * 3


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = _idx(x, y)
        px[i], px[i + 1], px[i + 2] = c


def blend_px(x, y, c, a):
    """Alpha-blend colour c (0..255 alpha) onto pixel (x, y)."""
    if 0 <= x < W and 0 <= y < H and 0 < a <= 255:
        i = _idx(x, y)
        px[i] = (c[0] * a + px[i] * (255 - a)) // 255
        px[i + 1] = (c[1] * a + px[i + 1] * (255 - a)) // 255
        px[i + 2] = (c[2] * a + px[i + 2] * (255 - a)) // 255


def fill_rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1 + 1)):
        for x in range(max(0, x0), min(W, x1 + 1)):
            set_px(x, y, c)


def fill_ellipse(cx, cy, rx, ry, c, alpha=255):
    """Filled ellipse (scanline). alpha<255 blends softly."""
    if rx <= 0 or ry <= 0:
        return
    for y in range(max(0, int(cy - ry)), min(H, int(cy + ry) + 1)):
        dy = (y - cy) / ry
        if abs(dy) >= 1:
            continue
        dx = rx * math.sqrt(1 - dy * dy)
        x0, x1 = int(cx - dx), int(cx + dx)
        if alpha == 255:
            for x in range(max(0, x0), min(W, x1 + 1)):
                set_px(x, y, c)
        else:
            for x in range(max(0, x0), min(W, x1 + 1)):
                blend_px(x, y, c, alpha)


def circle(cx, cy, r, c, alpha=255):
    fill_ellipse(cx, cy, r, r, c, alpha)


def fill_polygon(pts, c, alpha=255):
    """Scanline polygon fill (pts: list of (x, y))."""
    if len(pts) < 3:
        return
    ys = [p[1] for p in pts]
    y0, y1 = max(0, int(math.floor(min(ys)))), min(H - 1, int(math.ceil(max(ys))))
    n = len(pts)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x1, y1p = pts[i]
            x2, y2p = pts[(i + 1) % n]
            if (y1p <= y < y2p) or (y2p <= y < y1p):
                t = (y - y1p) / (y2p - y1p)
                xs.append(x1 + t * (x2 - x1))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            for x in range(max(0, int(xs[k])), min(W, int(xs[k + 1]) + 1)):
                if alpha == 255:
                    set_px(x, y, c)
                else:
                    blend_px(x, y, c, alpha)


def rotated_ellipse(cx, cy, rx, ry, deg, c, alpha=255, steps=72):
    a = math.radians(deg)
    pts = []
    for i in range(steps):
        t = 2 * math.pi * i / steps
        ex, ey = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + ex * math.cos(a) - ey * math.sin(a),
                    cy + ex * math.sin(a) + ey * math.cos(a)))
    fill_polygon(pts, c, alpha)


def thick_line(x0, y0, x1, y1, w, c):
    steps = max(1, int(math.hypot(x1 - x0, y1 - y0)))
    for i in range(steps + 1):
        t = i / steps
        circle(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t), max(1, w // 2), c)


def arc(cx, cy, r, a0, a1, w, c):
    n = max(8, int(abs(a1 - a0) * r / 6))
    prev = None
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        p = (int(cx + r * math.cos(a)), int(cy + r * math.sin(a)))
        if prev:
            thick_line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p


def heart(cx, cy, s, c, alpha=255):
    """Heart shape from the classic parametric curve, scaled by s."""
    pts = []
    for i in range(72):
        t = 2 * math.pi * i / 72
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * s / 16.0, cy - y * s / 16.0))
    fill_polygon(pts, c, alpha)


def sparkle(cx, cy, r, c):
    pts = [(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
           (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
           (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
           (cx - r * 0.28, cy - r * 0.28)]
    fill_polygon(pts, c)


def paw_print(cx, cy, s, c, alpha=200):
    """Small paw print: one big pad + three toes."""
    fill_ellipse(cx, cy + 6 * s, 16 * s, 12 * s, c, alpha)
    for dx, dy in ((-20, -8), (0, -16), (20, -8)):
        fill_ellipse(cx + dx * s, cy + dy * s, 8 * s, 10 * s, c, alpha)


def eye(cx, cy, r):
    """One huge glossy eye: cream rim, dark iris, double highlight, lashes."""
    circle(cx, cy, r + 6, MUZZLE)                    # soft rim
    circle(cx, cy, r, EYE_BROWN)                     # iris
    circle(cx, cy + 4, int(r * 0.78), EYE_DARK)      # pupil depth
    circle(cx - r * 0.38, cy - r * 0.42, int(r * 0.34), WHITE)  # main highlight
    circle(cx + r * 0.34, cy + r * 0.38, int(r * 0.16), WHITE)  # second sparkle
    sparkle(cx - r * 0.55, cy - r * 0.62, 9, WHITE)
    # lashes
    for ang in (200, 225, 250):
        a = math.radians(ang)
        x0 = int(cx + (r + 2) * math.cos(a))
        y0 = int(cy + (r + 2) * math.sin(a))
        x1 = int(cx + (r + 16) * math.cos(a))
        y1 = int(cy + (r + 16) * math.sin(a))
        thick_line(x0, y0, x1, y1, 5, INK)


# ---------------------------------------------------------------- scene
def draw():
    # 1. Warm vertical gradient background.
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(CREAM_TOP[i] + (PEACH_BOT[i] - CREAM_TOP[i]) * t) for i in range(3))
        for x in range(W):
            set_px(x, y, c)

    # 2. Pale backdrop disc + faint floating hearts / paw prints.
    circle(450, 430, 330, BACKDROP)
    for hx, hy, hs in ((130, 170, 0.9), (780, 150, 1.1), (820, 640, 0.8),
                       (90, 620, 1.0), (700, 820, 0.9), (180, 830, 0.7)):
        heart(hx, hy, 26 * hs, (255, 190, 200), alpha=110)
    paw_print(150, 760, 0.8, (230, 170, 130), alpha=120)
    paw_print(770, 780, 0.8, (230, 170, 130), alpha=120)

    # 3. Ground shadow.
    fill_ellipse(450, 812, 300, 42, SHADOW, alpha=90)

    # 4. Body (bottom, mostly out of frame) + front paws.
    fill_ellipse(450, 860, 300, 150, FUR)
    fill_ellipse(450, 800, 250, 90, (244, 205, 145))     # chest patch

    # 5. Floppy ears BEHIND the head (dark brown, drooping outwards).
    rotated_ellipse(218, 470, 105, 185, -28, FUR_DARK)
    rotated_ellipse(682, 470, 105, 185, 28, FUR_DARK)
    rotated_ellipse(228, 480, 68, 140, -28, FUR_MID)
    rotated_ellipse(672, 480, 68, 140, 28, FUR_MID)

    # 6. Head: outline then fur, slight tilt implied by asymmetric ears.
    circle(450, 400, 258, FUR_DARK)
    circle(450, 400, 246, FUR)
    # forehead lighter patch + cheek fur tufts
    fill_ellipse(450, 260, 120, 70, (244, 205, 145))
    fill_ellipse(268, 520, 60, 42, (244, 205, 145))
    fill_ellipse(632, 520, 60, 42, (244, 205, 145))

    # 7. Blush cheeks (under the eyes, soft).
    fill_ellipse(285, 505, 52, 30, BLUSH, alpha=150)
    fill_ellipse(615, 505, 52, 30, BLUSH, alpha=150)

    # 8. HUGE glossy eyes — the "aww" hook.
    eye(345, 385, 62)
    eye(555, 385, 62)
    # gentle brows
    arc(345, 300, 52, 200, 340, 7, FUR_MID)
    arc(555, 300, 52, 200, 340, 7, FUR_MID)

    # 9. Muzzle: two cream cheeks + chin.
    circle(385, 545, 92, MUZZLE)
    circle(515, 545, 92, MUZZLE)
    fill_ellipse(450, 585, 118, 62, MUZZLE)

    # 10. HEART-SHAPED nose (the WOW detail) + shine.
    heart(450, 505, 52, NOSE)
    fill_ellipse(432, 490, 14, 9, (255, 200, 210), alpha=200)
    # philtrum + smile
    thick_line(450, 540, 450, 572, 6, INK)
    arc(408, 560, 44, 15, 165, 6, INK)
    arc(492, 560, 44, 15, 165, 6, INK)

    # 11. Tongue peeking out, pink with centre line.
    fill_ellipse(450, 625, 42, 52, TONGUE_DARK)
    fill_ellipse(450, 620, 34, 44, TONGUE)
    thick_line(450, 592, 450, 652, 4, TONGUE_DARK)

    # 12. Pink bow sitting ON the left ear (viewer left), clear of the head outline.
    bow_cx, bow_cy = 198, 282
    fill_polygon([(bow_cx - 12, bow_cy), (bow_cx - 78, bow_cy - 34),
                  (bow_cx - 78, bow_cy + 34)], BOW)
    fill_polygon([(bow_cx + 12, bow_cy), (bow_cx + 78, bow_cy - 34),
                  (bow_cx + 78, bow_cy + 34)], BOW)
    circle(bow_cx, bow_cy, 20, BOW_DARK)
    circle(bow_cx, bow_cy, 12, BOW)

    # 13. Pink collar with a heart tag under the chin (extra charm, frames the face).
    arc(450, 470, 195, 50, 130, 26, BOW)
    arc(450, 470, 195, 50, 130, 16, BOW_DARK)
    heart(450, 702, 26, BOW_DARK)
    heart(450, 700, 20, (255, 190, 205))

    # 14. Front paws with toe-beans.
    for pcx in (330, 570):
        fill_ellipse(pcx, 800, 92, 62, MUZZLE)
        for i, dx in enumerate((-38, 0, 38)):
            fill_ellipse(pcx + dx, 762, 15, 20, (255, 190, 200), alpha=220)
        # toe splits at the paw's bottom edge, not mid-paw
        thick_line(pcx - 28, 832, pcx - 28, 856, 4, INK)
        thick_line(pcx + 28, 832, pcx + 28, 856, 4, INK)

    # 15. Floating hearts near the face (framing, not covering it).
    heart(150, 300, 30, (244, 130, 160), alpha=230)
    heart(752, 285, 26, (244, 130, 160), alpha=230)
    heart(700, 130, 20, (255, 170, 190), alpha=200)


# ---------------------------------------------------------------- PNG writer
def write_png(path):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += px[y * W * 3:(y + 1) * W * 3]
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    draw()
    size = write_png(out_path)
    # Fail-fast guard: validate the output we just wrote.
    with open(out_path, "rb") as f:
        head = f.read(8)
    if head != b"\x89PNG\r\n\x1a\n":
        print("ERROR: entry.png has a bad PNG header", file=sys.stderr)
        return 1
    if not (0 < size <= 1_048_576):
        print(f"ERROR: entry.png size {size} outside 1..1048576 bytes", file=sys.stderr)
        return 1
    print(f"Wrote {out_path} ({W}x{H}, {size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
