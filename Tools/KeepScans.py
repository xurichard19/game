"""Stage only the high-frequency 4K maps used by the keep. Run before materials.py."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
from urllib.parse import urlsplit

from WyndSources import download

ROOT = Path(__file__).resolve().parents[1] / "Saved/Dev/KeepScans"
FAMILIES = ("smooth_concrete_floor", "metal_plate_02", "dark_rock_02", "rough_linen")


def stage(name):
    manifest = download("https://api.polyhaven.com/files/"+name, ROOT/(name+".json"))
    entries = json.loads(manifest.read_bytes())
    for key in ("Diffuse","nor_dx"):
        item = entries[key]["4k"]["jpg"]
        url = urlsplit(item["url"])
        filename = Path(url.path).name
        if url.scheme!="https" or url.hostname!="dl.polyhaven.org" or not filename.startswith(name+"_"):
            raise ValueError(item["url"])
        path = download(item["url"], ROOT/filename)
        data = path.read_bytes()
        if len(data)!=item["size"] or hashlib.md5(data).hexdigest()!=item["md5"]:
            raise ValueError("Asset does not match Poly Haven manifest: "+filename)
        print("Verified",filename,len(data),flush=True)


if __name__=="__main__":
    ROOT.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(stage,FAMILIES))
