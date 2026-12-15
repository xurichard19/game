"""Run in Blender to mix the Wynd one-shots, then in Unreal to import them."""
import hashlib
from pathlib import Path
import sys
import wave
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from WyndSources import ROOT, download

RATE = 44100
LENGTHS = {"WyndShotA": .51, "WyndShotB": .51, "WyndShotC": .51,
           "WyndReload": 1.55, "WyndPickup": .45, "WyndImpact": .36}
ARMOUR = {"WyndHarness": .32, "WyndClasp": .27}
ARCHIVE = "sfx_breaking_and_falling.zip"
FILES = {
    "silencer.wav": "e851d01faf5674f80d1f881ed9299edcdecfeff1cca512a014ff8e694349059c",
    "gunreload1.wav": "685cac6a184e3cc3ec09a25b6ddb1d6feffd86d469778f339aa423d384035c50",
    "clipload1.wav": "1cdc10c50a26834ce7562a5f2925b9aa1118e3bb58a86fea80f34558bf2c5101",
    "clipload2.wav": "a5441641e7e9ede24f3ac311642e06265c6f480e3b1ba4b92c19c81c3a5e4d86",
    ARCHIVE: "e6ee04d91c5f4d30cfda1260d2c9d1faf96fda36319287215fbd07bcb1a80451",
}


def samples(seconds):
    return round(seconds * RATE)


