"""Regenerate data/comps.json: compile tools/search.c and run every scenario."""
import itertools, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
D = json.load(open(os.path.join(ROOT, "data", "units.json"), encoding="utf-8"))
UNITS = {u["id"]: u for u in D["units"]}
BP = D["breakpoints"]
NEED = {t: (2 if t == "K/DA" else n) for t, n in BP.items()}
EMBLEMS = [l.strip() for l in open(os.path.join(ROOT, "data", "emblems.txt"), encoding="utf-8") if l.strip()]

SCENARIOS = [
    {"id": "e1u10", "title": "エンブレム1個・10体で14特性", "emblems": 1, "slots": 10, "target": 14},
    {"id": "e2u10", "title": "エンブレム2個・10体で15特性", "emblems": 2, "slots": 10, "target": 15},
    {"id": "e3u10", "title": "エンブレム3個・10体で15特性", "emblems": 3, "slots": 10, "target": 15},
    {"id": "e1u11", "title": "エンブレム1個・11体で15特性", "emblems": 1, "slots": 11, "target": 15},
    {"id": "e2u11", "title": "エンブレム2個・11体で16特性", "emblems": 2, "slots": 11, "target": 16},
]


def build_binary():
    pool = [u for u in D["units"] if any(t in BP for t in u["traits"])]
    pool.sort(key=lambda u: -sum(t in BP for t in u["traits"]))
    T = list(BP)
    with open(os.path.join(TOOLS, "data.h"), "w") as f:
        f.write(f"#define NT {len(T)}\n#define NU {len(pool)}\n")
        f.write("static const char* TN[NT]={" + ",".join(f'"{t}"' for t in T) + "};\n")
        f.write("static const int NEED[NT]={" + ",".join(str(NEED[t]) for t in T) + "};\n")
        f.write("static const char* UN[NU]={" + ",".join(f'"{u["id"]}"' for u in pool) + "};\n")
        rows = []
        for u in pool:
            idx = [T.index(t) for t in u["traits"] if t in BP] + [-1, -1, -1]
            rows.append("{" + ",".join(map(str, idx[:3])) + "}")
        f.write("static const int UT[NU][3]={" + ",".join(rows) + "};\n")
    exe = os.path.join(TOOLS, "search")
    subprocess.run(["gcc", "-O2", "-o", exe, os.path.join(TOOLS, "search.c")], check=True)
    return exe


def assign_emblems(units, emblems):
    for perm in itertools.permutations(units, len(emblems)):
        if all(e not in UNITS[u]["traits"] for u, e in zip(perm, emblems)):
            return [{"emblem": e, "unit": u} for e, u in zip(emblems, perm)]
    return None


def describe(units, emblems):
    cnt = {}
    for u in units:
        for t in UNITS[u]["traits"]:
            cnt[t] = cnt.get(t, 0) + 1
    for e in emblems:
        cnt[e] = cnt.get(e, 0) + 1
    active = sorted((t for t in BP if cnt.get(t, 0) >= NEED[t]), key=lambda t: (-cnt[t], t))
    units = sorted(units, key=lambda u: (UNITS[u]["cost"], u))
    code_units = units[:10]
    code = "02" + "".join(UNITS[u]["plannerCode"] for u in code_units) + "000" * (10 - len(code_units)) + D["set"]
    kda = [u for u in units if "K/DA" in UNITS[u]["traits"]]
    return {
        "units": units,
        "emblems": assign_emblems(units, emblems),
        "traits": [{"name": t, "count": cnt[t]} for t in active],
        "twoStar": max(kda, key=lambda u: UNITS[u]["cost"]) if "K/DA" in active and len(kda) + emblems.count("K/DA") < 3 else None,
        "teamCode": code,
        "codeOmits": units[10:],
    }


def run(exe, sc):
    combos = list(itertools.combinations_with_replacement(EMBLEMS, sc["emblems"]))

    def one(c):
        env = dict(os.environ, SLOTS=str(sc["slots"]))
        p = subprocess.run([exe, str(sc["target"]), "+".join(c), "-", "-"], capture_output=True, text=True, env=env, check=True)
        return [describe(l.split()[1:], list(c)) for l in p.stdout.splitlines()]

    with ThreadPoolExecutor(os.cpu_count() or 2) as ex:
        comps = [x for r in ex.map(one, combos) for x in r]
    return {**sc, "comps": comps}


def main():
    exe = build_binary()
    out = {"set": D["set"], "scenarios": []}
    for sc in SCENARIOS:
        res = run(exe, sc)
        print(f'{sc["id"]}: {len(res["comps"])} comps', file=sys.stderr)
        out["scenarios"].append(res)
    with open(os.path.join(ROOT, "data", "comps.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
