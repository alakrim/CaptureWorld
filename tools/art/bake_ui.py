#!/usr/bin/env python3
"""Bakes the interface art: white line glyphs, coloured item icons and the soft textures.

    python3 tools/art/bake_ui.py            writes assets/ui/*.png and src/ui/icon_index.gd

Shapes are written in a square that runs from -1 to 1, drawn large and scaled down.
"""
import json
import math
import os

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
OUT = os.path.join(ROOT, "assets", "ui")
BIG = 384          # drawing size of one icon
CELL = 96          # size of one icon in the atlas
COLS = 10


# ---------------------------------------------------------------- shape helpers
def P(x, y):
    return ((x + 1) * BIG / 2, (y + 1) * BIG / 2)


def bez(a, b, c, d, n=24):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append(tuple(u * u * u * a[k] + 3 * u * u * t * b[k] + 3 * u * t * t * c[k] + t * t * t * d[k] for k in (0, 1)))
    return out


def path(start, *segs):
    """Closed or open outline: start point, then (control, control, end) or single points."""
    pts = [start]
    for s in segs:
        if isinstance(s[0], (int, float)):
            pts.append(s)
        else:
            pts += bez(pts[-1], *s)[1:]
    return pts


def mirror(pts):
    return pts + [(-x, y) for x, y in reversed(pts)]


def spin(pts, a, c=(0, 0)):
    ca, sa = math.cos(a), math.sin(a)
    return [(c[0] + x * ca - y * sa, c[1] + x * sa + y * ca) for x, y in pts]


def ngon(n, r, a0=-math.pi / 2, c=(0, 0), sy=1.0):
    return [(c[0] + math.cos(a0 + i * math.tau / n) * r, c[1] + math.sin(a0 + i * math.tau / n) * r * sy) for i in range(n)]


def star(n, r1, r2, a0=-math.pi / 2, c=(0, 0)):
    return [(c[0] + math.cos(a0 + i * math.pi / n) * (r1 if i % 2 == 0 else r2),
             c[1] + math.sin(a0 + i * math.pi / n) * (r1 if i % 2 == 0 else r2)) for i in range(n * 2)]


def arcpts(c, r, a0, a1, n=40):
    return [(c[0] + math.cos(math.radians(a0 + (a1 - a0) * i / n)) * r,
             c[1] + math.sin(math.radians(a0 + (a1 - a0) * i / n)) * r) for i in range(n + 1)]


class Pen:
    def __init__(self, mode="L"):
        self.mode = mode
        self.im = Image.new(mode, (BIG, BIG), 0)
        self.d = ImageDraw.Draw(self.im)

    def fill(self, pts, c=255):
        self.d.polygon([P(*p) for p in pts], fill=c)

    def disc(self, x, y, r, c=255, ry=None):
        ry = r if ry is None else ry
        self.d.ellipse([P(x - r, y - ry), P(x + r, y + ry)], fill=c)

    def line(self, pts, w=0.14, c=255, closed=False):
        if closed:
            pts = list(pts) + [pts[0]]
        q = [P(*p) for p in pts]
        px = max(1, int(w * BIG / 2))
        self.d.line(q, fill=c, width=px, joint="curve")
        for p in (q[0], q[-1]):
            self.d.ellipse([p[0] - px / 2, p[1] - px / 2, p[0] + px / 2, p[1] + px / 2], fill=c)

    def ring(self, x, y, r, w=0.14, c=255):
        self.line(arcpts((x, y), r, 0, 360, 72), w, c)


# ---------------------------------------------------------------- glyphs
G = {}


def glyph(f):
    G[f.__name__.replace("el_", "el:").replace("kd_", "kind:").replace("st_", "st:").replace("wx_", "wx:")] = f
    return f


FLAME = path((0.02, -0.92), ((0.1, -0.5), (0.68, -0.3), (0.62, 0.26)), ((0.58, 0.7), (0.3, 0.9), (0.0, 0.9)),
             ((-0.36, 0.9), (-0.64, 0.66), (-0.64, 0.28)), ((-0.64, -0.02), (-0.46, -0.2), (-0.34, -0.42)),
             ((-0.3, -0.22), (-0.2, -0.12), (-0.08, -0.1)), ((-0.2, -0.4), (-0.18, -0.7), (0.02, -0.92)))
DROP = path((0.0, -0.92), ((0.2, -0.56), (0.62, -0.1), (0.62, 0.28)), ((0.62, 0.66), (0.34, 0.9), (0.0, 0.9)),
            ((-0.34, 0.9), (-0.62, 0.66), (-0.62, 0.28)), ((-0.62, -0.1), (-0.2, -0.56), (0.0, -0.92)))


@glyph
def el_ember(p):
    p.fill(FLAME)
    p.fill([(x * 0.42 + 0.02, y * 0.42 + 0.47) for x, y in FLAME], 0)


@glyph
def el_tide(p):
    p.fill(DROP)
    p.line(path((-0.34, 0.3), ((-0.34, 0.54), (-0.18, 0.66), (0.04, 0.66))), 0.14, 0)


@glyph
def el_flora(p):
    leaf = path((0.72, -0.76), ((0.86, 0.2), (0.34, 0.74), (-0.42, 0.56)), ((-0.62, -0.3), (-0.06, -0.78), (0.72, -0.76)))
    p.fill(leaf)
    p.line([(-0.76, 0.86), (-0.3, 0.42), (0.34, -0.32)], 0.13, 0)
    p.line([(-0.82, 0.9), (-0.44, 0.56)], 0.15)


@glyph
def el_stone(p):
    p.fill([(-0.5, -0.62), (0.22, -0.84), (0.78, -0.3), (0.84, 0.48), (0.32, 0.82), (-0.56, 0.76), (-0.84, 0.14)])
    p.line([(-0.5, -0.62), (-0.14, -0.08), (-0.84, 0.14)], 0.09, 0)
    p.line([(-0.14, -0.08), (0.42, 0.14), (0.78, -0.3)], 0.09, 0)
    p.line([(0.42, 0.14), (0.32, 0.82)], 0.09, 0)


@glyph
def el_gale(p):
    p.line([(-0.82, -0.3)] + arcpts((0.28, -0.44), 0.28, 90, -150), 0.15)
    p.line([(-0.82, 0.06)] + arcpts((0.5, -0.02), 0.26, 90, -140), 0.15)
    p.line([(-0.62, 0.42)] + arcpts((0.16, 0.66), 0.24, -90, 140), 0.15)


@glyph
def el_volt(p):
    p.fill([(0.16, -0.94), (-0.56, 0.12), (-0.08, 0.12), (-0.24, 0.94), (0.6, -0.2), (0.1, -0.2), (0.44, -0.94)])


@glyph
def el_frost(p):
    for i in range(3):
        a = i * math.pi / 3
        p.line(spin([(0, -0.86), (0, 0.86)], a), 0.11)
        for s in (-1, 1):
            p.line(spin([(-0.22, s * 0.76), (0, s * 0.52), (0.22, s * 0.76)], a), 0.1)


@glyph
def el_venom(p):
    d = [(x * 0.86 - 0.14, y * 0.86 + 0.1) for x, y in DROP]
    p.fill(d)
    p.disc(0.56, -0.5, 0.22)
    p.disc(0.72, 0.04, 0.12)
    p.disc(-0.34, 0.3, 0.12, 0)
    p.disc(0.04, 0.5, 0.09, 0)


@glyph
def el_shade(p):
    p.disc(-0.02, 0.02, 0.84)
    p.disc(0.38, -0.24, 0.68, 0)
    p.fill(star(4, 0.3, 0.09, c=(0.48, -0.32)))


@glyph
def el_lumen(p):
    p.disc(0, 0, 0.36)
    for i in range(8):
        a = i * math.pi / 4
        p.fill(spin([(-0.1, -0.5), (0, -0.96 if i % 2 == 0 else -0.78), (0.1, -0.5)], a))


@glyph
def el_mind(p):
    eye = path((-0.94, 0), ((-0.5, -0.74), (0.5, -0.74), (0.94, 0)), ((0.5, 0.74), (-0.5, 0.74), (-0.94, 0)))
    p.line(eye, 0.13, closed=True)
    p.disc(0, 0, 0.3)
    p.disc(0.09, -0.09, 0.09, 0)


@glyph
def el_brawn(p):
    for i, x in enumerate((-0.54, -0.18, 0.18, 0.54)):
        p.line([(x, -0.5 + (0.08 if i in (0, 3) else 0)), (x, -0.06)], 0.3)
    p.fill(path((-0.72, -0.06), (0.72, -0.06), ((0.72, 0.5), (0.5, 0.82), (0.16, 0.86)), (-0.3, 0.86), ((-0.6, 0.7), (-0.72, 0.4), (-0.72, -0.06))))
    p.line([(-0.72, 0.12), (-0.02, 0.14), (0.14, 0.42)], 0.09, 0)
    for x in (-0.36, 0, 0.36):
        p.line([(x, -0.62), (x, -0.08)], 0.06, 0)


@glyph
def kd_melee(p):
    for i in range(3):
        o = (i - 1) * 0.48
        p.fill(path((o + 0.46, -0.86 + abs(i - 1) * 0.12), ((o + 0.3, -0.1), (o - 0.1, 0.5), (o - 0.52, 0.86 - abs(i - 1) * 0.12)),
                    ((o - 0.12, 0.3), (o + 0.02, -0.3), (o + 0.46, -0.86 + abs(i - 1) * 0.12))))


@glyph
def kd_projectile(p):
    p.disc(0.34, -0.34, 0.44)
    p.fill([(0.02, -0.66), (-0.9, 0.5), (0.0, 0.02)])
    p.fill([(0.66, -0.02), (-0.5, 0.9), (-0.02, 0.0)])
    p.fill([(0.2, -0.2), (-0.92, 0.92), (-0.1, -0.06)])
    p.disc(0.4, -0.4, 0.15, 0)


@glyph
def kd_area(p):
    p.fill(star(8, 0.58, 0.26))
    for i in range(4):
        p.line(arcpts((0, 0), 0.82, i * 90 + 22, i * 90 + 68, 12), 0.13)


