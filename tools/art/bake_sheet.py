#!/usr/bin/env python3
"""One picture for all that the interface draws while playing: the icons, the shapes and the letters of the three
faces. The renderer draws a run of rectangles from one texture in a single call, whatever is on them, so nothing in
the HUD should need another. Reads assets/ui/icons.png and glow.png (bake_ui.py makes them), writes
assets/ui/sheet.png and src/ui/sheet_index.gd."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
UI = os.path.join(ROOT, "assets", "ui")
W = 960
CELL = 160          # a shape is 128 across with 16 clear all round, so that the small copies do not run into each other
EM = 40             # the size the letters are drawn at
PAD = 7
CHARS = "".join(chr(c) for c in range(33, 127)) + "·×–—’‘“”…éèêàâäöüßñç"
FACES = {"display": "marcellus", "body": "alegreya_sans", "bold": "alegreya_sans_bold"}

yy, xx = np.mgrid[0:CELL, 0:CELL]
X = xx + 0.5 - CELL / 2
Y = yy + 0.5 - CELL / 2
D = np.hypot(X, Y)
M = (np.abs(X) + np.abs(Y) - 60.0) * 0.707


def clip(a):
    return np.clip(a, 0.0, 1.0)


def shapes():
    """Two rows of cells, left to right; style.gd knows them by their place."""
    glow = Image.open(os.path.join(UI, "glow.png")).convert("RGBA").resize((128, 128), Image.BICUBIC)
    g = np.zeros((CELL, CELL)); g[16:144, 16:144] = np.asarray(glow)[:, :, 3] / 255.0
    line = np.zeros((CELL, CELL))                 # a stroke 8 high: six of it full, a soft row above and below
    line[76:84, :] = np.array([0.5, 1, 1, 1, 1, 1, 1, 0.5])[:, None]
    fade = np.zeros((CELL, CELL)); fade[40:120, :] = clip((CELL - 16.0 - xx[40:120]) / (CELL - 32.0))
    fall = np.zeros((CELL, CELL)); fall[16:144, :] = 1.0 - (yy[16:144, :] - 16.0) / 128.0; fall[8:16, :] = 1.0
    # an arrow that points up, with a dark rim: the Warden on the small chart
    big = Image.new("L", (CELL * 4, CELL * 4)); d = ImageDraw.Draw(big)
    tip = [(0, -9), (6.5, 7), (0, 3.5), (-6.5, 7)]
    d.polygon([((x * 6.0 + 80) * 4, (y * 6.0 + 84) * 4) for x, y in tip], fill=255)
    arrow = np.asarray(big.resize((CELL, CELL), Image.LANCZOS)) / 255.0
    rows = [[g, clip((61.0 - D) / 1.6 + 0.5), clip((1.9 - np.abs(D - 60)) / 1.4 + 0.3), clip((3.6 - np.abs(D - 60)) / 1.4 + 0.3), clip(0.5 - M), clip((3.4 - np.abs(M)) / 1.4 + 0.3)],
            [clip((0.9 - np.abs(D - 60)) / 1.4 + 0.3), np.ones((CELL, CELL)), line, fade, arrow, fall]]
    return np.concatenate([np.concatenate(r, 1) for r in rows], 0)


def wedges():
    """What is left of a wait, as a dark slice of the button: forty steps, 96 to a cell."""
    y, x = np.mgrid[0:96 * 4, 0:96 * 4]
    x = (x + 0.5) / 4 - 48; y = (y + 0.5) / 4 - 48
    turn = (np.arctan2(-x, -y) / (2 * math.pi)) % 1.0       # from the top, against the clock
    disc = np.hypot(x, y) < 44.0
    cells = []
    for k in range(40):
        a = (disc & (turn < (k + 1) / 40.0)).astype(float)
        cells.append(a.reshape(96, 4, 96, 4).mean((1, 3)))
    return np.concatenate([np.concatenate(cells[r * 10:r * 10 + 10], 1) for r in range(4)], 0)


def letters():
    """[picture of the letters, picture of their dark halos in the same places, face -> letter -> x, y, w, h, from the pen]"""
    x = y = high = 0
    put = {f: {} for f in FACES}
    fill = Image.new("L", (W, 2000)); halo = np.zeros((2000, W))
    for face, file in FACES.items():
        font = ImageFont.truetype(os.path.join(ROOT, "assets", "fonts", file + ".woff"), EM)
        large = ImageFont.truetype(os.path.join(ROOT, "assets", "fonts", file + ".woff"), EM * 4)
        blank = font.getmask("\uffff").getbbox()
        for c in CHARS:
            x0, y0, x1, y1 = font.getbbox(c, anchor="ls")
            w, h = x1 - x0 + PAD * 2, y1 - y0 + PAD * 2
            if x + w > W: x = 0; y += high; high = 0
            at = ((PAD - x0) * 4, (PAD - y0) * 4)

            def drawn(stroke):
                im = Image.new("L", (w * 4, h * 4)); ImageDraw.Draw(im).text(at, c, fill=255, font=large, anchor="ls", stroke_width=stroke)
                return im.resize((w, h), Image.BOX)
            fill.paste(drawn(0), (x, y))
            wide, fine = np.asarray(drawn(17)) / 255.0, np.asarray(drawn(8)) / 255.0
            halo[y:y + h, x:x + w] = 1.0 - (1.0 - 0.22 * wide) * (1.0 - 0.55 * fine)
            put[face][c] = (x, y, w, h, x0 - PAD, y0 - PAD)
            x += w; high = max(high, h)
    y += high
    return np.asarray(fill)[:y] / 255.0, halo[:y], put


def main():
    icons = Image.open(os.path.join(UI, "icons.png")).convert("RGBA")
    parts = [shapes(), wedges()]
    fill, halo, put = letters()
    parts += [fill, halo]
    tops, y = [], icons.size[1] + 32
    for p in parts:
        tops.append(y); y += p.shape[0]
    y = (y + 7) // 8 * 8
    a = np.zeros((y, W))
    for t, p in zip(tops, parts): a[t:t + p.shape[0], :p.shape[1]] = p
    im = np.full((y, W, 4), 255, np.uint8); im[:, :, 3] = np.round(a * 255)
    sheet = Image.fromarray(im); sheet.paste(icons, (0, 0))
    sheet.save(os.path.join(UI, "sheet.png"), optimize=True)
    with open(os.path.join(ROOT, "src", "ui", "sheet_index.gd"), "w") as out:
        out.write("class_name SheetIndex\n## Where shapes and letters lie in assets/ui/sheet.png, under the icons. Written by tools/art/bake_sheet.py.\n\n")
        out.write("const SHAPES := %d\nconst WEDGES := %d\nconst LETTERS := %d\nconst HALOS := %d      # the same letters, %d further down, as the dark about them\nconst EM := %d.0\n" % (tops[0], tops[1], tops[2], tops[3], tops[3] - tops[2], EM))
        out.write("## letter -> x, y, width, height, and from the pen to its corner\nconst FACES := {\n")
        for f in put:
            out.write('\t"%s": {%s},\n' % (f, ", ".join('%s: [%d, %d, %d, %d, %d, %d]' % ((ord(c),) + put[f][c]) for c in CHARS)))
        out.write("}\n")
    print(sheet.size, tops)


if __name__ == "__main__":
    main()
