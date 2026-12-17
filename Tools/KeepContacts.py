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
        # Room placements also carry an arbitrary heading and scale.
        level=(height-pos[2])/flip[1] if isinstance(flip,tuple) else height-pos[2]
        above = tris[:, :, 2] > level
        mask = above.any(axis=1) & ~above.all(axis=1)
        if not mask.any():
            continue
        t = tris[mask]
        sides = above[mask]
        i, j = np.where(sides != np.roll(sides, -1, axis=1))
        a, b = t[i, j], t[i, (j+1)%3]
        u = (level-a[:, 2:3])/(b[:, 2:3]-a[:, 2:3])
        xy=a[:, :2]+(b[:, :2]-a[:, :2])*u
        p=(xy@flip[0] if isinstance(flip,tuple) else xy*flip)+pos[:2]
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
    hall = [instance("GrandEnds"), instance("SeatDais", -2), instance("SeatThrone", 40, 0, .85),
            instance("RoyalScreen"), instance("PorterScreen")]
    court = [instance("CourtCrown", 48), instance("CourtScreen"), instance("GrandRail", z=-9)]
    gaol = [instance("GaolSluice"), instance("GaolWatch")]
    for s in (-1, 1):
        gaol.append(instance("GaolWard", 30+6*s, facing=s))
        for x in range(0, 49, 6):
            court.append(instance("CourtPier", x, 7.85*s))
            gaol.append(instance("GaolPier", x, 5.5*s, facing=s))
            if x == 48:
                continue
            hall.append(instance("FeastPier", x, 6*s))
            hall.append(instance("FeastPass" if x in (0,36) else "FeastWall", x+3, 12*s, facing=s))
            court.append(instance("CourtDoor" if x == 36 or (x == 24 and s == 1) else "CourtWall", x+3, 12*s, facing=s))
            opened = x+3 in ((15, 33) if s == 1 else (9, 39))
            cell = "Entry" if x == 24 or (x == 30 and s < 0) else "Open" if opened else "Cell"
            gaol.append(instance("Gaol"+cell, x+3, s*5.5, facing=s))
        for x in (3, 9):
            other = (x == 3) == (s > 0)
            turn = (np.array([[0,s],[-s,0]]),1.)
            court.append(instance("FeastSupper" if other else "FeastBoard", x, 3*s, facing=turn))
        for x in (11.96, 23.96, 33.58):
            hall.append(instance("SeatBrazier", x, 4.43*s))

    for channel, parts in enumerate((hall, court, gaol)):
        bake(pixels[:, :, channel], parts, (0, -12), (48, 24))
    for i, name in enumerate(("FeastBoard", "FeastSupper")):
        bake(pixels[i*256:i*256+256, :1024, 3], [instance(name)], (-3.072, -.768),
             (6.144, 1.536), .842, True)
    bake(pixels[:, 1024:1536, 3], [instance("GaolWatch")], (2.3, -2.85), (2, 4), .987, True)
    bake(pixels[512:, :1024, 3], [instance("SeatThrone", 40, 0, .85),instance("RoyalScreen")], (35, -3), (12, 6), .85)
    yard = [instance("Yard"+key) for key in ("Gate", "Edge", "Stage", "Relics")]
    bake(pixels[:512, 1536:, 3], yard, (-6.4, -.2), (12.8, 12.8))
    # The moving figure casts live shadows. Don't leave ghost boots behind.
    deck = [instance("YardStage"), instance("YardRelics")]
    bake(pixels[512:, 1536:, 3], deck, (-2.56, 4.), (5.12, 5.76), .48)
    assert pixels[:, :, :3].mean() < 95
    # Alpha is data. Prevent PNG importers from infilling fully transparent
    # texels over the three independent floor masks.
    pixels[:, :, 3] = np.maximum(pixels[:, :, 3], 1)
    return pixels


def chunk(tag, data):
    return struct.pack(">I", len(data))+tag+data+struct.pack(">I", zlib.crc32(tag+data))


def overhead(triangles, size):
    """Topmost surface at each texel of the 10 m square below the parapet."""
    depth = np.full((size, size), -40., np.float32)
    points = triangles.copy()
    points[:, :, :2] = (points[:, :, :2]-(-5., 15.75))*(size/10.)-.5
    start = np.clip(np.ceil(points[:, :, :2].min(1)), 0, size).astype(int)
    end = np.clip(np.floor(points[:, :, :2].max(1))+1, 0, size).astype(int)
    counts = (end-start).prod(1)
    # Bound memory even for the large triangles on the outside of the shelf.
    budget = counts.cumsum()
    i = 0
    while i < len(counts):
        limit = (budget[i-1] if i else 0) + 700000
        j = max(i+1, int(np.searchsorted(budget, limit, side='right')))
        run = counts[i:j]
        f = np.repeat(np.arange(i,j), run)
        i = j
        if not len(f):
            continue
        v,u = np.divmod(np.arange(len(f))-np.repeat(run.cumsum()-run,run), end[f,0]-start[f,0])
        u += start[f,0]
        v += start[f,1]
        a,b,c = points[f].transpose(1,2,0)
        b,c = b-a,c-a
        x,y = u-a[0],v-a[1]
        den = b[0]*c[1]-b[1]*c[0]
        den[abs(den)<1.e-8] = np.nan
        p = (x*c[1]-y*c[0])/den
        q = (b[0]*y-b[1]*x)/den
        hit = (p>=0.) & (q>=0.) & (p+q<=1.)
        z = a[2] + p*b[2] + q*c[2]
        np.maximum.at(depth, (v[hit],u[hit]), z[hit])
    return depth


def burial(size=1024):
    """Bake the rock shelf separately so the slope and loose remains agree."""
    raw = (ROOT / 'ValeYardOssuary.btk').read_bytes()
    _, vertices, faces, slots = struct.unpack_from('<4I', raw)
    finish = np.ndarray((faces,), 'u1', raw, 16+32*slots+13*vertices+4, (41,))
    tris = mesh('YardOssuary')
    ground = overhead(tris[finish==85], size)
    obj = overhead(tris[finish!=85], size)
    assert (ground[96:-96,96:-96]>-20.).all()
    # Fine shadows under extremities, soft under the ribs and dense at
    # the bases of boulders. Keep elevation in the independent alpha block.
    delta = obj-ground
    mass = np.clip((delta+.004)*95.,0.,1.)
    pebble = blur(mass,1)
    shade = blur(mass,5)
    foot = blur(mass,17)
    field = np.stack((pebble,shade,foot,np.clip((ground+15.)*.2,.005,1.)),axis=2)
    assert np.isfinite(field).all() and .03<mass.mean()<.95
    print("Burial shelf coverage",round(float(mass.mean()),4))
    return (field*255.).round().astype(np.uint8)


def save(name, pixels):
    h,w,_ = pixels.shape
    data = b"".join(b"\0"+row.tobytes() for row in pixels)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(data, 7))+chunk(b"IEND", b""))
    (ROOT / name).write_bytes(png)


if __name__ == "__main__":
    save("KeepContacts.png", atlas())
    save("BoneContacts.png", burial())
