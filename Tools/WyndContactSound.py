"""Original Wynd surface responses, synthesised offline with Blender's NumPy.

Run this file first in Blender, then in the Unreal import commandlet.
Only the nine WyndImpact{Wood,Stone,Metal}{A,B,C} cues are touched.
"""
from pathlib import Path
import sys
import wave

sys.path.insert(0, str(Path(__file__).resolve().parent))
from SidearmSound import RATE, ROOT, import_sounds, samples


DURATIONS = {"Wood": .36, "Stone": .39, "Metal": .52}
CUES = {f"WyndImpact{material}{letter}": duration
        for material, duration in DURATIONS.items() for letter in "ABC"}


def response(material, take):
    import numpy as np

    # Vary contact strength, damping and grain independently. Leave a short
    # quiet pre-roll so the contact cuts through the player's own movement.
    rng = np.random.default_rng(519701 + 331 * list(DURATIONS).index(material) + take)
    lead = samples((.026, .036, .031)[take])
    length = samples(DURATIONS[material])
    t = np.arange(length - lead) / RATE
    pitch = (1., .918, 1.087)[take]
    decay = (1., 1.085, .939)[take]
    bus = np.zeros_like(t)

    def filter_band(signal, low, high):
        n = 2 * len(signal)
        hz = np.fft.rfftfreq(n, 1 / RATE)
        bottom = (hz / low)**4
        gain = (bottom / (1 + bottom)) / (1 + (hz / high)**6)
        return np.fft.irfft(np.fft.rfft(signal, n) * gain, n)[:len(signal)]

    def grain(at, low, high, level, life, attack=.00032):
        # Correlate short transients with the longer motion underneath.
        start = samples(at)
        clock = t[:min(len(t) - start, samples(8 * life))]
        noise = filter_band(rng.standard_normal(len(clock)), low, high)
        env = (1 - np.exp(-clock / attack)) * np.exp(-clock / life)
        bus[start:start + len(clock)] += level * noise * env / np.std(noise)

    def modes(bank, level=1., at=0., spread=.032):
        start = samples(at)
        clock = t[:len(t) - start]
        env = 1 - np.exp(-clock * 3300)
        for frequency, weight, life in bank:
            hz = frequency * pitch * rng.uniform(1 - spread, 1 + spread)
            damping = np.exp(-clock / (life * decay * rng.uniform(.86, 1.12)))
            # Near-degenerate modes split slightly on irregular edges,
            # so resonances beat and decay instead of holding a pure note.
            phase = 2 * np.pi * hz * clock
            motion = np.sin(phase + rng.uniform(-np.pi, np.pi))
            for partial in (.76, .51, .37):
                motion += partial * np.sin(phase * rng.uniform(.93, 1.07) + rng.uniform(-np.pi, np.pi))
            bus[start:] += level * weight * env * damping * motion * .62

    if material == "Wood":
        # Hollow board resonance, drier upper ridges and the closely spaced
        # secondary ticks of fibres separating under the first knock.
        modes([(134, .48, .034), (237, .32, .029), (438, .22, .022),
               (754, .2, .016), (1332, .22, .011), (1927, .19, .007)])
        grain(0, 660, 5100, .59, .007)
        grain(.001, 180, 970, .48, .031)
        for at in sorted(rng.uniform(.004, .063, 10)):
            grain(at, 1760, 7900, .44 * np.exp(-at * 24), rng.uniform(.002, .005))
        grain(.035, 480, 3200, .097, .038, .002)
        for at in rng.uniform(.066, .144, 5):
            grain(at, 870, 3700, .082 * np.exp(-at * 8), .0041)
    elif material == "Stone":
        # Stony crack followed by a handful of loose grit. Each chip has
        # a different clink and a smaller, more heavily damped second tap.
        modes([(215, .35, .019), (424, .23, .023), (920, .18, .015),
               (1618, .23, .016), (2867, .31, .009), (3880, .27, .007)])
        grain(0, 1300, 9000, .49, .011)
        grain(.001, 260, 1850, .43, .027)
        grain(.007, 1690, 5100, .14, .048, .004)
        for at in sorted(rng.uniform(.011, .194, 24)):
            hz = rng.uniform(1170, 4500)
            weight = rng.uniform(.24, .61) * np.exp(-at * 9.7)
            modes([(hz, 1., .0037), (hz * 1.57, .52, .0025)], weight, at)
            grain(at, 1180, 8600, weight * .84, .0031)
            grain(at + rng.uniform(.008, .034), 2200, 8100, weight * .26, .0024)
    else:
        # A flexing panel, with several closely spaced pairs of ringing
        # partials. Dampen the high end quickly to avoid a sustained whistle.
        modes([(218, .21, .034), (383, .24, .04), (562, .14, .032),
               (832, .13, .032), (960, .13, .04), (1341, .13, .071),
               (1733, .081, .094), (2069, .144, .058), (2385, .16, .043),
               (3341, .12, .04), (3807, .117, .036), (4933, .142, .026),
               (6399, .09, .018)], spread=.018)
        grain(0, 2050, 11200, .56, .011)
        grain(.001, 310, 2400, .29, .029)
        grain(.003, 3000, 8200, .15, .036)
        for at in rng.uniform(.016, .076, 5):
            grain(at, 1440, 8300, .24 * np.exp(-at * 19), .008)

    # Early, slightly diffuse reflections with a shared acoustic scale.
    # Keep the short tail mono, as world placement supplies the panning.
    room = filter_band(bus, 190, 4900)
    for at, gain in ((.009, .14), (.018, -.102), (.031, .087), (.049, -.057), (.073, .038)):
        offset = samples(at + rng.uniform(-.0012, .0012))
        bus[offset:] += gain * room[:-offset]
    n = len(t)
    air = filter_band(rng.standard_normal(n), 260, 4400) * np.exp(-t * 17)
    air *= np.clip((t - .007) * 100, 0, 1)
    bounce = np.fft.irfft(np.fft.rfft(room, 2*n) * np.fft.rfft(air, 2*n))[:n]
    bus += .186 * bounce * np.linalg.norm(bus) / np.linalg.norm(bounce)
    bus = filter_band(bus, 90, 13400)
    bus[:12] *= np.linspace(0, 1, 12)
    bus[-samples(.03):] *= np.linspace(1, 0, samples(.03))
    # Gentle saturation on the sharpest peaks. Match the first 80 ms
    # across takes so that a fresh variation doesn't cause a volume jump.
    attack = bus[:samples(.080)]
    bus = np.tanh(.32 * bus / np.sqrt(np.mean(attack**2)))
    bus *= min(.84 / np.max(np.abs(bus)), .226 / np.sqrt(np.mean(bus[:samples(.080)]**2)))
    return np.pad(bus, (lead, 0))


def bake():
    import numpy as np

    ROOT.mkdir(parents=True, exist_ok=True)
    for material in DURATIONS:
        for take, letter in enumerate("ABC"):
            name = f"WyndImpact{material}{letter}"
            cue = response(material, take)
            peak = np.max(np.abs(cue))
            assert len(cue) == samples(CUES[name]) and np.isfinite(cue).all()
            assert peak < .85 and cue[0] == cue[-1] == 0.
            with wave.open(str(ROOT / (name + ".wav")), "wb") as out:
                out.setparams((1, 2, RATE, len(cue), "NONE", ""))
                out.writeframes(np.rint(cue * 32767).astype("<i2").tobytes())
            print(name, "peak", round(peak, 3), "rms", round(np.mean(cue**2)**.5, 4))


if __name__ == "__main__":
    try:
        import unreal
    except ImportError:
        bake()
    else:
        import_sounds(unreal, CUES)
