"""Render the bay's six surface banks with Blender in background mode.

Run from the project root. Source and CC BY credit are in docs/assets.md.
Each bank has six 240 ms mono strikes at 24 kHz, in FHoofSounds order.
"""
from hashlib import sha256
from pathlib import Path
from urllib.request import Request, urlopen
import wave

import aud
import numpy as np

SOURCE = "https://upload.wikimedia.org/wikipedia/commons/6/60/WWS_Clatterofhorseshoesonthepavement.ogg"
HASH = "5c0e7b589f2c3cdcf4613702c628501ddfb4a4a31a8582a79cc7eb92d64eeb85"
ROOT = Path(__file__).resolve().parents[1]
RATE, COUNT = 24000, 5760
PEAKS = (3.1075, 3.3902, 3.674, 11.5244, 12.40, 21.2075)
t = np.arange(COUNT) / RATE
rng = np.random.default_rng(65418)


def recording():
    path = ROOT / 'Saved/Dev/BayCanter/Pavement.ogg'
    if not path.exists():
        path.parent.mkdir(exist_ok=True, parents=True)
        with urlopen(Request(SOURCE, headers={'User-Agent': 'BlackthornDevelopment/1.0'}), timeout=30) as src:
            data = src.read()
        if sha256(data).hexdigest() != HASH:
            raise ValueError("Unexpected Work With Sounds recording")
        path.write_bytes(data)
    assert sha256(path.read_bytes()).hexdigest() == HASH
    take = aud.Sound.file(str(path)).rechannel(1).resample(RATE, True).cache()
    return take.data().reshape(-1).copy()


def band(x, lo, hi):
    f = np.fft.rfftfreq(COUNT * 2, 1 / RATE)
    response = (1 - np.exp(-(f / lo)**2)) / (1 + (f / hi)**4)
    return np.fft.irfft(np.fft.rfft(x, n=COUNT * 2) * response)[:COUNT]


def unit(x):
    return x / max(np.max(abs(x)), 1e-8)


def strike(raw, peak, surface):
    # Keep the heel and toe together, but remove the neighbouring foot.
    mid = round(peak * RATE)
    s = raw[mid - 1080:mid + 3800]
    onset = np.flatnonzero(abs(s) > .08 * max(abs(s)))[0]
    s = s[max(0, onset - 48):]
    # Pace the shoe, soften the high end, and vary ground pressure and grit.
    speed, cutoff, shoe, weight, debris, length, level = (
        (1.02, 8800, 1.0, .29, .04, .030, .70),  # stone
        (.92,  6200, .95, .42, .06, .052, .64),  # bridge
        (.93,  4100, .72, .51, .45, .054, .51),  # gravel
        (.86,  1020, .47, .80, .16, .071, .31),  # grass
        (.95,  3600, .59, .38, .70, .108, .45),  # water
        (.98,  3700, .80, .41, .05, .031, .56),  # boards
    )[surface]

    def hit(rate, low, high):
        x = np.interp(t * RATE * rate, np.arange(len(s)), s, right=0)
        return unit(band(x, low, high))

    # The close perspective needs the lower, weight-bearing sound as well
    # as the sharp clatter picked up by the microphone across the road.
    y = shoe * hit(speed, 170, cutoff) + weight * hit(.64, 48, 395)
    y += .44 * weight * hit(.53, 45, 165)
    if surface in (0, 1):
        # A diffuse return from the lane or the bridge parapet.
        ir = band(rng.normal(size=COUNT), 350, 4900) * np.exp(-t / .041) * (t > .021)
        reflection = np.fft.irfft(np.fft.rfft(ir, n=2*COUNT) * np.fft.rfft(y, n=2*COUNT))
        y += .10 * unit(reflection[:COUNT])
    if surface in (1, 5):
        # Reflections from the parapet, or a higher, shorter board knock.
        box = hit(.62 if surface == 1 else .79, 120, 720 if surface == 1 else 1220)
        for delay, gain in ((.008, .26), (.027, .15), (.063, .10)):
            n = round(delay * RATE * (1 if surface == 1 else .58))
            y[n:] += box[:-n] * gain
    scatter = rng.normal(size=COUNT)
    if surface == 2:
        scatter *= rng.random(COUNT)**9
    grit = band(scatter, 200, (3200, 2900, 4900, 1500, 2800, 3300)[surface])
    if surface == 4:
        for _ in range(24):
            dt = np.maximum(t - rng.uniform(.005, .136), 0)
            grit += 1.6 * np.sin(2 * np.pi * rng.uniform(430, 1740) * dt * (1 + 14 * dt)) * np.exp(-153 * dt)
    y += debris * unit(grit * np.minimum(1, t / .009) * np.exp(-t / length))
    y *= np.minimum(1, t / .0015) * np.clip((.24 - t) / .06, 0, 1)
    return unit(np.tanh(1.04 * unit(y))) * level


source = recording()
with wave.open(str(ROOT / 'docs/design/characters/BayHooves.wav'), 'wb') as out:
    out.setparams((1, 2, RATE, 0, 'NONE', 'NONE'))
    for ground in range(6):
        for time in PEAKS:
            out.writeframes((strike(source, time, ground) * 32767).astype('<i2').tobytes())
