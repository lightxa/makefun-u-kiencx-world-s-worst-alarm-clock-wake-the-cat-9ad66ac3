"""World's worst alarm clock vs an impossibly sleepy orange cat.

Draws one caption-free cartoon PNG with pure stdlib raster shapes.
No text anywhere in the picture.
"""
import math
import os
import struct
import zlib

W = H = 1024
SS = 2  # supersample factor for smooth edges
CW, CH = W * SS, H * SS
px = bytearray(CW * CH * 3)


def blend(x, y, col, a):
    if 0 <= x < CW and 0 <= y < CH and a > 0:
        i = (y * CW + x) * 3
        if a >= 1.0:
            px[i], px[i + 1], px[i + 2] = col
        else:
            px[i] = int(px[i] * (1 - a) + col[0] * a)
            px[i + 1] = int(px[i + 1] * (1 - a) + col[1] * a)
            px[i + 2] = int(px[i + 2] * (1 - a) + col[2] * a)


def fill_bg(col):
    row = bytes(col) * CW
    for y in range(CH):
        px[y * CW * 3:(y + 1) * CW * 3] = row


def ellipse(cx, cy, rx, ry, col, rot=0.0, alpha=1.0):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    cr, sr = math.cos(rot), math.sin(rot)
    ext = math.hypot(rx, ry) + 2
    for y in range(int(cy - ext), int(cy + ext) + 1):
        for x in range(int(cx - ext), int(cx + ext) + 1):
            dx, dy = x - cx, y - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            d = u * u + v * v
            if d < 1.04:
                a = alpha if d < 0.96 else alpha * max(0.0, (1.04 - d) / 0.08)
                blend(x, y, col, a)


def ring(cx, cy, r, width, col, a0=-math.pi, a1=math.pi, alpha=1.0, ry=None):
    """Thick arc (angles in radians, y down)."""
    ry = r if ry is None else ry
    cx, cy, r, ry, width = cx * SS, cy * SS, r * SS, ry * SS, width * SS
    ext = max(r, ry) + width
    for y in range(int(cy - ext), int(cy + ext) + 1):
        for x in range(int(cx - ext), int(cx + ext) + 1):
            dx, dy = x - cx, y - cy
            ang = math.atan2(dy / ry, dx / r)
            ok = a0 <= ang <= a1 if a0 <= a1 else (ang >= a0 or ang <= a1)
            if not ok:
                continue
            d = abs(math.hypot(dx / r, dy / ry) - 1.0) * min(r, ry)
            if d < width / 2 + 1:
                blend(x, y, col, alpha * min(1.0, (width / 2 + 1 - d) / 2))


def capsule(x0, y0, x1, y1, width, col, alpha=1.0):
    x0, y0, x1, y1, width = x0 * SS, y0 * SS, x1 * SS, y1 * SS, width * SS
    hw = width / 2
    vx, vy = x1 - x0, y1 - y0
    L2 = vx * vx + vy * vy or 1.0
    for y in range(int(min(y0, y1) - hw - 2), int(max(y0, y1) + hw + 3)):
        for x in range(int(min(x0, x1) - hw - 2), int(max(x0, x1) + hw + 3)):
            t = max(0.0, min(1.0, ((x - x0) * vx + (y - y0) * vy) / L2))
            d = math.hypot(x - (x0 + t * vx), y - (y0 + t * vy))
            if d < hw + 1:
                blend(x, y, col, alpha * min(1.0, (hw + 1 - d) / 2))


