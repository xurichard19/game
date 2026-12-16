"""Bake the keep's soft contact shadows from the exported BTK3 meshes.

Run with Blender's bundled Python (NumPy) after exporting the keep and cliff court kits.
RGB holds one floor per channel. Alpha holds the two banquet tables, the
gaoler's writing desk, dais, yard and scaffold, at much higher texel density.
"""
from functools import lru_cache
from pathlib import Path
import struct
import zlib
import numpy as np

ROOT = Path(__file__).resolve().parents[1] / "Saved" / "Dev" / "Workshop"
W, H = 2048, 1024


@lru_cache(None)
def mesh(name):
    raw = (ROOT / ("Vale" + name + ".btk")).read_bytes()
    magic, vertices, faces, slots = struct.unpack_from("<4I", raw)
    assert magic == 0x334b5442 and len(raw) == 16 + 32*slots + 13*vertices + 41*faces
    points = np.frombuffer(raw, "<f4", vertices*3, 16+32*slots).reshape(-1, 3)
    indices = np.ndarray((faces, 3), "<u4", raw, 21+32*slots+13*vertices, (41, 12))
    return points[indices]


def instance(key, x=0, y=0, z=0, facing=1):
    return key, np.array([x, y, z]), facing


def section(parts, height):
    """Intersect closed castings at one elevation. Signed segments let nested
    and overlapping geometry contribute a single continuous silhouette."""
    for key, pos, flip in parts:
        tris = mesh(key)
        above = tris[:, :, 2] > height-pos[2]
        mask = above.any(axis=1) & ~above.all(axis=1)
        if not mask.any():
            continue
        t = tris[mask]
        sides = above[mask]
        i, j = np.where(sides != np.roll(sides, -1, axis=1))
        a, b = t[i, j], t[i, (j+1)%3]
        u = (height-pos[2]-a[:, 2:3])/(b[:, 2:3]-a[:, 2:3])
        p = (a[:, :2]+(b[:, :2]-a[:, :2])*u)*flip+pos[:2]
        yield p[sides[i, j]], p[~sides[i, j]]


def silhouette(parts, origin, scale, height, shape):
    rows, cols = shape
    raster = np.zeros((rows, cols+1), np.int16)
    for start, end in section(parts, height):
        a, b = (start-origin)*scale-.5, (end-origin)*scale-.5
        lo, hi = np.clip(np.ceil(np.sort([a[:, 1], b[:, 1]], axis=0)), 0, rows).astype(int)
        idx = np.repeat(np.arange(len(lo)), hi-lo)
        if not len(idx):
            continue
        y = np.arange(len(idx))+(lo-np.cumsum(hi-lo)+hi-lo)[idx]
        x0, y0 = a[idx].T
        dx, dy = (b[idx]-a[idx]).T
        x = np.clip(np.ceil(x0+dx*(y-y0)/dy).astype(int), 0, cols)
        np.add.at(raster, (y, x), np.sign(dy).astype(np.int16))
    # Some upholstery and cloth parts are open at the rear. An unmatched
    # edge must not cast a stripe all the way across the receiving surface.
    winding = np.cumsum(raster[:, :-1], axis=1)
    last = cols-np.argmax(raster[:, ::-1] != 0, axis=1)
    return ((winding != 0) & (np.arange(cols) < last[:, None])).astype(np.float32)


def blur(a, radius):
    # Three separable boxes give a soft penumbra. Extend walls to atlas edges.
    for _ in range(3):
        for axis in (0, 1):
            pad = [(0, 0), (0, 0)]
            pad[axis] = (radius+1, radius)
            s = np.pad(a, pad, mode="edge").cumsum(axis=axis)
            w = 2*radius+1
            a = (s[w:]-s[:-w] if axis == 0 else s[:, w:]-s[:, :-w])/w
    return a


