"""Where every English narration line sits in each part's video time -- the slots a dub has to fit.

    python -m episodes.zeus.dub.timing      -> episodes/zeus/dub/timing.json
"""
import importlib
import json
import pathlib

from episodes.zeus.assemble import PARTS

OUT = pathlib.Path(__file__).with_name("timing.json")


def part_lines(part):
    mod = importlib.import_module(f"episodes.zeus.{part}")
    if not hasattr(mod, "LINES"):
        return []
    V = getattr(mod, "V", None) or mod.B.V
    rows = []
    for k, text in mod.LINES:
        a, b = V(k), V(k, 1)
        if b - a < 0.05:                      # lines cut from the take (e.g. the teaser's skipped ones)
            continue
        rows.append({"id": k, "en": text, "start": round(a, 3), "end": round(b, 3)})
    rows.sort(key=lambda r: r["start"])
    return rows


def main():
    data = {p: part_lines(p) for p in PARTS}
    OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    n = sum(len(v) for v in data.values())
    print(n, "lines;", {p: len(v) for p, v in data.items()})


if __name__ == "__main__":
    main()
