"""Bake in Blender, then import in Unreal. No direct signal in the stereo returns."""
from pathlib import Path
import sys
import wave

sys.path.insert(0, str(Path(__file__).resolve().parent))
from SidearmSound import ACTION, AUTOMATIC, ROOT, RATE, import_sounds, mix, samples


# Duration, mid-band decay time, high cut, diffuse energy fraction, wet/dry
# level in dB. Each early arrival has a delay in ms, a signed gain and a pan.
SPACES = {
    "Armory": (.56, .50, 7600, .58, -8.0,
               [(9, .83, -.55), (14, .74, .72), (21, -.55, -.32),
                (32, .46, .47), (46, .29, -.75)]),
    "Home": (.44, .34, 2900, .76, -12.0,
             [(13, .75, .48), (22, -.52, -.53), (36, .38, .17)]),
    "Street": (1.16, 1.12, 5000, .47, -7.2,
               [(33, .39, .67), (68, .68, -.75), (112, -.74, .43),
                (169, .58, -.42), (245, .29, .83), (298, -.16, -.33)]),
    "Country": (1.36, 1.29, 2800, .70, -14.0,
                [(162, .36, -.42), (242, .61, .77), (354, .44, -.38),
                 (476, -.17, .32)]),
}
FAMILIES = {"Rifle": "ABCD", "Compact": "ABCD", "Shot": "ABC"}


def bake():
    import numpy as np

    def unit(signal):
        return signal / np.linalg.norm(signal)

    def filter_band(x, low, high):
        bins = np.fft.rfftfreq(len(x), 1 / RATE)[:, None]
        gain = (1 - 1 / (1 + (bins / low)**4)) / (1 + (bins / high)**6)
        return np.fft.irfft(np.fft.rfft(x, axis=0) * gain, len(x), axis=0)

    def response(seed, duration, decay, cutoff, diffuse, taps):
        rng = np.random.default_rng(seed)
        n = samples(duration)
        early = np.zeros((n, 2))
        for delay, strength, pan in taps:
            for c, side in enumerate((-1, 1)):
                at = samples((delay - .31 * pan * side) / 1000)
                early[at, c] = strength * np.sqrt(1 + side * pan)
        # The dense field has a shared centre and decorrelated sides. High
        # frequencies dissipate faster than the lower part of the reflection.
        t = np.arange(n)[:, None] / RATE - taps[0][0] / 1000
        noise = rng.standard_normal((n, 2)) + .72 * rng.standard_normal((n, 1))
        body = filter_band(noise, 120, 1800)
        air = filter_band(noise, 1800, cutoff)
        rise = np.clip(t / (.05 * decay), 0, 1)
        late = rise * (body * 10**(-3*t/decay) + air * 10**(-6*t/decay))
        return np.sqrt(1-diffuse)*unit(filter_band(early, 105, cutoff)) + np.sqrt(diffuse)*unit(late)

    for index, (space, spec) in enumerate(SPACES.items()):
        duration, decay, cutoff, diffuse, level, taps = spec
        impulse = response(9721 + index, duration, decay, cutoff, diffuse, taps)
        for family, letters in FAMILIES.items():
            # Pool only the opening transients so mechanical details don't
            # repeat as a separate click. Use one stereo return per family.
            attacks = []
            for letter in letters:
                with wave.open(str(ROOT / f"Wynd{family}{letter}.wav"), "rb") as source:
                    assert source.getframerate() == RATE and source.getnchannels() == 1
                    x = np.frombuffer(source.readframes(samples(.093)), "<i2") / 32768.
                x[samples(.038):] *= np.linspace(1, 0, len(x)-samples(.038))**2
                attacks.append(x)
            n = len(impulse)
            size = n + len(attacks[0])
            direct = np.fft.rfft(np.mean(attacks, axis=0), size)
            echoes = np.fft.rfft(impulse, size, axis=0)
            wet = np.fft.irfft(echoes * direct[:, None], size, axis=0)[:n]
            wet[:samples((taps[0][0]-1)/1000)] = 0
            wet[-1200:] *= np.linspace(1, 0, 1200)[:, None]
            wet = unit(wet) * np.mean(np.linalg.norm(attacks, axis=1)) * 10**(level/20)
            assert np.isfinite(wet).all() and 0 < np.abs(wet).max() < .85
            name = f"WyndEcho{family}{space}"
            with wave.open(str(ROOT / (name + ".wav")), "wb") as out:
                out.setparams((2, 2, RATE, n, "NONE", ""))
                out.writeframes(np.rint(wet * 32767).astype("<i2").tobytes())
            print(name, "peak", round(np.abs(wet).max(), 3))


if __name__ == "__main__":
    try:
        import unreal
    except ImportError:
        mix(ACTION)
        mix(AUTOMATIC)
        bake()
    else:
        lengths = {**ACTION, **AUTOMATIC}
        keys = [f"Wynd{family}{letter}" for family, letters in FAMILIES.items() for letter in letters]
        import_sounds(unreal, {k: lengths[k] for k in keys})
        import_sounds(unreal, {f"WyndEcho{family}{space}": spec[0]
                               for family in FAMILIES for space, spec in SPACES.items()}, channels=2)