@glyph
def kd_dash(p):
    for x in (-0.06, 0.5):
        p.line([(x - 0.24, -0.6), (x + 0.3, 0), (x - 0.24, 0.6)], 0.19)
    for y, l in ((-0.34, 0.86), (0, 0.66), (0.34, 0.86)):
        p.line([(-l, y), (-0.38, y)], 0.1)


@glyph
def kd_buff(p):
    p.line(path((0, -0.9), (0.74, -0.58), ((0.74, 0.3), (0.4, 0.68), (0, 0.9)), ((-0.4, 0.68), (-0.74, 0.3), (-0.74, -0.58))), 0.13, closed=True)
    p.fill([(0, -0.48), (0.42, 0.02), (0.16, 0.02), (0.16, 0.48), (-0.16, 0.48), (-0.16, 0.02), (-0.42, 0.02)])


HEART = path((0, -0.42), ((0.18, -0.86), (0.9, -0.82), (0.9, -0.22)), ((0.9, 0.26), (0.34, 0.6), (0, 0.88)),
             ((-0.34, 0.6), (-0.9, 0.26), (-0.9, -0.22)), ((-0.9, -0.82), (-0.18, -0.86), (0, -0.42)))


@glyph
def kd_heal(p):
    p.fill(HEART)
    p.line([(0, -0.22), (0, 0.38)], 0.2, 0)
    p.line([(-0.3, 0.08), (0.3, 0.08)], 0.2, 0)


@glyph
def kd_status(p):
    pts = []
    for i in range(100):
        t = i / 99
        a = t * math.tau * 2.1
        pts.append((math.cos(a) * (0.08 + 0.78 * t), math.sin(a) * (0.08 + 0.78 * t)))
    p.line(pts, 0.14)


@glyph
def st_burn(p):
    p.fill(FLAME)


@glyph
def st_soak(p):
    p.fill([(x * 0.7 - 0.3, y * 0.7 + 0.22) for x, y in DROP])
    p.fill([(x * 0.5 + 0.46, y * 0.5 - 0.4) for x, y in DROP])


@glyph
def st_root(p):
    p.line(path((0, -0.9), ((0.06, -0.4), (-0.06, 0.0), (0, 0.3))), 0.26)
    for s in (-1, 1):
        p.line(path((0, -0.1), ((s * 0.3, 0.0), (s * 0.42, 0.4), (s * 0.82, 0.5))), 0.17)
        p.line(path((0, 0.2), ((s * 0.1, 0.5), (s * 0.3, 0.6), (s * 0.34, 0.9))), 0.14)


@glyph
def st_stun(p):
    p.fill(star(5, 0.56, 0.24, c=(-0.2, 0.16)))
    p.fill(star(5, 0.34, 0.14, c=(0.54, -0.44)))
    p.fill(star(4, 0.22, 0.07, c=(-0.54, -0.6)))


@glyph
def st_chill(p):
    el_frost(p)


@glyph
def st_poison(p):
    p.disc(0, -0.14, 0.68)
    p.fill([(-0.36, 0.2), (0.36, 0.2), (0.34, 0.82), (-0.34, 0.82)])
    for s in (-1, 1):
        p.disc(s * 0.27, -0.1, 0.19, 0)
    p.fill([(0, 0.14), (0.1, 0.34), (-0.1, 0.34)], 0)
    for x in (-0.12, 0.12):
        p.line([(x, 0.6), (x, 0.9)], 0.07, 0)


@glyph
def st_fear(p):
    p.fill(path((-0.66, 0.86), (-0.66, -0.2), ((-0.66, -1.08), (0.66, -1.08), (0.66, -0.2)), (0.66, 0.86), (0.34, 0.62), (0, 0.86), (-0.34, 0.62)))
    for s in (-1, 1):
        p.disc(s * 0.25, -0.24, 0.14, 0, 0.2)
    p.disc(0, 0.22, 0.13, 0, 0.19)


@glyph
def st_daze(p):
    kd_status(p)


@glyph
def st_sleep(p):
    p.line([(-0.82, -0.02), (-0.06, -0.02), (-0.82, 0.78), (-0.06, 0.78)], 0.17)
    p.line([(0.12, -0.78), (0.76, -0.78), (0.12, -0.14), (0.76, -0.14)], 0.14)


@glyph
def st_bleed(p):
    p.fill([(x * 0.82 + 0.1, y * 0.82 + 0.14) for x, y in DROP])
    p.line([(-0.86, -0.3), (-0.36, -0.82)], 0.14)
    p.line([(-0.72, 0.1), (-0.5, -0.12)], 0.12)


@glyph
def st_blind(p):
    el_mind(p)
    p.line([(-0.72, 0.72), (0.72, -0.72)], 0.34, 0)
    p.line([(-0.72, 0.72), (0.72, -0.72)], 0.15)


@glyph
def bondstone(p):
    p.fill([(0, -0.94), (0.6, -0.28), (0, 0.94), (-0.6, -0.28)])
    p.line([(-0.6, -0.28), (0, -0.04), (0.6, -0.28)], 0.08, 0)
    p.line([(0, -0.94), (0, -0.04), (0, 0.94)], 0.08, 0)
    p.line(path((-0.62, 0.22), ((-1.1, 0.56), (-0.4, 0.66), (-0.3, 0.64))), 0.1)
    p.line(path((0.62, 0.22), ((1.1, 0.56), (0.4, 0.66), (0.3, 0.64))), 0.1)


@glyph
def bait(p):
    for x, y in ((-0.36, 0.28), (0.34, 0.36), (-0.02, -0.12)):
        p.disc(x, y, 0.4, 0)
        p.disc(x, y, 0.33)
        p.disc(x - 0.1, y - 0.1, 0.08, 0)
    p.line(path((-0.02, -0.42), ((0.0, -0.64), (0.12, -0.8), (0.3, -0.86))), 0.1)
    p.fill(path((0.08, -0.66), ((0.3, -1.0), (0.66, -0.88), (0.76, -0.62)), ((0.5, -0.44), (0.22, -0.46), (0.08, -0.66))))


@glyph
def jump(p):
    p.line([(-0.56, -0.12), (0, -0.66), (0.56, -0.12)], 0.19)
    p.line([(-0.56, 0.42), (0, -0.12), (0.56, 0.42)], 0.19)
    p.line([(-0.4, 0.78), (0.4, 0.78)], 0.13)


@glyph
def dodge(p):
    p.line([(0.56, -0.02)] + arcpts((0.0, 0.0), 0.56, 0, -270), 0.17)
    p.fill([(0.3, -0.04), (0.56, 0.4), (0.84, -0.04)])
    p.line([(-0.86, 0.76), (-0.3, 0.76)], 0.11)
    p.line([(0.0, 0.76), (0.2, 0.76)], 0.11)


def person(p, pts, head, w=0.2):
    p.disc(head[0], head[1], 0.2)
    for l in pts:
        p.line(l, w)


@glyph
def crouch(p):
    person(p, [[(-0.04, -0.24), (-0.26, 0.24), (0.34, 0.3), (0.14, 0.82), (0.44, 0.82)], [(-0.26, 0.24), (-0.5, 0.82), (-0.76, 0.82)], [(-0.02, -0.18), (0.56, 0.0)]], (0.2, -0.54))


@glyph
def sprint(p):
    person(p, [[(0.08, -0.34), (-0.12, 0.18), (0.3, 0.42), (0.18, 0.88)], [(-0.12, 0.18), (-0.34, 0.54), (-0.82, 0.6)], [(-0.44, -0.2), (-0.06, -0.3), (0.3, 0.0), (0.64, -0.06)]], (0.34, -0.68))


@glyph
def lock(p):
    p.ring(0, 0, 0.52, 0.13)
    p.fill(ngon(4, 0.2))
    for i in range(4):
        p.line(spin([(0, -0.52), (0, -0.92)], i * math.pi / 2), 0.13)


@glyph
def ride(p):
    p.line(arcpts((0, -0.08), 0.62, 130, 410), 0.3)
    for a in (150, 210, 270, 330, 390):
        p.disc(math.cos(math.radians(a)) * 0.62, -0.08 + math.sin(math.radians(a)) * 0.62, 0.065, 0)


@glyph
def satchel(p):
    p.line(path((-0.42, -0.34), ((-0.42, -0.94), (0.42, -0.94), (0.42, -0.34))), 0.13)
    p.fill(path((-0.82, -0.36), (0.82, -0.36), (0.86, 0.66), ((0.84, 0.82), (0.74, 0.86), (0.6, 0.86)), (-0.6, 0.86), ((-0.74, 0.86), (-0.84, 0.82), (-0.86, 0.66))))
    p.line(path((-0.84, 0.02), ((-0.4, 0.34), (0.4, 0.34), (0.84, 0.02))), 0.09, 0)
    p.fill([(-0.14, 0.14), (0.14, 0.14), (0.14, 0.46), (-0.14, 0.46)], 0)
    p.disc(0, 0.3, 0.07)


@glyph
def talk(p):
    p.fill(path((-0.5, -0.74), (0.5, -0.74), ((0.82, -0.74), (0.9, -0.6), (0.9, -0.36)), (0.9, 0.1), ((0.9, 0.36), (0.76, 0.46), (0.5, 0.46)),
                (-0.02, 0.46), (-0.52, 0.86), (-0.42, 0.46), (-0.5, 0.46), ((-0.82, 0.46), (-0.9, 0.3), (-0.9, 0.1)), (-0.9, -0.36),
                ((-0.9, -0.62), (-0.78, -0.74), (-0.5, -0.74))))
    for x in (-0.38, 0, 0.38):
        p.disc(x, -0.14, 0.11, 0)


