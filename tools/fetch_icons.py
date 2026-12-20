"""Download Set19 unit square icons from Community Dragon into icons/<characterId>.png."""
import json, os, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://raw.communitydragon.org/{v}/plugins/rcp-be-lol-game-data/global/default/"
units = json.load(open(os.path.join(ROOT, "data", "units.json"), encoding="utf-8"))["units"]
os.makedirs(os.path.join(ROOT, "icons"), exist_ok=True)


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "tft-trait-ladder"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def index(v):
    data = json.loads(get(BASE.format(v=v) + "v1/tftchampions-teamplanner.json"))
    print(v, "keys:", list(data)[-5:] if isinstance(data, dict) else type(data))
    entries = data.get("TFTSet19", []) if isinstance(data, dict) else data
    return {e["character_id"].lower(): e["squareIconPath"] for e in entries if e.get("character_id")}


for v in ("latest", "pbe"):
    try:
        idx = index(v)
    except Exception as e:
        print(v, "failed:", e)
        continue
    print(v, "set19 entries:", len(idx), list(idx.items())[:2])
    if idx:
        break

missing = []
for u in units:
    cid = u["characterId"].lower()
    out = os.path.join(ROOT, "icons", u["characterId"] + ".png")
    path = idx.get(cid)
    if not path:
        missing.append(cid)
        continue
    url = BASE.format(v=v) + path.replace("/lol-game-data/assets/", "").lower()
    try:
        open(out, "wb").write(get(url))
    except Exception as e:
        print("download failed", cid, url, e)
        missing.append(cid)
print("downloaded", len(units) - len(missing), "missing", missing)
