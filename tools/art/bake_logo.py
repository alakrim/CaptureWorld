#!/usr/bin/env python3
"""Bakes the CaptureWorld lettering from the Marcellus outlines.

    python3 tools/art/bake_logo.py          writes assets/ui/logo.png

Capitals in warm parchment gold with an ink edge, so they read over bright sky. The counter of the
O holds a cut bondstone, and the C sends a brass thread under the whole word.
"""
import os

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
FONT = os.path.join(ROOT, "assets", "fonts", "marcellus.woff")
S = 3                                   # drawn three times as large, then scaled down
W, H = 1060 * S, 250 * S
SIZE, TALL = 112 * S, 140 * S
BASE = 162 * S
TRACK = 7 * S
INK = (12, 30, 27)


def gradient(top, mid, low, y0, y1):
    g = Image.new("RGB", (1, H))
    for y in range(H):
        t = min(1.0, max(0.0, (y - y0) / (y1 - y0)))
        a, b, k = (top, mid, t * 2) if t < 0.5 else (mid, low, t * 2 - 1)
        g.putpixel((0, y), tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3)))
    return g.resize((W, H))


def main():
    word = "CAPTUREWORLD"
    fonts = [ImageFont.truetype(FONT, TALL if i in (0, 7) else SIZE) for i in range(len(word))]
    widths = [f.getlength(c) for f, c in zip(fonts, word)]
    total = sum(widths) + TRACK * (len(word) - 1)
    x = (W - total) / 2
    letters = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(letters)
    at = []
    for f, c, w in zip(fonts, word, widths):
        d.text((x, BASE), c, font=f, fill=255, anchor="ls", stroke_width=S, stroke_fill=255)
        at.append((x, w, f.getbbox(c, anchor="ls")))
        x += w + TRACK
    # the thread: leaves the lower arm of the C and runs beneath the word to the D
    c_x, c_w, c_box = at[0]
    d_x, d_w, _ = at[-1]
    pts = []
    p0 = (c_x + c_w * 0.90, BASE - 14 * S)
    p1 = (c_x + c_w * 0.62, BASE + 14 * S)
    p2 = (c_x + c_w * 0.55, BASE + 26 * S)
    p3 = (c_x + c_w * 1.5, BASE + 26 * S)
    for i in range(41):
        t = i / 40
        u = 1 - t
        pts.append(tuple(u * u * u * p0[k] + 3 * u * u * t * p1[k] + 3 * u * t * t * p2[k] + t * t * t * p3[k] for k in (0, 1)))
    end = d_x + d_w * 0.95
    for i in range(1, 1201):
        pts.append((p3[0] + (end - p3[0]) * i / 1200, p3[1]))
    for i, q in enumerate(pts):
        t = i / (len(pts) - 1)
        r = S * (3.4 * (1 - t) + 1.3) * min(1.0, 0.35 + i / 12)
        d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=255)
    mid = (W / 2, BASE + 26 * S)
    for dx, r in [(0, 11), (-24, 4), (24, 4)]:
        cx, cy, rr = mid[0] + dx * S, mid[1], r * S
        d.polygon([(cx, cy - rr), (cx + rr, cy), (cx, cy + rr), (cx - rr, cy)], fill=255)
    # ---- compose ----
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    edge = letters.filter(ImageFilter.MaxFilter(S * 3 + 2)).filter(ImageFilter.GaussianBlur(S * 0.7))
    halo = edge.filter(ImageFilter.MaxFilter(S * 4 + 1)).filter(ImageFilter.GaussianBlur(S * 11))
    drop = ImageChops.offset(edge, 0, 5 * S).filter(ImageFilter.GaussianBlur(S * 4))
    for mask, col, k in [(halo, INK, 0.60), (drop, (0, 8, 6), 0.75), (edge, INK, 1.0)]:
        layer = Image.new("RGBA", (W, H), col + (0,))
        layer.putalpha(mask.point(lambda v: int(v * k)))
        out = Image.alpha_composite(out, layer)
    face = gradient((255, 251, 236), (249, 228, 176), (214, 166, 86), BASE - 92 * S, BASE + 8 * S).convert("RGBA")
    face.putalpha(letters)
    out = Image.alpha_composite(out, face)
    # a fine light along the top edges and shade along the lower ones
    lit = ImageChops.subtract(letters, ImageChops.offset(letters, 0, 2 * S))
    low = ImageChops.subtract(letters, ImageChops.offset(letters, 0, -2 * S))
    for mask, col, k in [(lit, (255, 255, 255), 0.85), (low, (128, 84, 30), 0.65)]:
        layer = Image.new("RGBA", (W, H), col + (0,))
        layer.putalpha(mask.point(lambda v: int(v * k)))
        out = Image.alpha_composite(out, layer)
    # ---- the bondstone in the O ----
    o_x, o_w, o_box = at[8]
    cx = o_x + o_w / 2
    cy = BASE + (o_box[1] + o_box[3]) / 2
    r = (o_box[3] - o_box[1]) * 0.27
    g = ImageDraw.Draw(out)
    top, rt, rb, bot, lb, lt = (cx, cy - r * 1.3), (cx + r * 0.9, cy - r * 0.5), (cx + r * 0.9, cy + r * 0.5), (cx, cy + r * 1.3), (cx - r * 0.9, cy + r * 0.5), (cx - r * 0.9, cy - r * 0.5)
    glow = Image.new("RGBA", (W, H), (110, 240, 205, 0))
    a = Image.new("L", (W, H), 0)
    ImageDraw.Draw(a).ellipse((cx - r * 1.35, cy - r * 1.5, cx + r * 1.35, cy + r * 1.5), fill=150)
    glow.putalpha(a.filter(ImageFilter.GaussianBlur(S * 7)))
    out = Image.alpha_composite(out, glow)
    g = ImageDraw.Draw(out)
    hexa = [top, rt, rb, bot, lb, lt]
    g.polygon(hexa, fill=(44, 150, 128), outline=INK, width=S * 2)
    c = (cx, cy - r * 0.1)
    for tri, col in [((top, rt, c), (104, 214, 184)), ((lt, top, c), (178, 246, 224)), ((rt, rb, c), (58, 172, 146)),
                     ((rb, bot, c), (36, 128, 112)), ((bot, lb, c), (52, 160, 138)), ((lb, lt, c), (120, 224, 196))]:
        g.polygon(tri, fill=col)
    g.line(hexa + [top], fill=(12, 44, 38), width=S * 2, joint="curve")
    g.polygon([(cx - r * 0.45, cy - r * 0.55), (cx - r * 0.18, cy - r * 0.8), (cx - r * 0.3, cy - r * 0.25)], fill=(240, 255, 250))
    out = out.resize((W // S, H // S), Image.LANCZOS)
    out.save(os.path.join(ROOT, "assets", "ui", "logo.png"), optimize=True)
    print("logo", out.size, os.path.getsize(os.path.join(ROOT, "assets", "ui", "logo.png")) // 1024, "KB")


if __name__ == "__main__":
    main()
