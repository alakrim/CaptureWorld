"""What each piece of the ground could ever show, so that it can be painted by the shortest recipe that will do
(shaders/terrain_body.gdshaderinc, World.ground_of). Reads the maps in assets/world, writes assets/world/kinds.bin: 100 x 100
bytes, a quarter of a tile (32 m) each, row by row, then the md5 of the maps it was made from (tests/run.sh rules compares it).
Run by bake_world.py; alone: python3 tools/art/bake_kinds.py

A part counts as soon as any spot of the tile could show a trace of it, near by or smoothed by distance: every condition is
asked of the dots a look-up mixes, in the map and in its five smaller copies, a little generously. The limits are those of the
shader; change both together. Laid ways, Hearthwall's square and the falls are added by World, which knows where they are."""
import hashlib, io, json
from pathlib import Path
import numpy as np
from PIL import Image

W = Path(__file__).resolve().parents[2] / "assets/world"
MAPS = ["ground", "aux", "rock", "normal", "shore", "wood", "height"]
DRY, LAVA, HEATH, ROCK, DARK = 1, 2, 4, 8, 16      # sand, snow or ash; melt; heather; steep stone; black or snowy stone
N, TILE, HALF, SPAN = 100, 32.0, 1600.0, 3202.0


def load(n):
    a = np.asarray(Image.open(io.BytesIO((W / (n + ".bin")).read_bytes()))).astype(np.float32) / 255
    return a[..., None] if a.ndim == 2 else a


def copies(a, most=6):
    """The map and its smaller copies, as the graphics chip has them."""
    out = [a]
    while len(out) < most and min(a.shape[:2]) > 3:
        h, w = a.shape[0] // 2 * 2, a.shape[1] // 2 * 2
        a = (a[:h:2, :w:2] + a[1:h:2, :w:2] + a[:h:2, 1:w:2] + a[1:h:2, 1:w:2]) / 4
        out.append(a)
    return out


def most(v):
    """The greatest of the four dots a smoothed look-up mixes: nothing between them is greater."""
    return np.maximum(np.maximum(v[:-1, :-1], v[1:, :-1]), np.maximum(v[:-1, 1:], v[1:, 1:]))


def places(width):
    """Where the squares between the dots of a map lie, in metres."""
    m = SPAN / width
    return (np.arange(width - 1) + 1.0) * m - 1.0 - HALF, m


def tiles(hit):
    """The tiles touched by the marked squares, with a metre to spare."""
    out = np.zeros((N, N), bool); at, m = places(hit.shape[1] + 1)
    lo = np.clip(np.floor((at - m / 2 - 1 + HALF) / TILE).astype(int), 0, N - 1); hi = np.clip(np.floor((at + m / 2 + 1 + HALF) / TILE).astype(int), 0, N - 1)
    y, x = np.nonzero(hit)
    for a, b, c, d in np.unique(np.stack([lo[y], hi[y], lo[x], hi[x]], 1), axis=0).tolist():
        out[a:b + 1, c:d + 1] = True
    return out


def stamp():
    h = hashlib.md5()
    for n in MAPS: h.update((W / (n + ".bin")).read_bytes())
    return h.digest()


def bake():
    k = np.zeros((N, N), np.uint8); cinder = json.loads((W / "world.json").read_text())["centers"]["cinderlands"]
    for g in copies(load("ground")):
        r, gr, b = g[..., 0], g[..., 1], g[..., 2]; at, m = places(g.shape[1]); X, Z = np.meshgrid(at, at)
        sand = (most(r - b) > 0.139) & (most(r) > 0.259) & (most(r - gr) > -0.001)
        snow = (most(np.minimum(r, b)) > 0.379) & (most(b - r) > -0.041)
        frost = (most(np.minimum(r, gr)) > 0.499) & (most(b - r) > -0.021)
        ash = (np.hypot(X - cinder[0], Z - cinder[1]) < 620 + m) & (most(r - gr) > 0.011) & (most(r) > 0.339)
        k[tiles(sand | snow | frost | ash)] |= DRY
    for a in copies(load("aux")): k[tiles(most(a[..., 1]) > 0.049)] |= LAVA
    rock = load("rock"); light = rock[..., 0] * 0.3 + rock[..., 1] * 0.55 + rock[..., 2] * 0.15
    k[tiles(most(rock[..., 3]) > 0.0)] |= HEATH
    k[tiles((most(-light) > -0.245) | (most(rock[..., 2] - rock[..., 0]) > 0.029) & (most(light) > 0.57))] |= DARK
    for n in copies(load("normal")):
        v = n[..., :2] * 2 - 1; k[tiles(most(-np.sqrt(np.maximum(1 - (v ** 2).sum(-1), 0))) > -0.825)] |= ROCK
    # and the faces of the ground's own triangles, which count as stone from fifty degrees on
    h = np.fromfile(W / "height.bin", "<u2").reshape(1601, 1601) / 200.0
    dx, dz = np.diff(h, axis=1) / 2, np.diff(h, axis=0) / 2
    steep = np.maximum(np.maximum(dx[:-1], dx[1:]) ** 2, np.minimum(dx[:-1], dx[1:]) ** 2) + np.maximum(np.maximum(dz[:, :-1], dz[:, 1:]) ** 2, np.minimum(dz[:, :-1], dz[:, 1:]) ** 2)
    k[tiles(1 / np.sqrt(1 + steep) < 0.66)] |= ROCK
    (W / "kinds.bin").write_bytes(k.tobytes() + stamp())
    print("kinds", {n: int(((k & b) > 0).sum()) for n, b in dict(dry=DRY, lava=LAVA, heath=HEATH, rock=ROCK, dark=DARK).items()}, "of", N * N)


if __name__ == "__main__":
    bake()
