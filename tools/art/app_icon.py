#!/usr/bin/env python3
"""Paints assets/icon.png and the Android launcher pictures: Ignis on a hill under a soft sky. Run after its model changes:
   python3 tools/art/app_icon.py"""
import os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
N, K = 512, 2                       # the icon's size, and the oversampling it is painted at

def render():
    out = os.path.join(tempfile.mkdtemp(), "beast.png")
    subprocess.run(["xvfb-run", "-a", "godot", "--path", ROOT, "res://scenes/icons.tscn", "--", "ignis"],
                   env=dict(os.environ, APP_ICON=out), check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    im = Image.open(out).convert("RGBA")
    return im.crop(im.getbbox())

def main():
    S = N * K
    sky = Image.new("RGB", (S, S), (44, 92, 130))
    glow = Image.radial_gradient("L").resize((S * 3 // 2, S * 3 // 2))       # 0 at the middle
    mask = Image.new("L", (S, S), 255); mask.paste(glow, (-S // 4, -S // 3))
    sky = Image.composite(sky, Image.new("RGB", (S, S), (139, 214, 240)), mask)
    d = ImageDraw.Draw(sky)
    d.ellipse([-S * .35, S * .76, S * .95, S * 1.55], fill=(115, 163, 72))
    d.ellipse([-S * .05, S * .82, S * 1.45, S * 1.75], fill=(94, 142, 64))
    beast = render()
    w = int(S * .90); h = beast.height * w // beast.width
    if h > S * .86:
        h = int(S * .86); w = beast.width * h // beast.height
    beast = beast.resize((w, h), Image.LANCZOS)
    x, y = (S - w) // 2, int(S * .93) - h
    shade = Image.new("L", (S, S), 0)
    ImageDraw.Draw(shade).ellipse([S * .2, S * .87, S * .8, S * .965], fill=110)
    sky = Image.composite(Image.new("RGB", (S, S), (36, 62, 32)), sky, shade.filter(ImageFilter.GaussianBlur(S // 60)))
    sky.paste(beast, (x, y), beast)
    icon = sky.resize((N, N), Image.LANCZOS)
    icon.save(os.path.join(ROOT, "assets", "icon.png"))
    # Android: the plain icon, and the beast alone inside the safe middle of the adaptive layer
    icon.resize((192, 192), Image.LANCZOS).save(os.path.join(ROOT, "assets", "android", "icon_192.png"))
    fit = 282 / max(beast.size)
    small = beast.resize((round(beast.width * fit), round(beast.height * fit)), Image.LANCZOS)
    fg = Image.new("RGBA", (432, 432), (0, 0, 0, 0))
    fg.paste(small, ((432 - small.width) // 2, (432 - small.height) // 2), small)
    fg.save(os.path.join(ROOT, "assets", "android", "icon_fg.png"))

if __name__ == "__main__":
    main()
