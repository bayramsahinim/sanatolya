"""Sanity check of a language's takes: each line's dubbed length against the English one (outliers = bad cut).

    python -m episodes.zeus.dub.check es
"""
import json
import pathlib
import sys

DIR = pathlib.Path(__file__).parent


def check(lang, lo=0.6, hi=1.8):
    T = json.loads((DIR / "timing.json").read_text())
    bad = []
    for part, rows in T.items():
        f = pathlib.Path(f"assets/audio/dub/{lang}/take/{part}.json")
        if not rows or not f.exists():
            continue
        sp = json.loads(f.read_text())
        for r in rows:
            a, b = sp[r["id"]]
            q = (b - a) / (r["end"] - r["start"])
            if not lo < q < hi:
                bad.append(f"  {part}.{r['id']}: x{q:.2f} ({b - a:.2f}s vs {r['end'] - r['start']:.2f}s)")
    print(f"{lang}: {len(bad)} suspicious lines")
    print("\n".join(bad))


if __name__ == "__main__":
    check(sys.argv[1])