def poly(points, col, alpha=1.0):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) / (y1 - y0) * (x1 - x0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                blend(x, y, col, alpha)


def outlined_ellipse(cx, cy, rx, ry, col, ink, lw=7, rot=0.0):
    ellipse(cx, cy, rx + lw / 2, ry + lw / 2, ink, rot)
    ellipse(cx, cy, rx, ry, col, rot)


def save_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * CW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += px[i]; g += px[i + 1]; b += px[i + 2]
            n = SS * SS
            raw += bytes((r // n, g // n, b // n))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)


INK = (38, 30, 58)
CREAM = (255, 243, 214)
RED = (226, 54, 64)
DARKRED = (160, 28, 44)
GOLD = (255, 190, 60)
ORANGE = (245, 140, 40)
DARKOR = (205, 95, 25)
TEAL = (35, 160, 160)
BLUE = (90, 190, 245)
PINK = (255, 150, 165)


def sweat(x, y, s, flip=1):
    poly([(x, y - 26 * s), (x + 15 * s * flip, y + 8 * s),
          (x - 15 * s * flip, y + 8 * s)], BLUE)
    ellipse(x, y + 10 * s, 15 * s, 15 * s, BLUE)
    ellipse(x - 5 * s * flip, y + 4 * s, 4.5 * s, 7 * s, (220, 245, 255))


def star(x, y, s, col=GOLD):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        r = s if i % 2 == 0 else s * 0.45
        pts.append((x + r * math.cos(a), y + r * math.sin(a)))
    poly(pts, col)


def scene():
    fill_bg((43, 42, 92))
    # soft night backdrop: moon disc + scattered stars
    ellipse(512, 470, 470, 430, (58, 56, 118))
    ellipse(512, 470, 380, 350, (72, 68, 140))
    for x, y, s in [(90, 110, 13), (210, 70, 9), (880, 90, 12), (960, 210, 9),
                    (70, 300, 8), (940, 60, 8), (760, 130, 8)]:
        star(x, y, s, (255, 225, 140))
    # floor + rug
    poly([(0, 820), (1024, 820), (1024, 1024), (0, 1024)], (52, 40, 88))
    ellipse(512, 905, 470, 95, (120, 52, 110))
    ellipse(512, 905, 410, 76, (150, 66, 132))
    ellipse(320, 890, 190, 34, (30, 24, 60), alpha=0.45)
    ellipse(740, 885, 270, 38, (30, 24, 60), alpha=0.45)

    # ---------- cat cushion ----------
    outlined_ellipse(745, 795, 265, 92, TEAL, INK, 8)
    ellipse(745, 775, 235, 68, (70, 195, 190))
    for x in (560, 660, 770, 880):
        capsule(x, 838, x + 26, 862, 7, (25, 120, 125))

    # ---------- orange cat, curled up fast asleep ----------
    # tail curling around the front
    ring(815, 745, 150, 52, ORANGE, -0.4, 2.5, ry=88)
    ring(815, 745, 150, 54, INK, 2.2, 2.5, ry=88)
    for a in (0.2, 0.75, 1.3):
        x = 815 + 150 * math.cos(a); y = 745 + 88 * math.sin(a)
        capsule(x - 8, y - 20, x + 8, y + 20, 13, DARKOR)
    # body loaf
    outlined_ellipse(765, 680, 235, 145, ORANGE, INK, 8, rot=-0.06)
    ellipse(790, 725, 165, 88, (255, 205, 150), rot=-0.06)
    # back stripes
    for x, y in [(700, 560), (790, 545), (875, 565), (940, 610)]:
        capsule(x, y, x - 14, y + 52, 17, DARKOR)
    # hind paw sticking out, totally relaxed
    outlined_ellipse(955, 775, 62, 34, ORANGE, INK, 7, rot=0.35)
    for i in range(3):
        capsule(978 + i * 4, 752 + i * 16, 992 + i * 4, 762 + i * 16, 6, DARKOR)
    # head resting on the cushion edge
    poly([(545, 545), (560, 445), (640, 510)], INK)
    poly([(555, 530), (566, 468), (622, 512)], ORANGE)
    poly([(560, 518), (568, 484), (600, 510)], PINK)
    poly([(690, 500), (770, 440), (775, 545)], INK)
    poly([(700, 502), (758, 462), (762, 532)], ORANGE)
    poly([(712, 500), (748, 476), (750, 516)], PINK)
    outlined_ellipse(655, 615, 132, 118, ORANGE, INK, 8)
    ellipse(655, 668, 82, 58, (255, 214, 165))
    for x in (610, 655, 700):
        capsule(x, 508, x, 545, 14, DARKOR)
    # blissful closed eyes, tiny nose, content smile, drool bubble
    ring(600, 612, 30, 10, INK, 0.15, math.pi - 0.15, ry=22)
    ring(712, 612, 30, 10, INK, 0.15, math.pi - 0.15, ry=22)
    poly([(640, 648), (672, 648), (656, 666)], (225, 90, 110))
    ring(640, 662, 20, 8, INK, 0.2, math.pi - 0.4, ry=15)
    ring(674, 662, 20, 8, INK, 0.6, math.pi - 0.2, ry=15)
    ellipse(575, 665, 26, 15, PINK, alpha=0.75)
    ellipse(738, 665, 26, 15, PINK, alpha=0.75)
    ellipse(700, 700, 17, 17, (200, 235, 255), alpha=0.9)
    ellipse(694, 694, 6, 6, (255, 255, 255))
    # whiskers drooping
    for dy in (-14, 4, 22):
        capsule(560, 650 + dy, 478, 668 + dy * 2, 6, CREAM)
        capsule(752, 650 + dy, 828, 668 + dy * 2, 6, CREAM)
    # front paw draped right over the near ear: not hearing a thing
    capsule(625, 745, 552, 632, 62, INK)
    capsule(625, 745, 552, 632, 48, ORANGE)
    outlined_ellipse(545, 618, 48, 44, ORANGE, INK, 7, rot=0.4)
    for i in range(3):
        capsule(518 + i * 24, 592, 526 + i * 24, 620, 7, DARKOR)
    # sleep bubbles drifting up
    for x, y, r in [(770, 430, 17), (815, 365, 24), (875, 285, 33)]:
        ellipse(x, y, r, r, (190, 225, 255), alpha=0.55)
        ellipse(x - r * 0.35, y - r * 0.35, r * 0.3, r * 0.3,
                (255, 255, 255), alpha=0.8)

    # ---------- the hopeless alarm clock ----------
    cx, cy = 300, 545
    # splayed legs, one slipping away
    capsule(cx - 95, cy + 165, cx - 165, cy + 300, 30, INK)
    capsule(cx + 95, cy + 165, cx + 215, cy + 285, 30, INK)
    outlined_ellipse(cx - 185, cy + 312, 52, 24, DARKRED, INK, 7, rot=-0.15)
    outlined_ellipse(cx + 245, cy + 292, 52, 24, DARKRED, INK, 7, rot=0.4)
    for i in range(3):  # slip skid marks
        capsule(cx + 250 + i * 8, cy + 330 + i * 14,
                cx + 330 + i * 8, cy + 322 + i * 14, 7, (200, 200, 235))
    # left arm hoisting a hammer over its own bell
    capsule(cx - 165, cy + 40, cx - 255, cy - 120, 34, INK)
    capsule(cx - 165, cy + 40, cx - 255, cy - 120, 22, RED)
    capsule(cx - 255, cy - 120, cx - 190, cy - 270, 19, INK)
    capsule(cx - 255, cy - 120, cx - 190, cy - 270, 12, (170, 110, 60))
    poly([(cx - 275, cy - 355), (cx - 105, cy - 380), (cx - 92, cy - 292),
          (cx - 262, cy - 268)], INK)
    poly([(cx - 260, cy - 342), (cx - 120, cy - 365), (cx - 110, cy - 305),
          (cx - 250, cy - 283)], (185, 195, 215))
    capsule(cx - 240, cy - 335, cx - 228, cy - 290, 10, (235, 240, 250))
    ellipse(cx - 258, cy - 118, 27, 27, CREAM)
    ring(cx - 258, cy - 118, 27, 7, INK)
    # bells, ringing themselves silly
    for bx, rot in [(cx - 135, -0.6), (cx + 135, 0.6)]:
        capsule(bx, cy - 150, bx + ( -30 if bx < cx else 30), cy - 215, 20, INK)
        outlined_ellipse(bx + (-42 if bx < cx else 42), cy - 235, 78, 52,
                         GOLD, INK, 8, rot=rot)
        ellipse(bx + (-66 if bx < cx else 18), cy - 252, 30, 15,
                (255, 230, 150), rot=rot)
        bcx = bx + (-42 if bx < cx else 42)
        capsule(bcx - 62, cy - 205, bcx + 62, cy - 205, 13, INK)
        ellipse(bcx, cy - 192, 14, 14, DARKRED)
    ellipse(cx, cy - 205, 24, 24, DARKRED)
    ring(cx, cy - 205, 24, 7, INK)
    # a spring has popped clean out of the top
    pts = [(cx + 30 + 26 * math.sin(t * 2.4), cy - 215 - t * 34)
           for t in [i * 0.55 for i in range(9)]]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        capsule(x0, y0, x1, y1, 9, (190, 200, 220))
    star(cx + 95, cy - 330, 20)
    # body: red rim, cream face, leaning into the effort
    outlined_ellipse(cx, cy, 198, 198, RED, INK, 9)
    ellipse(cx, cy, 168, 168, CREAM)
    for i in range(12):  # tick dots, no numerals
        a = i * math.pi / 6
        r = 12 if i % 3 == 0 else 7
        ellipse(cx + 140 * math.cos(a), cy + 140 * math.sin(a), r, r, INK)
    # hands flung wide in panic
    capsule(cx, cy - 118, cx - 52, cy - 158, 13, INK)
    capsule(cx, cy - 118, cx + 74, cy - 146, 13, INK)
    ellipse(cx, cy - 118, 13, 13, DARKRED)
    # squeezed-shut shouting eyes
    capsule(cx - 105, cy - 48, cx - 55, cy - 22, 14, INK)
    capsule(cx - 105, cy + 4, cx - 55, cy - 22, 14, INK)
    capsule(cx + 105, cy - 48, cx + 55, cy - 22, 14, INK)
    capsule(cx + 105, cy + 4, cx + 55, cy - 22, 14, INK)
    capsule(cx - 112, cy - 78, cx - 52, cy - 58, 13, INK)   # strained brows
    capsule(cx + 112, cy - 78, cx + 52, cy - 58, 13, INK)
    # huge open shouting mouth with tongue lolling out, exhausted
    outlined_ellipse(cx, cy + 72, 62, 74, (120, 25, 40), INK, 8)
    ellipse(cx, cy + 108, 42, 34, (240, 110, 130))
    outlined_ellipse(cx + 38, cy + 138, 30, 20, PINK, INK, 6, rot=0.7)
    ellipse(cx - 128, cy + 45, 30, 18, PINK, alpha=0.8)
    ellipse(cx + 128, cy + 45, 30, 18, PINK, alpha=0.8)
    # sweat flying everywhere
    sweat(cx - 235, cy - 60, 1.1, -1)
    sweat(cx - 205, cy + 95, 0.9, -1)
    sweat(cx + 215, cy - 120, 1.0)
    sweat(cx + 60, cy - 300, 0.85)
    sweat(cx - 150, cy - 300, 0.8, -1)
    # ringing motion arcs around both bells
    ring(cx - 177, cy - 235, 108, 10, GOLD, 2.2, 3.9, ry=80)
    ring(cx - 177, cy - 235, 138, 10, GOLD, 2.4, 3.7, ry=105)
    ring(cx + 177, cy - 235, 108, 10, GOLD, -0.75, 0.95, ry=80)
    ring(cx + 177, cy - 235, 138, 10, GOLD, -0.55, 0.75, ry=105)

    # right arm thrusting a megaphone at the cat's covered ear
    capsule(cx + 170, cy + 55, 495, 445, 34, INK)
    capsule(cx + 170, cy + 55, 495, 445, 22, RED)
    poly([(480, 400), (615, 325), (615, 515), (480, 480)], INK)
    poly([(487, 410), (602, 342), (602, 498), (487, 470)], (255, 120, 60))
    poly([(487, 410), (535, 387), (535, 487), (487, 470)], CREAM)
    outlined_ellipse(608, 420, 26, 88, (255, 170, 90), INK, 8)
    ellipse(608, 420, 13, 62, (190, 80, 40))
    ellipse(487, 443, 27, 27, CREAM)
    ring(487, 443, 27, 7, INK)
    # sound waves slamming into the paw over the ear, and bouncing off
    for r, wdt in [(52, 13), (92, 13), (132, 13)]:
        ring(635, 420, r, wdt, (255, 225, 120), -0.85, 0.85, ry=r * 1.15)
    star(540, 360, 17)
    star(560, 545, 14)
    capsule(495, 330, 530, 375, 9, GOLD)
    capsule(480, 565, 522, 535, 9, GOLD)


def main():
    scene()
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    try:
        save_png(out)
    except OSError:
        save_png(os.path.join(os.getcwd(), "entry.png"))


if __name__ == "__main__":
    main()
