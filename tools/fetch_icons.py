"""Download Set19 unit square icons from Community Dragon into icons/<characterId>.png."""
import json, os, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
units = json.load(open(os.path.join(ROOT, "data", "units.json"), encoding="utf-8"))["units"]
os.makedirs(os.path.join(ROOT, "icons"), exist_ok=True)
VERSIONS = ("latest", "pbe")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "tft-trait-ladder"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def asset_url(v, path):
    path = path.lower().replace("/lol-game-data/assets/", "")
    if path.endswith(".tex"):
        path = path[:-4] + ".png"
    return f"https://raw.communitydragon.org/{v}/game/{path}" if path.startswith("assets/") else \
        f"https://raw.communitydragon.org/{v}/plugins/rcp-be-lol-game-data/global/default/{path}"


candidates = {u["characterId"].lower(): [] for u in units}
for v in VERSIONS:
    try:
        data = json.loads(get(f"https://raw.communitydragon.org/{v}/cdragon/tft/en_us.json"))
    except Exception as e:
        print(v, "en_us.json failed:", e)
        continue
    champs = [c for s in data.get("setData", []) for c in s.get("champions", [])]
    champs += [c for s in data.get("sets", {}).values() for c in s.get("champions", [])]
    hits = 0
    for c in champs:
        cid = (c.get("apiName") or "").lower()
        if cid in candidates:
            for k in ("squareIcon", "tileIcon", "icon"):
                if c.get(k):
                    candidates[cid].append(asset_url(v, c[k]))
            hits += 1
    print(v, "en_us.json set19 champs:", hits, next((c for c in champs if (c.get("apiName") or "").lower().startswith("tft19_")), None))

for cid, lst in candidates.items():
    for v in VERSIONS:
        lst.append(f"https://raw.communitydragon.org/{v}/game/assets/characters/{cid}/hud/{cid}_square.tft_set19.png")

missing = []
for u in units:
    cid = u["characterId"].lower()
    for url in candidates[cid]:
        try:
            open(os.path.join(ROOT, "icons", u["characterId"] + ".png"), "wb").write(get(url))
            break
        except Exception:
            pass
    else:
        missing.append(cid)
print("downloaded", len(units) - len(missing), "missing", missing)