@glyph
def hand(p):
    for x, top in ((-0.3, -0.34), (-0.04, -0.82), (0.24, -0.68), (0.52, -0.42)):
        p.line([(x, top), (x, 0.3)], 0.22)
    p.fill(path((-0.4, 0.0), (0.63, 0.0), (0.63, 0.36), ((0.63, 0.7), (0.4, 0.92), (0.1, 0.92)), (-0.04, 0.92), ((-0.3, 0.9), (-0.42, 0.72), (-0.56, 0.5)), (-0.4, 0.2)))
    p.line([(-0.72, 0.14), (-0.42, 0.42)], 0.24)
    for x in (-0.17, 0.1, 0.38):
        p.line([(x, -0.3), (x, 0.14)], 0.05, 0)


@glyph
def hammer(p):
    p.line([(-0.68, 0.72), (0.14, -0.1)], 0.19)
    p.fill([(-0.1, -0.64), (0.3, -0.92), (0.58, -0.66), (0.94, -0.34), (0.66, 0.0), (0.4, -0.24), (0.2, -0.3), (0.08, -0.38)])


@glyph
def campfire(p):
    p.fill([(x * 0.66, y * 0.66 - 0.24) for x, y in FLAME])
    p.fill([(x * 0.27, y * 0.27 + 0.06) for x, y in FLAME], 0)
    p.line([(-0.72, 0.56), (0.72, 0.86)], 0.17)
    p.line([(0.72, 0.56), (-0.72, 0.86)], 0.17)


@glyph
def chest(p):
    p.fill(path((-0.84, -0.16), ((-0.84, -0.86), (0.84, -0.86), (0.84, -0.16))))
    p.fill([(-0.84, -0.04), (0.84, -0.04), (0.84, 0.76), (-0.84, 0.76)])
    p.fill([(-0.16, -0.22), (0.16, -0.22), (0.16, 0.24), (-0.16, 0.24)], 0)
    p.fill([(-0.08, -0.16), (0.08, -0.16), (0.08, 0.16), (-0.08, 0.16)])


@glyph
def altar(p):
    p.fill([(-0.24, -0.5), (0, -0.94), (0.24, -0.5), (0.2, 0.34), (-0.2, 0.34)])
    p.fill([(-0.56, 0.42), (0.56, 0.42), (0.56, 0.62), (-0.56, 0.62)])
    p.fill([(-0.82, 0.68), (0.82, 0.68), (0.82, 0.88), (-0.82, 0.88)])
    p.fill(ngon(4, 0.13, c=(0, -0.2)), 0)
    for s in (-1, 1):
        p.fill(star(4, 0.22, 0.06, c=(s * 0.64, -0.26)))


@glyph
def gather(p):
    for a, s in ((-0.7, 0.8), (0, 1.0), (0.7, 0.8)):
        leaf = path((0, 0), ((0.34 * s, -0.3 * s), (0.28 * s, -0.8 * s), (0, -1.14 * s)), ((-0.28 * s, -0.8 * s), (-0.34 * s, -0.3 * s), (0, 0)))
        p.fill(spin(leaf, a, (0, 0.34)))
        p.line(spin([(0, 0), (0, -0.7 * s)], a, (0, 0.34)), 0.05, 0)
    p.line([(-0.5, 0.56), (0.5, 0.56)], 0.14)
    p.line([(0, 0.4), (0, 0.9)], 0.14)


@glyph
def axe(p):
    p.line([(-0.66, 0.84), (0.3, -0.6)], 0.17)
    p.fill(path((0.02, -0.56), (0.34, -0.88), ((0.8, -0.8), (0.94, -0.4), (0.86, 0.04)), ((0.64, -0.2), (0.44, -0.24), (0.24, -0.2))))


@glyph
def pick(p):
    p.line([(-0.64, 0.84), (0.28, -0.42)], 0.17)
    p.fill(path((-0.7, -0.74), ((-0.1, -1.02), (0.64, -0.72), (0.86, 0.14)), ((0.46, -0.3), (-0.04, -0.62), (-0.7, -0.74))))


@glyph
def heart(p):
    p.fill(HEART)


@glyph
def stamina(p):
    p.fill([(0.12, -0.92), (-0.5, 0.1), (-0.06, 0.1), (-0.14, 0.92), (0.52, -0.14), (0.08, -0.14), (0.42, -0.92)])


@glyph
def food(p):
    p.disc(0.24, -0.24, 0.6)
    p.line([(-0.06, 0.08), (-0.56, 0.56)], 0.24)
    p.disc(-0.72, 0.52, 0.19)
    p.disc(-0.52, 0.72, 0.19)
    p.disc(0.4, -0.42, 0.12, 0)


@glyph
def scroll(p):
    p.fill([(-0.6, -0.68), (0.62, -0.68), (0.62, 0.62), (-0.6, 0.62)])
    p.line([(-0.72, -0.72), (0.66, -0.72)], 0.24)
    p.line([(-0.62, 0.74), (0.76, 0.74)], 0.24)
    for y in (-0.3, 0.02, 0.34):
        p.line([(-0.34, y), (0.36, y)], 0.1, 0)


@glyph
def check(p):
    p.line([(-0.7, 0.04), (-0.22, 0.52), (0.72, -0.5)], 0.24)


@glyph
def cross(p):
    p.line([(-0.56, -0.56), (0.56, 0.56)], 0.2)
    p.line([(0.56, -0.56), (-0.56, 0.56)], 0.2)


@glyph
def back(p):
    p.line([(0.3, -0.66), (-0.36, 0), (0.3, 0.66)], 0.2)


@glyph
def next(p):
    p.line([(-0.3, -0.66), (0.36, 0), (-0.3, 0.66)], 0.2)


@glyph
def down(p):
    p.line([(-0.56, -0.24), (0, 0.32), (0.56, -0.24)], 0.2)


@glyph
def diamond(p):
    p.fill(ngon(4, 0.86))


@glyph
def star5(p):
    p.fill(star(5, 0.94, 0.42))


@glyph
def levelup(p):
    p.fill(star(4, 0.96, 0.3))
    p.fill(star(4, 0.4, 0.16, a0=-math.pi / 4))
    p.disc(0, 0, 0.16, 0)


@glyph
def paw(p):
    p.fill(path((0, -0.04), ((0.34, -0.04), (0.66, 0.44), (0.54, 0.7)), ((0.42, 0.94), (0.18, 0.74), (0, 0.74)),
                ((-0.18, 0.74), (-0.42, 0.94), (-0.54, 0.7)), ((-0.66, 0.44), (-0.34, -0.04), (0, -0.04))))
    for x, y in ((-0.68, -0.14), (-0.27, -0.58), (0.27, -0.58), (0.68, -0.14)):
        p.disc(x, y, 0.19, ry=0.25)


@glyph
def book(p):
    for s in (-1, 1):
        p.fill(path((s * 0.05, -0.46), ((s * 0.3, -0.76), (s * 0.66, -0.76), (s * 0.92, -0.62)), (s * 0.92, 0.6),
                    ((s * 0.66, 0.48), (s * 0.3, 0.5), (s * 0.05, 0.78))))
        for y in (-0.3, -0.02, 0.26):
            p.line([(s * 0.26, y), (s * 0.68, y - 0.06)], 0.07, 0)


@glyph
def build(p):
    p.fill([(0, -0.9), (0.94, -0.06), (0.66, -0.06), (0.66, 0.84), (-0.66, 0.84), (-0.66, -0.06), (-0.94, -0.06)])
    p.fill(path((-0.2, 0.84), (-0.2, 0.34), ((-0.2, 0.04), (0.2, 0.04), (0.2, 0.34)), (0.2, 0.84)), 0)


@glyph
def map(p):
    p.fill([(-0.9, -0.62), (-0.32, -0.82), (-0.32, 0.62), (-0.9, 0.82)])
    p.fill([(-0.24, -0.82), (0.26, -0.62), (0.26, 0.82), (-0.24, 0.62)])
    p.fill([(0.34, -0.62), (0.9, -0.82), (0.9, 0.62), (0.34, 0.82)])
    p.line([(-0.68, 0.3), (-0.44, 0.06), (-0.1, 0.18), (0.1, -0.14)], 0.07, 0)
    p.disc(0.62, -0.18, 0.13, 0)


@glyph
def coop(p):
    for x, y, s in ((0.38, -0.2, 0.84), (-0.3, 0.0, 1.0)):
        p.disc(x, y - 0.36 * s, 0.3 * s, 0)
        p.fill(path((x - 0.62 * s, y + 0.84 * s), ((x - 0.56 * s, y - 0.1 * s), (x + 0.56 * s, y - 0.1 * s), (x + 0.62 * s, y + 0.84 * s))), 0)
        p.disc(x, y - 0.36 * s, 0.24 * s)
        p.fill(path((x - 0.54 * s, y + 0.8 * s), ((x - 0.48 * s, y - 0.02 * s), (x + 0.48 * s, y - 0.02 * s), (x + 0.54 * s, y + 0.8 * s))))


@glyph
def gear(p):
    pts = []
    for i in range(8):
        a = i * math.tau / 8
        pts += [(math.cos(a + d) * r, math.sin(a + d) * r) for d, r in ((-0.25, 0.66), (-0.16, 0.92), (0.16, 0.92), (0.25, 0.66))]
    p.fill(pts)
    p.disc(0, 0, 0.3, 0)


@glyph
def pin(p):
    p.fill(path((0, 0.94), ((-0.2, 0.5), (-0.64, 0.08), (-0.64, -0.32)), ((-0.64, -1.14), (0.64, -1.14), (0.64, -0.32)), ((0.64, 0.08), (0.2, 0.5), (0, 0.94))))
    p.disc(0, -0.32, 0.24, 0)


@glyph
def wx_clear(p):
    p.disc(0, 0, 0.42)
    for i in range(8):
        p.line(spin([(0, -0.66), (0, -0.88)], i * math.pi / 4), 0.14)


@glyph
def wx_night(p):
    p.disc(-0.06, 0.04, 0.78)
    p.disc(0.32, -0.22, 0.64, 0)


def cloud(p, y=0.0):
    for x, cy, r in ((-0.46, 0.16, 0.34), (0.02, -0.06, 0.48), (0.5, 0.18, 0.32)):
        p.disc(x, cy + y, r)
    p.fill([(-0.46, 0.14 + y), (0.5, 0.14 + y), (0.5, 0.5 + y), (-0.46, 0.5 + y)])


