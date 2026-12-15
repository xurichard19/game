"""Stage the freely redistributable Wynd sources in Saved, from the project root."""
import array
import hashlib
import json
import math
from pathlib import Path
from urllib.request import Request, urlopen
import wave

ROOT = Path(__file__).resolve().parents[1] / "Saved/Dev/WyndSources"
GOODS = {"ValePail": "wooden_bucket_01", "ValeHamper": "wicker_basket_01",
         "ValeOnion": "yellow_onion", "ValeSeaChest": "wooden_crate_02"}


def download(url, path):
    if not path.exists():
        req = Request(url, headers={"User-Agent": "BlackthornDevelopment/1.0"})
        with urlopen(req, timeout=90) as src:
            data = src.read()
        path.write_bytes(data)
    return path


def stage():
    (ROOT/"textures").mkdir(parents=True, exist_ok=True)
    for name in [*GOODS.values(), "wood_planks"]:
        manifest = download("https://api.polyhaven.com/files/"+name,
                            ROOT/("planks.json" if name=="wood_planks" else name+".json"))
        info = json.loads(manifest.read_bytes())
        if name=="wood_planks":
            files = [info[k]["2k"]["jpg"] for k in ("Diffuse", "arm", "nor_dx")]
        else:
            scene = info["gltf"]["1k"]["gltf"]
            files = [scene, *scene["include"].values()]
        for entry in files:
            url = entry["url"]
            assert url.startswith("https://dl.polyhaven.org/file/ph-assets/")
            dest = ROOT/"textures" if name!="wood_planks" and url.endswith(".jpg") else ROOT
            path = download(url, dest/Path(url).name)
            assert hashlib.md5(path.read_bytes()).hexdigest()==entry["md5"], path

    track = download("https://opengameart.org/sites/default/files/fire.wav", ROOT/"fire.wav")
    assert hashlib.sha256(track.read_bytes()).hexdigest()=="85ca0cc60d0c037fff8b185e31ad1fcdbda6ce45eee17c3ee1318d1b8f59e330"
    # A mono emitter lets Unreal pan and attenuate the loop at the hearth.
    with wave.open(str(track), 'rb') as src:
        assert (src.getsampwidth(),src.getnchannels(),src.getframerate())==(4,2,44100)
        stereo = array.array('i', src.readframes(src.getnframes()))
    frames = [(l+r)/4294967296 for l,r in zip(stereo[::2],stereo[1::2])]
    gain = .86/max(map(abs, frames))
    print("Fire loop", len(frames)/44100, "seconds, RMS dB", 10*math.log10(sum((f*gain)**2 for f in frames)/len(frames)))
    with wave.open(str(ROOT/"WyndFire.wav"), 'wb') as out:
        out.setparams((1,2,44100,len(frames),'NONE','not compressed'))
        out.writeframes(array.array('h', (round(32767*f*gain) for f in frames)).tobytes())


if __name__ == "__main__":
    stage()