def bake(out, parts, origin, size, base=0., tabletop=False):
    scale = np.array(out.shape[::-1])/size
    cover = np.zeros_like(out, dtype=np.float32)
    bands = ((.018,.018,.4),(.037,.033,.23),(.081,.075,.21),(.177,.132,.16)) if tabletop else (
        (.064,.065,.31),(.145,.127,.23),(.393,.256,.23),(.803,.48,.28),(1.42,.886,.14))
    for altitude, softness, weight in bands:
        occ = silhouette(parts, origin, scale, base+altitude, out.shape)
        cover += weight*blur(occ, max(1, round(scale.mean()*softness)))
    assert np.isfinite(cover).all() and cover.max() > .12, parts[0][0]
    print(parts[0][0], "mean occlusion", round(float(cover.mean()), 4), flush=True)
    out[:] = np.clip(cover*255, 0, 255).round().astype(np.uint8)


def atlas():
    pixels = np.zeros((H, W, 4), np.uint8)
    feast = [instance("FeastEnds")]
    court = [instance("CourtCrown", 48), instance("CourtScreen"), instance("SeatDais"),
             instance("SeatThrone", 42, 0, .85)]
    gaol = [instance("GaolSluice"), instance("GaolWatch")]
    for s in (-1, 1):
        for x in range(0, 49, 6):
            court.append(instance("CourtPier", x, 7.85*s))
            gaol.append(instance("GaolPier", x, 5.5*s, facing=s))
            if x == 48:
                continue
            feast.append(instance("FeastPier", x, 6*s))
            feast.append(instance("FeastWall" if x else "FeastPass", x+3, 12*s, facing=s))
            court.append(instance("CourtDoor" if x == 24 and s == 1 else "CourtWall", x+3, 12*s, facing=s))
            opened = x+3 in ((15, 33) if s == 1 else (9, 39))
            cell = "Entry" if x == 24 else "Open" if opened else "Cell"
            gaol.append(instance("Gaol"+cell, x+3, s*5.5, facing=s))
        for i, x in enumerate((11, 17, 27, 33)):
            other = (i % 2 == 0) == (s > 0)
            feast.append(instance("FeastSupper" if other else "FeastBoard", x, 3.87*s, facing=-1 if i>=2 else 1))
        feast.append(instance("SeatBrazier", 39.5, 4.35*s))
        for x in (7, 19, 31, 36):
            court.append(instance("SeatBrazier", x, (4.2 if x == 36 else 5.9)*s))

    for channel, parts in enumerate((feast, court, gaol)):
        bake(pixels[:, :, channel], parts, (0, -12), (48, 24))
    for i, name in enumerate(("FeastBoard", "FeastSupper")):
        bake(pixels[i*256:i*256+256, :1024, 3], [instance(name)], (-3.072, -.768),
             (6.144, 1.536), .842, True)
    bake(pixels[:, 1024:1536, 3], [instance("GaolWatch")], (2.3, -2.85), (2, 4), .987, True)
    bake(pixels[512:, :1024, 3], [instance("SeatThrone", 42, 0, .85)], (37, -3), (12, 6), .85)
    yard = [instance("Yard"+key) for key in ("Gate", "Edge", "Stage")]
    bake(pixels[:512, 1536:, 3], yard, (-6.4, -.2), (12.8, 12.8))
    # The moving figure casts live shadows. Don't leave ghost boots behind.
    deck = [instance("YardStage")]
    bake(pixels[512:, 1536:, 3], deck, (-2.56, 4.), (5.12, 5.76), .48)
    assert pixels[:, :, :3].mean() < 95
    # Alpha is data. Prevent PNG importers from infilling fully transparent
    # texels over the three independent floor masks.
    pixels[:, :, 3] = np.maximum(pixels[:, :, 3], 1)
    return pixels


def chunk(tag, data):
    return struct.pack(">I", len(data))+tag+data+struct.pack(">I", zlib.crc32(tag+data))


if __name__ == "__main__":
    data = b"".join(b"\0"+row.tobytes() for row in atlas())
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 6, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(data, 7))+chunk(b"IEND", b""))
    (ROOT / "KeepContacts.png").write_bytes(png)