@glyph
def wx_cloud(p):
    cloud(p)


@glyph
def wx_rain(p):
    cloud(p, -0.3)
    for x in (-0.42, 0.04, 0.5):
        p.line([(x, 0.44), (x - 0.16, 0.84)], 0.13)


@glyph
def wx_storm(p):
    cloud(p, -0.3)
    p.fill([(0.08, 0.14), (-0.3, 0.64), (-0.02, 0.62), (-0.12, 0.96), (0.34, 0.42), (0.06, 0.44), (0.3, 0.14)])


@glyph
def wx_fog(p):
    for y, a, b in ((-0.5, -0.5, 0.72), (-0.16, -0.84, 0.5), (0.18, -0.62, 0.84), (0.52, -0.8, 0.42)):
        p.line([(a, y), (b, y)], 0.14)


@glyph
def wx_snow(p):
    cloud(p, -0.3)
    for x, y in ((-0.42, 0.52), (0.04, 0.76), (0.5, 0.52)):
        p.fill(star(6, 0.17, 0.07, c=(x, y)))


@glyph
def wx_sandstorm(p):
    el_gale(p)
    for x, y in ((0.56, 0.36), (0.8, 0.64), (-0.7, 0.72), (-0.4, -0.66)):
        p.disc(x, y, 0.08)


@glyph
def wx_ashfall(p):
    cloud(p, -0.3)
    for x, y in ((-0.5, 0.46), (-0.16, 0.72), (0.18, 0.46), (0.5, 0.74), (-0.46, 0.86), (0.56, 0.42)):
        p.disc(x, y, 0.09)


@glyph
def wx_aurora(p):
    for o, h in ((-0.5, 0.0), (0.02, -0.2), (0.54, 0.08)):
        p.line(path((o - 0.1, -0.74 + h), ((o + 0.3, -0.3), (o - 0.3, 0.2), (o + 0.1, 0.72 + h))), 0.2)