def mix(armour):
    import aud
    import numpy as np
    ROOT.mkdir(parents=True, exist_ok=True)
    lengths = ARMOUR if armour else LENGTHS
    for name, digest in FILES.items():
        if armour and name != ARCHIVE:
            continue
        path = download("https://opengameart.org/sites/default/files/" + name, ROOT / name)
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected source data in {path}")
    clips = (("metal_falling_05", "metal_hit_01", "metal_hit_06", "misc_04") if armour else
             ("rock_hit_01", "rock_breaking_02", "hit_01", "wood_hit_03"))
    with ZipFile(ROOT / ARCHIVE) as pack:
        for name in clips:
            (ROOT / (name + ".ogg")).write_bytes(pack.read("bfh1_" + name + ".ogg"))

    def read(name):
        sound = aud.Sound(str(ROOT / name)).rechannel(1).resample(RATE, True)
        return sound.data().reshape(-1).astype(float)

    def band(track, low, high):
        # Zero-pad to avoid wrapping a sharp attack into the end of the cue.
        n = len(track) + samples(.15)
        freq = np.fft.rfftfreq(n, 1 / RATE)
        bass = (freq / low)**4
        response = bass / (1 + bass) / (1 + (freq / high)**6)
        return np.fft.irfft(np.fft.rfft(track, n) * response, n)[:len(track)]

    def normalized(track):
        return track / np.abs(track).max()

    def layer(bus, track, at, gain, speed=1):
        start = samples(at)
        index = np.arange(0, len(track) - 1, speed)[:len(bus) - start]
        audio = np.interp(index, np.arange(len(track)), track)
        audio[:12] *= np.linspace(0, 1, 12)
        audio[-400:] *= np.linspace(1, 0, 400)
        bus[start:start + len(audio)] += normalized(audio) * gain

    def save(name, bus, peak):
        # Keep the early reflections short. Long room tails belong to the level.
        room = band(bus, 160, 3600)
        for delay, gain in ((.014, .092), (.029, -.066), (.053, .048), (.097, .031)):
            offset = samples(delay)
            bus[offset:] += gain * room[:-offset]
        bus[-1200:] *= np.linspace(1, 0, 1200)
        track = peak * normalized(np.tanh(bus * 1.95))
        assert len(track) == samples(lengths[name]) and np.isfinite(track).all()
        with wave.open(str(ROOT / (name + ".wav")), "wb") as out:
            out.setparams((1, 2, RATE, len(track), "NONE", ""))
            out.writeframes(np.rint(track * 32767).astype("<i2").tobytes())
        print(name, "peak", round(max(abs(track)), 2), "rms", round(np.mean(track**2)**.5, 4))

    if armour:
        rng = np.random.default_rng(27193)
        friction = read("misc_04.ogg")
        links = [band(read(name), 1250, 10600) for name in ("metal_hit_01.ogg", "metal_falling_05.ogg")]

        # Many slightly offset contacts form one soft sweep of mail.
        bus = np.zeros(samples(lengths["WyndHarness"]))
        t = np.arange(len(bus)) / RATE
        sweep = np.exp(-((t - .121) / .075)**2)
        layer(bus, band(rng.normal(size=len(t)), 210, 2600) * sweep, 0, .13)
        layer(bus, band(friction, 220, 2100), .006, .13, .85)
        for i, at in enumerate(sorted(rng.uniform(.014, .214, 22))):
            volume = rng.uniform(.061, .17) * sweep[samples(at)]
            layer(bus, links[i % 2][:samples(.065)], at, volume, rng.uniform(.56, 1.15))
        save("WyndHarness", bus, .25)

        # A low rubbing sound leads into a muted tap and its small return.
        bus = np.zeros(samples(lengths["WyndClasp"]))
        layer(bus, band(friction, 180, 2850), 0, .23, .82)
        layer(bus, band(read("metal_hit_06.ogg"), 155, 3300), .091, .34, .87)
        layer(bus, links[0], .138, .115, .67)
        save("WyndClasp", bus, .30)
        return

    rng = np.random.default_rng(41109)
    snap = band(read("clipload1.wav"), 110, 11500)
    click = band(read("clipload2.wav"), 160, 9800)
    pop = band(read("silencer.wav")[:samples(.24)], 110, 6700)
    thud = band(read("wood_hit_03.ogg"), 70, 1400)
    hit = band(read("hit_01.ogg"), 185, 8800)
    for variant, pitch in zip("ABC", (1, .962, 1.039)):
        bus = np.zeros(samples(.51))
        t = np.arange(len(bus)) / RATE
        air = band(rng.standard_normal(len(t)), 230, 3350) * np.exp(-t * 17)
        bass = np.sin(2 * np.pi * (92*t + 2.1 * (1 - np.exp(-t * 67)))) * np.exp(-t * 38)
        layer(bus, pop, 0, .64, .76 * pitch)
        layer(bus, bass, 0, .46, pitch)
        layer(bus, thud, 0, .38, 1.23 / pitch)
        layer(bus, hit, .001, .29, 1.08 * pitch)
        layer(bus, air, .001, .30)
        layer(bus, click[samples(.056):], rng.uniform(.009, .016), .38, .80 / pitch)
        layer(bus, snap[samples(.080):], rng.uniform(.039, .049), .20, 1.08 * pitch)
        save("WyndShot" + variant, bus, .88)

    # Align the three strongest accents to the first-person animation.
    foley = band(read("gunreload1.wav"), 105, 12000)
    bus = np.zeros(samples(1.55))
    layer(bus, foley[:samples(.38)], .080, .51)
    layer(bus, foley[samples(.59):samples(1.15)], .63, .20)
    layer(bus, snap, .731, .36)
    layer(bus, foley[samples(1.18):], 1.117, .67)
    layer(bus, click, 1.103, .27, .854)
    save("WyndReload", bus, .80)

    bus = np.zeros(samples(.45))
    layer(bus, snap, .003, .49, .83)
    layer(bus, click, .13, .31, 1.12)
    save("WyndPickup", bus, .70)

    bus = np.zeros(samples(.36))
    layer(bus, read("rock_hit_01.ogg"), 0, .52, .88)
    layer(bus, hit, .001, .36, 1.32)
    layer(bus, read("rock_breaking_02.ogg")[:samples(.38)], .041, .25, 1.23)
    save("WyndImpact", bus, .63)


def import_sounds(ue, lengths):
    assets = ue.EditorAssetLibrary
    for name, duration in lengths.items():
        task = ue.AssetImportTask()
        task.filename = str(ROOT / (name + ".wav"))
        task.destination_path = "/Game/Audio"
        task.automated = True
        task.replace_existing = True
        task.save = False
        ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        sound = assets.load_asset("/Game/Audio/" + name)
        assert isinstance(sound, ue.SoundWave) and task.imported_object_paths
        sound.set_editor_property("looping", False)
        sound.set_editor_property("loading_behavior", ue.SoundWaveLoadingBehavior.FORCE_INLINE)
        assert not sound.get_editor_property("looping")
        assert sound.get_editor_property("num_channels") == 1
        assert abs(sound.get_editor_property("duration") - duration) < .001
        assert assets.save_loaded_asset(sound, only_if_is_dirty=False)
        ue.log(f"WYND_SFX {sound.get_path_name()} {duration:.3f} s")


def main(armour=False):
    try:
        import unreal
    except ImportError:
        mix(armour)
    else:
        import_sounds(unreal, ARMOUR if armour else LENGTHS)


if __name__ == "__main__":
    main()