# ---------------------------------------------------------------- items (coloured)
def hexc(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def shade(c, k):
    c = hexc(c) if isinstance(c, str) else c
    if k >= 0:
        return tuple(int(v + (255 - v) * k) for v in c[:3]) + (255,)
    return tuple(int(v * (1 + k)) for v in c[:3]) + (255,)


class Paint(Pen):
    def __init__(self):
        super().__init__("RGBA")


def gem(p, c, cx=0, cy=0, s=1.0, n=6):
    o = [(cx + x * s, cy + y * s) for x, y in [(0, -0.9), (0.62, -0.42), (0.62, 0.38), (0, 0.9), (-0.62, 0.38), (-0.62, -0.42)]]
    p.fill(o, shade(c, -0.12))
    i = [(cx + x * s, cy + y * s) for x, y in [(0, -0.46), (0.3, -0.22), (0.3, 0.2), (0, 0.46), (-0.3, 0.2), (-0.3, -0.22)]]
    p.fill([o[0], o[1], i[1], i[0]], shade(c, 0.34))
    p.fill([o[0], o[5], i[5], i[0]], shade(c, 0.55))
    p.fill([o[5], o[4], i[4], i[5]], shade(c, 0.12))
    p.fill([o[3], o[2], i[2], i[3]], shade(c, -0.34))
    p.fill([o[3], o[4], i[4], i[3]], shade(c, -0.22))
    p.fill(i, shade(c, 0.08))


def orb(p, c, x=0, y=0, r=0.76):
    p.disc(x, y, r, shade(c, -0.3))
    p.disc(x - r * 0.07, y - r * 0.09, r * 0.86, shade(c, 0.0))
    p.disc(x - r * 0.22, y - r * 0.26, r * 0.46, shade(c, 0.22))
    p.disc(x - r * 0.36, y - r * 0.4, r * 0.17, shade(c, 0.75))


def emblem(p, name, c, s=0.44, dx=0.0, dy=0.04):
    q = Pen()
    G[name](q)
    m = q.im.resize((int(BIG * s), int(BIG * s)), Image.LANCZOS)
    at = (int(BIG * (0.5 + dx / 2) - m.width / 2), int(BIG * (0.5 + dy / 2) - m.height / 2))
    p.im.paste(Image.new("RGBA", m.size, c), at, m)
    p.d = ImageDraw.Draw(p.im)


def leaf(p, x, y, a, s, c):
    o = path((0, 0), ((0.42 * s, -0.2 * s), (0.34 * s, -0.8 * s), (0, -1.0 * s)), ((-0.34 * s, -0.8 * s), (-0.42 * s, -0.2 * s), (0, 0)))
    p.fill(spin(o, a, (x, y)), shade(c, 0))
    p.line(spin([(0, -0.08 * s), (0, -0.72 * s)], a, (x, y)), 0.06, shade(c, -0.35))


def it_wood(p):
    for y, x in ((0.34, -0.1), (-0.24, 0.12)):
        p.line([(x - 0.56, y + 0.14), (x + 0.46, y - 0.12)], 0.46, hexc("#8a5a34"))
        p.disc(x + 0.46, y - 0.12, 0.23, hexc("#d9ab6c"))
        p.disc(x + 0.46, y - 0.12, 0.13, hexc("#b07f4a"))
        p.disc(x + 0.46, y - 0.12, 0.06, hexc("#d9ab6c"))
        p.line([(x - 0.46, y + 0.04), (x + 0.1, y - 0.1)], 0.07, hexc("#a9744a"))


def rock(p, c, o=(0, 0), s=1.0):
    q = [(o[0] + x * s, o[1] + y * s) for x, y in [(-0.7, 0.1), (-0.36, -0.54), (0.26, -0.68), (0.74, -0.18), (0.72, 0.42), (0.2, 0.68), (-0.5, 0.6)]]
    p.fill(q, shade(c, -0.1))
    p.fill([q[0], q[1], q[2], (o[0] + 0.02 * s, o[1] - 0.06 * s)], shade(c, 0.32))
    p.fill([q[2], q[3], q[4], (o[0] + 0.02 * s, o[1] - 0.06 * s)], shade(c, 0.05))
    p.fill([(o[0] + 0.02 * s, o[1] - 0.06 * s), q[4], q[5], q[6]], shade(c, -0.3))


def it_stone(p):
    rock(p, "#9aa0a6", (-0.08, -0.04), 1.05)
    rock(p, "#b4b0a4", (0.42, 0.44), 0.52)


def bundle(p, c, tie):
    for i, a in enumerate((-0.5, -0.25, 0, 0.25, 0.5)):
        p.line(spin([(0, -0.82), (0, 0.0)], a, (0, 0.18)), 0.13, shade(c, 0.2 if i % 2 else -0.08))
        p.line(spin([(0, 0.0), (0, 0.62)], -a * 0.8, (0, 0.18)), 0.13, shade(c, -0.15))
    p.line([(-0.3, 0.2), (0.3, 0.2)], 0.2, hexc(tie))


def it_fibre(p):
    bundle(p, "#9fbf63", "#8a5a34")


def it_ore(p):
    rock(p, "#77727a", (0, 0), 1.1)
    for x, y, r in ((-0.26, -0.22, 0.19), (0.28, 0.14, 0.24), (-0.2, 0.34, 0.13), (0.3, -0.36, 0.1)):
        p.fill(ngon(5, r, c=(x, y)), hexc("#f0a94e"))
        p.fill(ngon(5, r * 0.5, c=(x - 0.04, y - 0.05)), hexc("#ffdd99"))


def crystals(p, c):
    for x, y, a, s in ((-0.34, 0.2, -0.45, 0.72), (0.38, 0.24, 0.5, 0.66), (0.0, 0.0, 0.04, 1.0)):
        o = spin([(0, -0.86 * s), (0.25 * s, -0.46 * s), (0.22 * s, 0.56 * s), (-0.22 * s, 0.56 * s), (-0.25 * s, -0.46 * s)], a, (x, y))
        p.fill(o, shade(c, -0.05))
        p.fill([o[0], o[4], o[3], spin([(0, 0.56 * s)], a, (x, y))[0]], shade(c, 0.45))
    p.fill(ngon(6, 0.5, c=(0, 0.66), sy=0.4), hexc("#6b6670"))


def it_crystal(p):
    crystals(p, "#6fc7e8")


def it_ingot(p):
    for ox, oy in ((-0.18, 0.3), (0.16, -0.18)):
        p.fill([(ox - 0.66, oy + 0.24), (ox - 0.4, oy - 0.2), (ox + 0.4, oy - 0.2), (ox + 0.66, oy + 0.24)], hexc("#aab6c2"))
        p.fill([(ox - 0.4, oy - 0.2), (ox + 0.4, oy - 0.2), (ox + 0.32, oy - 0.04), (ox - 0.32, oy - 0.04)], hexc("#eef4f8"))
        p.fill([(ox - 0.66, oy + 0.24), (ox + 0.66, oy + 0.24), (ox + 0.62, oy + 0.38), (ox - 0.62, oy + 0.38)], hexc("#6f7c8a"))


def it_cloth(p):
    p.fill([(-0.72, -0.32), (0.5, -0.32), (0.5, 0.5), (-0.72, 0.5)], hexc("#d8c49a"))
    p.disc(0.5, 0.09, 0.26, hexc("#c4ac7e"), 0.41)
    p.disc(0.5, 0.09, 0.13, hexc("#8d7550"), 0.2)
    for x in (-0.48, -0.3):
        p.line([(x, -0.32), (x, 0.5)], 0.08, hexc("#a8584a"))
    p.line([(-0.72, -0.32), (0.46, -0.32)], 0.07, hexc("#efe0bc"))


def it_sweet_berry(p):
    for x, y in ((-0.34, 0.22), (0.32, 0.32), (0.04, -0.14)):
        orb(p, "#d9435c", x, y, 0.38)
    leaf(p, 0.02, -0.46, 0.9, 0.56, "#6fae45")
    leaf(p, 0.02, -0.46, -0.8, 0.42, "#86c258")


def it_ember_pepper(p):
    p.fill(path((0.14, -0.46), ((0.7, -0.36), (0.66, 0.44), (-0.56, 0.86)), ((0.0, 0.34), (-0.16, -0.1), (0.14, -0.46))), hexc("#e2502e"))
    p.line(path((0.3, -0.26), ((0.44, 0.1), (0.24, 0.36), (0.0, 0.52))), 0.09, hexc("#ffa066"))
    p.line(path((0.26, -0.48), ((0.24, -0.68), (0.36, -0.82), (0.54, -0.86))), 0.13, hexc("#5f9a3c"))
    p.disc(0.26, -0.44, 0.17, hexc("#6fae45"), 0.11)


def fish(p, c):
    p.fill(path((-0.5, 0), ((-0.2, -0.52), (0.5, -0.46), (0.86, 0.0)), ((0.5, 0.46), (-0.2, 0.52), (-0.5, 0))), shade(c, 0))
    p.fill([(-0.44, 0), (-0.9, -0.4), (-0.76, 0), (-0.9, 0.4)], shade(c, -0.25))
    p.fill(path((-0.24, 0.14), ((0.1, 0.4), (0.5, 0.32), (0.8, 0.06)), ((0.4, 0.14), (0.0, 0.18), (-0.24, 0.14))), shade(c, 0.5))
    p.disc(0.54, -0.1, 0.09, hexc("#20303a"))
    p.line(arcpts((0.14, 0), 0.26, -50, 50, 12), 0.06, shade(c, -0.3))


def it_river_minnow(p):
    fish(p, "#6fa8c4")


def it_honey_comb(p):
    for x, y in ((-0.3, -0.26), (0.3, -0.26), (0.0, 0.26)):
        p.fill(ngon(6, 0.35, c=(x, y)), hexc("#d98e1c"))
        p.fill(ngon(6, 0.23, c=(x, y)), hexc("#ffcb45"))
        p.disc(x - 0.07, y - 0.08, 0.06, hexc("#fff0b0"))


def it_salt_lick(p):
    p.fill([(-0.66, -0.14), (0.0, -0.46), (0.66, -0.14), (0.0, 0.18)], hexc("#fbf7f0"))
    p.fill([(-0.66, -0.14), (0.0, 0.18), (0.0, 0.72), (-0.66, 0.38)], hexc("#e4d8cc"))
    p.fill([(0.66, -0.14), (0.0, 0.18), (0.0, 0.72), (0.66, 0.38)], hexc("#c4b4aa"))
    for x, y in ((-0.1, -0.2), (0.24, -0.1), (-0.36, 0.2)):
        p.fill(ngon(4, 0.08, c=(x, y)), hexc("#f0b4a8"))


def mush(p, c, x, y, s):
    p.line([(x, y), (x + 0.05 * s, y + 0.62 * s)], 0.24 * s, hexc("#d8e8d8"))
    p.fill(path((x - 0.54 * s, y + 0.06 * s), ((x - 0.5 * s, y - 0.66 * s), (x + 0.5 * s, y - 0.66 * s), (x + 0.54 * s, y + 0.06 * s)), ((x + 0.2 * s, y - 0.06 * s), (x - 0.2 * s, y - 0.06 * s), (x - 0.54 * s, y + 0.06 * s))), shade(c, 0))
    for dx, dy, r in ((-0.2, -0.26, 0.09), (0.18, -0.34, 0.07), (0.28, -0.12, 0.05)):
        p.disc(x + dx * s, y + dy * s, r * s, shade(c, 0.7))


def it_glow_mushroom(p):
    mush(p, "#35b8a4", 0.3, 0.24, 0.72)
    mush(p, "#4fd8c8", -0.16, -0.08, 1.12)


def meat(p, c):
    p.line([(-0.1, 0.1), (-0.6, 0.6)], 0.2, hexc("#f0e6d0"))
    p.disc(-0.74, 0.58, 0.15, hexc("#f0e6d0"))
    p.disc(-0.58, 0.74, 0.15, hexc("#f0e6d0"))
    orb(p, c, 0.2, -0.2, 0.62)


def it_raw_meat(p):
    meat(p, "#d0606a")


def basket(p, c, rim):
    p.fill(path((-0.62, -0.1), (0.62, -0.1), ((0.6, 0.5), (0.42, 0.8), (0.0, 0.8)), ((-0.42, 0.8), (-0.6, 0.5), (-0.62, -0.1))), shade(c, 0))
    for y in (0.14, 0.38, 0.6):
        p.line(path((-0.56 + y * 0.18, y), ((-0.2, y + 0.1), (0.2, y + 0.1), (0.56 - y * 0.18, y))), 0.07, shade(c, -0.3))
    for x in (-0.32, 0.0, 0.32):
        p.line([(x, -0.06), (x * 0.72, 0.76)], 0.06, shade(c, 0.3))
    p.fill(path((-0.7, -0.12), ((-0.4, -0.3), (0.4, -0.3), (0.7, -0.12)), ((0.4, 0.08), (-0.4, 0.08), (-0.7, -0.12))), hexc(rim))


def it_reed_lure(p):
    p.line(path((-0.5, -0.14), ((-0.5, -0.96), (0.5, -0.96), (0.5, -0.14))), 0.1, hexc("#8d7550"))
    basket(p, "#b9a05e", "#6fa8c4")
    leaf(p, -0.1, -0.16, -0.4, 0.6, "#6fae45")
    leaf(p, 0.12, -0.16, 0.5, 0.52, "#86c258")


def it_deep_lure(p):
    p.line([(0.0, -0.94), (0.0, -0.2)], 0.09, hexc("#d8c49a"))
    p.disc(0.0, -0.84, 0.15, hexc("#d8c49a"), 0.15)
    basket(p, "#4f7f96", "#fbf7f0")
    p.disc(0.0, -0.16, 0.2, hexc("#fff4e4"))
    p.disc(-0.06, -0.21, 0.07, hexc("#ffffff"))


def it_lantern_lure(p):
    p.line(path((-0.3, -0.52), ((-0.3, -0.98), (0.3, -0.98), (0.3, -0.52))), 0.09, hexc("#5a4632"))
    p.fill([(-0.46, -0.52), (0.46, -0.52), (0.3, -0.3), (-0.3, -0.3)], hexc("#7a5a38"))
    p.fill([(-0.34, -0.32), (0.34, -0.32), (0.46, 0.44), (-0.46, 0.44)], hexc("#4fd8c8"))
    p.disc(0.0, 0.1, 0.24, hexc("#d8fff4"))
    p.line([(0.0, -0.32), (0.0, 0.44)], 0.06, hexc("#3a5a58"))
    p.fill([(-0.54, 0.42), (0.54, 0.42), (0.44, 0.68), (-0.44, 0.68)], hexc("#7a5a38"))


def flask(p, c, neck="#d8e4e8", cork="#9a6a42"):
    p.fill([(-0.17, -0.68), (0.17, -0.68), (0.17, -0.28), (-0.17, -0.28)], hexc(neck))
    p.disc(0, 0.22, 0.58, hexc(neck))
    p.disc(0, 0.25, 0.47, shade(c, 0))
    p.fill([(-0.47, 0.05), (0.47, 0.05), (0.47, 0.24), (-0.47, 0.24)], shade(c, 0.28))
    p.disc(-0.2, 0.1, 0.12, shade(c, 0.65), 0.18)
    p.fill([(-0.22, -0.9), (0.22, -0.9), (0.19, -0.66), (-0.19, -0.66)], hexc(cork))
    p.line([(-0.22, -0.62), (0.22, -0.62)], 0.09, hexc("#f4f0e4"))


def it_storm_nectar(p):
    flask(p, "#e8c62e")
    emblem(p, "el:volt", hexc("#5a3a90"), 0.34, 0, 0.3)


def melon(p, rind, flesh):
    p.fill(path((-0.86, -0.2), (0.86, -0.2), ((0.8, 0.9), (-0.8, 0.9), (-0.86, -0.2))), hexc(rind))
    p.fill(path((-0.68, -0.2), (0.68, -0.2), ((0.62, 0.66), (-0.62, 0.66), (-0.68, -0.2))), hexc(flesh))
    for x, y in ((-0.32, 0.04), (0.04, 0.2), (0.36, 0.02)):
        p.disc(x, y, 0.06, hexc("#3a5a70"), 0.09)


def it_frost_melon(p):
    melon(p, "#4a9a86", "#c8f0f4")
    emblem(p, "el:frost", hexc("#e8fbff"), 0.34, 0.26, -0.48)


def it_bitter_root(p):
    p.fill(path((-0.34, -0.22), ((0.0, -0.46), (0.46, -0.3), (0.38, 0.04)), ((0.3, 0.4), (0.08, 0.56), (0.3, 0.9)), ((-0.1, 0.7), (-0.4, 0.34), (-0.34, -0.22))), hexc("#b89a6c"))
    p.line([(-0.14, 0.0), (0.08, 0.02)], 0.06, hexc("#8a6e48"))
    p.line([(-0.04, 0.24), (0.2, 0.2)], 0.06, hexc("#8a6e48"))
    leaf(p, 0.04, -0.32, -0.5, 0.56, "#5f8a44")
    leaf(p, 0.04, -0.32, 0.44, 0.62, "#76a052")


def it_sun_dates(p):
    for x, y, a in ((-0.3, 0.3, -0.35), (0.34, 0.24, 0.4), (0.02, -0.1, 0.05)):
        p.fill(spin([(math.cos(t / 20 * math.tau) * 0.24, math.sin(t / 20 * math.tau) * 0.42) for t in range(20)], a, (x, y)), hexc("#c0702a"))
        p.line(spin([(-0.08, -0.2), (-0.1, 0.14)], a, (x, y)), 0.09, hexc("#f0b060"))
    p.line(path((0.02, -0.5), ((0.0, -0.66), (0.14, -0.8), (0.3, -0.82))), 0.11, hexc("#7a9a3c"))


def it_pearl_clam(p):
    p.fill(path((-0.86, 0.16), ((-0.8, -0.86), (0.8, -0.86), (0.86, 0.16))), hexc("#c89a8c"))
    for a in (-60, -30, 0, 30, 60):
        p.line(spin([(0, -0.6), (0, 0.04)], math.radians(a), (0, 0.16)), 0.07, hexc("#e8c4b4"))
    p.fill(path((-0.86, 0.22), (0.86, 0.22), ((0.6, 0.86), (-0.6, 0.86), (-0.86, 0.22))), hexc("#a87a70"))
    orb(p, "#e8ecf4", 0, 0.16, 0.3)


def it_crystal_sugar(p):
    for x, y, s in ((-0.3, 0.26, 0.4), (0.34, 0.22, 0.36), (0.02, -0.22, 0.46)):
        gem(p, "#f4c8e8", x, y, s)


def it_dream_petal(p):
    for i in range(5):
        leaf(p, 0, 0.02, i * math.tau / 5, 0.82, "#c896e8" if i % 2 else "#e0b0f0")
    orb(p, "#ffe08a", 0, 0.02, 0.22)


def stone_tier(p, c, rim):
    p.line(path((-0.62, 0.3), ((-0.9, 0.74), (0.9, 0.74), (0.62, 0.3))), 0.13, hexc(rim))
    gem(p, c, 0, -0.08, 0.94)


def it_stone_rough(p):
    stone_tier(p, "#8fa8b0", "#8a6a48")


def it_stone_carved(p):
    stone_tier(p, "#4fc4a8", "#b8863c")


def it_stone_runed(p):
    stone_tier(p, "#5a86e0", "#d8b060")
    emblem(p, "el:lumen", hexc("#eaf4ff"), 0.3, 0, -0.08)


def it_stone_firstborn(p):
    stone_tier(p, "#e8a838", "#ffe6a0")
    emblem(p, "el:mind", hexc("#fff8e0"), 0.34, 0, -0.08)


def jar(p, c, mark="kind:heal"):
    p.fill(path((-0.6, -0.24), (0.6, -0.24), ((0.74, 0.2), (0.7, 0.8), (0.46, 0.82)), (-0.46, 0.82), ((-0.7, 0.8), (-0.74, 0.2), (-0.6, -0.24))), shade(c, 0))
    p.fill([(-0.5, -0.62), (0.5, -0.62), (0.5, -0.26), (-0.5, -0.26)], hexc("#b88a52"))
    p.line([(-0.5, -0.54), (0.5, -0.54)], 0.1, hexc("#d8ae72"))
    p.disc(0, 0.3, 0.36, hexc("#f4efe0"))
    emblem(p, mark, shade(c, -0.15), 0.28, 0, 0.3)


def it_salve(p):
    jar(p, "#6aaa62")


def it_deep_salve(p):
    jar(p, "#3a86a0")


def it_wake_draught(p):
    flask(p, "#e88a3a")
    emblem(p, "wx:clear", hexc("#fff4c8"), 0.34, 0, 0.3)


def it_clear_tonic(p):
    flask(p, "#7ad0e0")
    emblem(p, "el:lumen", hexc("#ffffff"), 0.3, 0, 0.3)


def bowl(p, c, inner):
    p.fill(path((-0.88, -0.02), (0.88, -0.02), ((0.82, 0.92), (-0.82, 0.92), (-0.88, -0.02))), shade(c, 0))
    p.disc(0, -0.02, 0.88, shade(c, 0.3), 0.26)
    p.disc(0, -0.02, 0.72, hexc(inner), 0.18)
    for x in (-0.28, 0.14):
        p.line(path((x, -0.34), ((x - 0.18, -0.52), (x + 0.18, -0.64), (x, -0.86))), 0.09, hexc("#f4f0e4", 200))


def it_berry_mash(p):
    bowl(p, "#a8784c", "#c84664")
    for x in (-0.34, 0.06, 0.4):
        orb(p, "#e05a74", x, -0.06, 0.13)


def it_trail_stew(p):
    bowl(p, "#6a7078", "#b86a30")
    for x, c in ((-0.34, "#f0a040"), (0.04, "#88b048"), (0.38, "#e8d090")):
        p.disc(x, -0.04, 0.13, hexc(c), 0.09)


def it_roast(p):
    meat(p, "#a85a2c")
    p.line([(0.0, -0.44), (0.44, 0.0)], 0.09, hexc("#6a3418"))
    p.line([(-0.14, -0.22), (0.22, 0.14)], 0.09, hexc("#6a3418"))


def tool(p, head):
    p.line([(-0.66, 0.78), (0.26, -0.44)], 0.2, hexc("#9a6a40"))
    q = Pen()
    if head == "axe":
        q.fill(path((0.02, -0.56), (0.34, -0.88), ((0.8, -0.8), (0.94, -0.4), (0.86, 0.04)), ((0.64, -0.2), (0.44, -0.24), (0.24, -0.2))))
    else:
        q.fill(path((-0.7, -0.74), ((-0.1, -1.02), (0.64, -0.72), (0.86, 0.14)), ((0.46, -0.3), (-0.04, -0.62), (-0.7, -0.74))))
    p.im.paste(Image.new("RGBA", q.im.size, hexc("#b4c0ca")), (0, 0), q.im)
    p.d = ImageDraw.Draw(p.im)
    p.line([(0.1, -0.22), (0.34, -0.52)], 0.24, hexc("#c89a50"))


def it_axe(p):
    tool(p, "axe")


def it_pick(p):
    tool(p, "pick")


def it_glider(p):
    p.fill(path((0, -0.66), ((0.5, -0.66), (0.92, -0.3), (0.94, 0.26)), (0.5, 0.02), (0, 0.3), (-0.5, 0.02), (-0.94, 0.26), ((-0.92, -0.3), (-0.5, -0.66), (0, -0.66))), hexc("#d86a4a"))
    for x in (-0.5, 0, 0.5):
        p.line([(0, -0.66), (x, 0.02 if x else 0.3)], 0.06, hexc("#f4d8a8"))
    p.line([(-0.5, 0.06), (0, 0.78), (0.5, 0.06)], 0.06, hexc("#e8e0c8"))
    p.line([(-0.18, 0.78), (0.18, 0.78)], 0.12, hexc("#9a6a40"))


def it_lantern(p):
    p.ring(0, -0.68, 0.24, 0.1, hexc("#c89a50"))
    p.fill([(-0.56, -0.34), (0.56, -0.34), (0.32, -0.54), (-0.32, -0.54)], hexc("#b8863c"))
    p.fill([(-0.42, -0.32), (0.42, -0.32), (0.5, 0.64), (-0.5, 0.64)], hexc("#ffd870"))
    p.fill([(x * 0.36, y * 0.36 + 0.16) for x, y in FLAME], hexc("#ff8a30"))
    for x in (-0.44, 0.44):
        p.line([(x, -0.32), (x * 1.14, 0.64)], 0.11, hexc("#8a6430"))
    p.fill([(-0.62, 0.64), (0.62, 0.64), (0.62, 0.84), (-0.62, 0.84)], hexc("#b8863c"))


def it_saddle(p):
    p.fill(path((-0.84, -0.3), ((-0.4, 0.04), (0.2, 0.0), (0.56, -0.56)), ((0.82, -0.5), (0.9, -0.2), (0.84, 0.3)), ((0.4, 0.5), (-0.4, 0.5), (-0.78, 0.26))), hexc("#8a5030"))
    p.fill([(-0.3, 0.2), (0.34, 0.2), (0.26, 0.66), (-0.22, 0.66)], hexc("#a86a40"))
    p.line([(0.02, 0.62), (0.02, 0.74)], 0.08, hexc("#d8b060"))
    p.ring(0.02, 0.82, 0.12, 0.08, hexc("#d8b060"))
    p.line(path((-0.76, -0.2), ((-0.3, 0.16), (0.3, 0.1), (0.6, -0.4))), 0.08, hexc("#e8c078"))


def it_warm_cloak(p):
    p.fill(path((-0.28, -0.7), (0.28, -0.7), ((0.4, -0.1), (0.8, 0.4), (0.84, 0.82)), ((0.3, 0.66), (-0.3, 0.66), (-0.84, 0.82)), ((-0.8, 0.4), (-0.4, -0.1), (-0.28, -0.7))), hexc("#b8503c"))
    p.line([(0, -0.56), (0, 0.66)], 0.09, hexc("#7a3024"))
    p.line(path((-0.36, -0.7), ((-0.16, -0.36), (0.16, -0.36), (0.36, -0.7))), 0.26, hexc("#e8dcc0"))
    orb(p, "#e8b848", 0, -0.38, 0.14)


def it_cool_wrap(p):
    for i, y in enumerate((-0.42, -0.04, 0.34)):
        p.line(path((-0.64, y), ((-0.2, y - 0.3), (0.2, y + 0.3), (0.64, y))), 0.34, hexc("#9ad8e0" if i % 2 == 0 else "#e8f4ee"))
    p.line(path((0.6, 0.34), ((0.8, 0.5), (0.72, 0.66), (0.82, 0.86))), 0.18, hexc("#9ad8e0"))


def it_fen_mask(p):
    for s in (-1, 1):
        p.line([(s * 0.5, -0.1), (s * 0.9, -0.34)], 0.1, hexc("#8a6a48"))
    p.fill(path((-0.64, -0.24), ((-0.2, -0.56), (0.2, -0.56), (0.64, -0.24)), ((0.6, 0.5), (0.3, 0.82), (0, 0.82)), ((-0.3, 0.82), (-0.6, 0.5), (-0.64, -0.24))), hexc("#8a9a6a"))
    p.disc(0, 0.28, 0.3, hexc("#5f6e48"))
    for y in (0.16, 0.3, 0.44):
        p.line([(-0.18, y), (0.18, y)], 0.06, hexc("#c8d8a8"))


def core(p, c, mark, mc="#fff8e8"):
    orb(p, c, 0, 0, 0.82)
    emblem(p, mark, hexc(mc), 0.46, 0, 0.04)


def it_cinder_core(p):
    core(p, "#c0432a", "el:ember", "#ffd070")


def it_tide_pearl(p):
    core(p, "#3a80c8", "el:tide", "#d8f4ff")


def it_elder_seed(p):
    core(p, "#5a8a3a", "el:flora", "#e0ffc0")


def it_geode_heart(p):
    rock(p, "#8a7a6a", (0, 0), 1.14)
    gem(p, "#c070e0", 0.02, 0.02, 0.6)


def it_sky_plume(p):
    feather(p, "#78c8e8")


def it_storm_shard(p):
    crystals(p, "#f0cc30")


def it_rime_crystal(p):
    crystals(p, "#b8e8ff")


def it_venom_gland(p):
    core(p, "#8a48a8", "el:venom", "#e8ff90")


def it_night_ink(p):
    flask(p, "#3a3060")
    emblem(p, "el:shade", hexc("#c8b8ff"), 0.32, 0, 0.3)


def it_dawn_glass(p):
    gem(p, "#ffc860", 0, 0, 1.02)
    emblem(p, "wx:clear", hexc("#fffbe8"), 0.34, 0, 0.02)


def it_dream_shell(p):
    for i, r in enumerate((0.8, 0.6, 0.42, 0.26, 0.12)):
        p.disc(-0.02 + i * 0.07, 0.04 + i * 0.05, r, hexc("#e8a8c8" if i % 2 == 0 else "#f8d8e8"))
    p.fill([(0.3, 0.62), (0.9, 0.82), (0.66, 0.24)], hexc("#e8a8c8"))


def it_war_totem(p):
    p.fill([(-0.36, -0.8), (0.36, -0.8), (0.46, 0.84), (-0.46, 0.84)], hexc("#8a5a38"))
    p.fill([(-0.9, -0.56), (-0.36, -0.44), (-0.36, -0.14)], hexc("#c84a38"))
    p.fill([(0.9, -0.56), (0.36, -0.44), (0.36, -0.14)], hexc("#c84a38"))
    for x in (-0.16, 0.16):
        p.disc(x, -0.34, 0.1, hexc("#ffd060"))
    p.fill([(-0.24, 0.06), (0.24, 0.06), (0.0, 0.26)], hexc("#e8dcc0"))
    p.line([(-0.36, 0.46), (0.36, 0.46)], 0.12, hexc("#d8b060"))


def it_firstborn_shard(p):
    for i in range(8):
        p.line(spin([(0, -0.7), (0, -0.94)], i * math.pi / 4), 0.08, hexc("#ffe9a8"))
    p.fill([(0.08, -0.72), (0.42, -0.1), (0.2, 0.7), (-0.3, 0.5), (-0.38, -0.16)], hexc("#f0b840"))
    p.fill([(0.08, -0.72), (-0.04, 0.02), (-0.38, -0.16)], hexc("#fff2c0"))
    p.fill([(0.42, -0.1), (-0.04, 0.02), (0.2, 0.7)], hexc("#c8802c"))


def it_ember_tuft(p):
    bundle(p, "#f08838", "#8a3a20")
    for x, y in ((-0.56, -0.56), (0.62, -0.4), (0.1, -0.86)):
        p.fill(star(4, 0.14, 0.05, c=(x, y)), hexc("#ffd070"))


def hide(p, c):
    p.fill(path((-0.44, -0.74), ((-0.1, -0.54), (0.1, -0.54), (0.44, -0.74)), (0.86, -0.5), (0.54, -0.18), (0.6, 0.34), (0.84, 0.72), (0.34, 0.6), ((0.1, 0.8), (-0.1, 0.8), (-0.34, 0.6)), (-0.84, 0.72), (-0.6, 0.34), (-0.54, -0.18), (-0.86, -0.5)), shade(c, 0))


def it_tough_hide(p):
    hide(p, "#9a6a44")
    p.line([(-0.2, -0.3), (-0.26, 0.34)], 0.07, hexc("#6a4228"))
    p.line([(0.22, -0.26), (0.28, 0.3)], 0.07, hexc("#6a4228"))


def it_soft_fur(p):
    for i in range(9):
        a = i * math.tau / 9
        leaf(p, math.cos(a) * 0.16, math.sin(a) * 0.16, a + math.pi / 2, 0.68, "#e8d4b4")
    p.disc(0, 0, 0.36, hexc("#f6e8cc"))


def it_leaf_fibre(p):
    leaf(p, -0.2, 0.66, -0.3, 1.3, "#5a9a3c")
    leaf(p, 0.0, 0.7, 0.36, 1.2, "#78b84c")
    p.line([(-0.3, 0.46), (0.32, 0.46)], 0.14, hexc("#c8a868"))


def it_hardwood_horn(p):
    p.fill(path((-0.62, 0.74), ((-0.62, -0.1), (-0.1, -0.7), (0.74, -0.86)), ((0.3, -0.34), (0.04, 0.2), (0.02, 0.74))), hexc("#b8905c"))
    p.disc(-0.3, 0.74, 0.32, hexc("#8a6438"), 0.13)
    for y in (0.3, 0.02, -0.26):
        p.line([(-0.5, y + 0.14), (0.04, y + 0.06)], 0.07, hexc("#8a6438"))


def it_stone_chip(p):
    rock(p, "#a8a49c", (-0.26, 0.18), 0.62)
    rock(p, "#8a8e94", (0.34, -0.18), 0.52)
    rock(p, "#bcb6a8", (0.28, 0.5), 0.34)


def it_ore_nugget(p):
    rock(p, "#d89a48", (0, 0), 1.0)
    p.fill(star(4, 0.2, 0.06, c=(-0.26, -0.26)), hexc("#fff4d0"))


def it_crystal_shard(p):
    p.fill([(0.22, -0.92), (0.46, -0.16), (-0.1, 0.9), (-0.42, 0.1)], hexc("#68c0e8"))
    p.fill([(0.22, -0.92), (-0.04, 0.02), (-0.42, 0.1)], hexc("#c8f0ff"))
    p.fill([(0.46, -0.16), (-0.04, 0.02), (-0.1, 0.9)], hexc("#3a88c0"))


def feather(p, c):
    p.fill(path((0.66, -0.86), ((0.82, -0.1), (0.2, 0.5), (-0.4, 0.54)), ((-0.6, -0.1), (0.0, -0.78), (0.66, -0.86))), shade(c, 0))
    p.line(path((-0.7, 0.86), ((-0.3, 0.3), (0.1, -0.24), (0.54, -0.68))), 0.08, hexc("#f4f0e4"))
    for t in (0.0, 0.3):
        p.line([(-0.28 + t, 0.28 - t * 1.3), (-0.48 + t, 0.0 - t * 1.2)], 0.05, shade(c, -0.35))


def it_feather(p):
    feather(p, "#c8a878")


def it_scale(p):
    for x, y in ((0.0, -0.36), (-0.34, 0.14), (0.34, 0.14)):
        p.fill(path((x - 0.42, y - 0.14), ((x - 0.3, y - 0.46), (x + 0.3, y - 0.46), (x + 0.42, y - 0.14)), ((x + 0.36, y + 0.3), (x + 0.1, y + 0.46), (x, y + 0.6)), ((x - 0.1, y + 0.46), (x - 0.36, y + 0.3), (x - 0.42, y - 0.14))), hexc("#3f9a8a"))
        p.line(path((x - 0.28, y - 0.12), ((x - 0.2, y + 0.16), (x - 0.06, y + 0.3), (x, y + 0.38))), 0.08, hexc("#a0e0cc"))


def it_venom_sac(p):
    orb(p, "#9a58b0", -0.04, 0.14, 0.66)
    p.line(path((0.12, -0.44), ((0.2, -0.7), (0.44, -0.78), (0.6, -0.66))), 0.18, hexc("#b878cc"))
    for x, y, r in ((0.18, 0.3, 0.12), (-0.14, 0.44, 0.08)):
        p.disc(x, y, r, hexc("#d8f068"))


def it_static_wool(p):
    for x, y, r in ((-0.4, 0.14, 0.38), (0.4, 0.14, 0.38), (0.0, -0.24, 0.44), (-0.04, 0.34, 0.42)):
        p.disc(x, y, r, hexc("#e8e4f4"))
    emblem(p, "el:volt", hexc("#f0c020"), 0.46, 0.04, 0.06)


def it_ice_shard(p):
    crystals(p, "#d0f0ff")


def it_shadow_silk(p):
    orb(p, "#4a3c68", 0, -0.04, 0.68)
    for o in (-0.3, 0.0, 0.3):
        p.line(path((-0.6, o * 0.8 - 0.1), ((-0.2, o - 0.34), (0.2, o + 0.26), (0.6, o * 0.8))), 0.07, hexc("#8a74b8"))
    p.line(path((0.4, 0.44), ((0.3, 0.8), (-0.2, 0.62), (-0.5, 0.86))), 0.07, hexc("#8a74b8"))


def dust(p, c):
    p.fill(path((-0.8, 0.66), ((-0.4, 0.54), (-0.3, -0.16), (0.0, -0.18)), ((0.3, -0.16), (0.4, 0.54), (0.8, 0.66)), ((0.4, 0.86), (-0.4, 0.86), (-0.8, 0.66))), shade(c, 0))
    for x, y, r in ((-0.4, -0.34, 0.2), (0.3, -0.56, 0.26), (0.62, -0.02, 0.14), (-0.06, -0.72, 0.12)):
        p.fill(star(4, r, r * 0.28, c=(x, y)), shade(c, 0.35))


def it_light_dust(p):
    dust(p, "#f0d060")


def it_dream_dust(p):
    dust(p, "#c088d8")


def it_shell_plate(p):
    p.fill(path((-0.86, 0.5), ((-0.8, -0.96), (0.8, -0.96), (0.86, 0.5)), ((0.3, 0.74), (-0.3, 0.74), (-0.86, 0.5))), hexc("#b87850"))
    p.line(path((-0.56, 0.3), ((-0.4, -0.5), (0.4, -0.5), (0.56, 0.3))), 0.1, hexc("#e8b888"))
    p.line(path((-0.26, 0.4), ((-0.18, -0.06), (0.18, -0.06), (0.26, 0.4))), 0.1, hexc("#e8b888"))


def it_beast_bone(p):
    p.line([(-0.42, 0.42), (0.42, -0.42)], 0.28, hexc("#ece2cc"))
    for x, y in ((-0.66, 0.42), (-0.42, 0.66), (0.66, -0.42), (0.42, -0.66)):
        p.disc(x, y, 0.21, hexc("#ece2cc"))


def it_resin(p):
    p.fill([(x * 1.02, y * 0.96) for x, y in DROP], hexc("#d88a20"))
    p.fill([(x * 0.56, y * 0.56 + 0.2) for x, y in DROP], hexc("#ffb840"))
    p.disc(-0.24, 0.24, 0.12, hexc("#ffe8a0"), 0.2)


def st_campfire(p):
    p.line([(-0.72, 0.52), (0.72, 0.82)], 0.2, hexc("#8a5a34"))
    p.line([(0.72, 0.52), (-0.72, 0.82)], 0.2, hexc("#a9744a"))
    p.fill([(x * 0.74, y * 0.74 - 0.18) for x, y in FLAME], hexc("#f2722e"))
    p.fill([(x * 0.4, y * 0.4 + 0.08) for x, y in FLAME], hexc("#ffd060"))


def st_workbench(p):
    p.fill([(-0.9, -0.14), (0.9, -0.14), (0.9, 0.1), (-0.9, 0.1)], hexc("#b8864e"))
    for x in (-0.66, 0.66):
        p.line([(x, 0.1), (x, 0.8)], 0.18, hexc("#8a5a34"))
    p.line([(-0.66, 0.52), (0.66, 0.52)], 0.1, hexc("#8a5a34"))
    p.line([(-0.5, -0.24), (0.04, -0.6)], 0.12, hexc("#8a5a34"))
    p.fill([(-0.08, -0.82), (0.3, -0.54), (0.14, -0.36), (-0.22, -0.62)], hexc("#b4c0ca"))
    p.fill([(0.34, -0.42), (0.7, -0.42), (0.66, -0.14), (0.38, -0.14)], hexc("#7a8a96"))


def st_tent(p):
    p.fill([(0, -0.74), (0.94, 0.7), (-0.94, 0.7)], hexc("#c8a86a"))
    p.fill([(0, -0.74), (0.34, 0.7), (-0.34, 0.7)], hexc("#5a4630"))
    p.line([(-0.1, -0.9), (0.94, 0.7)], 0.08, hexc("#8a5a34"))
    p.line([(0.1, -0.9), (-0.94, 0.7)], 0.08, hexc("#8a5a34"))
    p.line([(-0.96, 0.74), (0.96, 0.74)], 0.09, hexc("#6a8a48"))


def st_chest(p):
    p.fill(path((-0.82, -0.14), ((-0.82, -0.84), (0.82, -0.84), (0.82, -0.14))), hexc("#a8703c"))
    p.fill([(-0.82, -0.14), (0.82, -0.14), (0.82, 0.74), (-0.82, 0.74)], hexc("#8a5a34"))
    for x in (-0.6, 0.6):
        p.line([(x, -0.54), (x, 0.7)], 0.12, hexc("#d8b060"))
    p.line([(-0.8, -0.14), (0.8, -0.14)], 0.1, hexc("#d8b060"))
    p.fill([(-0.16, -0.24), (0.16, -0.24), (0.16, 0.14), (-0.16, 0.14)], hexc("#f0d080"))
    p.disc(0, -0.04, 0.06, hexc("#5a3a20"))


def st_planter(p):
    p.fill([(-0.8, 0.18), (0.8, 0.18), (0.66, 0.8), (-0.66, 0.8)], hexc("#a8703c"))
    p.fill([(-0.86, 0.06), (0.86, 0.06), (0.86, 0.24), (-0.86, 0.24)], hexc("#c89258"))
    for x, a in ((-0.42, -0.4), (0.0, 0.1), (0.42, 0.4)):
        leaf(p, x, 0.1, a, 0.66, "#6aa844")
    orb(p, "#d9435c", -0.22, -0.34, 0.16)
    orb(p, "#d9435c", 0.34, -0.2, 0.14)


def st_pen(p):
    for x in (-0.74, -0.25, 0.25, 0.74):
        p.line([(x, -0.34), (x, 0.7)], 0.19, hexc("#a8703c"))
        p.fill([(x - 0.095, -0.36), (x, -0.56), (x + 0.095, -0.36)], hexc("#a8703c"))
    for y in (-0.1, 0.36):
        p.line([(-0.9, y), (0.9, y)], 0.13, hexc("#c89258"))


def st_forge(p):
    p.fill([(-0.86, -0.34), (0.5, -0.34), (0.92, -0.2), (0.44, -0.02), (0.22, 0.04), (0.18, 0.4), (0.52, 0.74), (-0.52, 0.74), (-0.18, 0.4), (-0.24, 0.02), (-0.6, -0.06)], hexc("#6f7c8a"))
    p.line([(-0.82, -0.3), (0.5, -0.3)], 0.09, hexc("#c8d4de"))
    for x, y, r in ((-0.3, -0.66, 0.2), (0.16, -0.76, 0.14), (0.4, -0.54, 0.1)):
        p.fill(star(4, r, r * 0.3, c=(x, y)), hexc("#ffb040"))


def st_totem(p):
    it_war_totem(p)


def st_wall(p):
    for row, y in enumerate((-0.44, 0.0, 0.44)):
        off = 0.0 if row % 2 == 0 else -0.3
        x = -0.88 + off
        while x < 0.86:
            a, b = max(-0.88, x), min(0.88, x + 0.56)
            if b - a > 0.1:
                p.fill([(a, y - 0.2), (b, y - 0.2), (b, y + 0.2), (a, y + 0.2)], hexc("#a8a49c" if int(x * 7) % 2 else "#989690"))
            x += 0.6


def it_unknown(p):
    rock(p, "#8a8e94")


def finish_item(im):
    """Top light, a dark keyline so it reads on any backdrop, and a small drop shadow."""
    im = im.resize((CELL * 2, CELL * 2), Image.LANCZOS)
    a = im.getchannel("A")
    g = Image.new("L", (1, 64))
    for y in range(64):
        g.putpixel((0, y), int(255 - y * 1.0))
    g = g.resize(im.size)
    rgb = ImageChops.multiply(im.convert("RGB"), Image.merge("RGB", (g, g, g)))
    im = Image.merge("RGBA", (*rgb.split(), a))
    im = im.resize((CELL - 8, CELL - 8), Image.LANCZOS)
    base = Image.new("RGBA", (CELL, CELL), (0, 0, 0, 0))
    base.paste(im, (4, 4), im)
    a = base.getchannel("A")
    line = a.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(0.6))
    under = Image.new("RGBA", base.size, (20, 26, 24, 0))
    under.putalpha(line.point(lambda v: int(v * 0.85)))
    shadow = Image.new("RGBA", base.size, (0, 0, 0, 0))
    s = Image.new("L", base.size, 0)
    s.paste(line, (0, 3))
    shadow.putalpha(s.filter(ImageFilter.GaussianBlur(2.5)).point(lambda v: int(v * 0.4)))
    return Image.alpha_composite(Image.alpha_composite(shadow, under), base)


def finish_glyph(mask):
    m = mask.resize((CELL - 6, CELL - 6), Image.LANCZOS)
    a = Image.new("L", (CELL, CELL), 0)
    a.paste(m, (3, 3))
    w = Image.new("L", (CELL, CELL), 255)
    return Image.merge("RGBA", (w, w, w, a))


# ---------------------------------------------------------------- soft textures
def radial(size, f, rgb=(255, 255, 255)):
    im = Image.new("RGBA", (size, size), rgb + (0,))
    px = im.load()
    h = (size - 1) / 2
    for y in range(size):
        for x in range(size):
            px[x, y] = rgb + (max(0, min(255, int(255 * f(math.hypot(x - h, y - h) / h)))),)
    return im


def main():
    os.makedirs(OUT, exist_ok=True)
    cells = {}
    for name, f in G.items():
        pen = Pen()
        f(pen)
        cells[name] = finish_glyph(pen.im)
    here = globals()
    for key, fn in [("item:", "it_"), ("build:", "st_")]:
        src = json.load(open(os.path.join(ROOT, "data", "items.json" if fn == "it_" else "structures.json")))
        for i in src:
            f = here.get(fn + i)
            if f is None:
                print("no drawing for", i)
                f = it_unknown
            pen = Paint()
            f(pen)
            cells[key + i] = finish_item(pen.im)
    names = list(cells)
    atlas = Image.new("RGBA", (COLS * CELL, math.ceil(len(names) / COLS) * CELL), (0, 0, 0, 0))
    for n, name in enumerate(names):
        atlas.paste(cells[name], ((n % COLS) * CELL, (n // COLS) * CELL))
    atlas.save(os.path.join(OUT, "icons.png"), optimize=True)
    with open(os.path.join(ROOT, "src", "ui", "icon_index.gd"), "w") as out:
        out.write("class_name IconIndex\n## Where each picture sits in assets/ui/icons.png. Written by tools/art/bake_ui.py.\n\n")
        out.write("const CELL := %d\nconst COLS := %d\nconst AT := {\n" % (CELL, COLS))
        for n, name in enumerate(names):
            out.write('\t"%s": %d,\n' % (name, n))
        out.write("}\n")
    # soft round glow, soft shadow disc and a screen vignette
    radial(64, lambda r: max(0.0, 1 - r) ** 1.6).save(os.path.join(OUT, "glow.png"), optimize=True)
    radial(256, lambda r: max(0.0, min(1.0, (r - 0.5) / 0.85)) ** 1.3).save(os.path.join(OUT, "vignette.png"), optimize=True)
    print(len(names), "icons", atlas.size)


if __name__ == "__main__":
    main()
