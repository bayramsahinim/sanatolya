"""Overlap audit: every 1/30 s, list titles (z=9) and tags that touch other visible items.
usage: python -m episodes.favorite_child.overlap_check"""
import math
from episodes.favorite_child import render as R


def box(i, t):
    stt = i.state(t)
    if stt is None:
        return None
    x, y, s, rot, a, sx, sy = stt
    if a < 0.3 or s < 0.3:
        return None
    st = i.st(t) if callable(i.st) else i.st
    if st is getattr(R, "FLASH", None):
        return None
    surf, hw, hh, res = st
    l, tp, r, b = _bbox(surf)  # opaque part of the sticker, in sticker pixels
    k = s / res
    cx0, cy0 = (l + r) / 2 / res - hw, (tp + b) / 2 / res - hh
    w2, h2 = (r - l) / 2 * k * abs(sx), (b - tp) / 2 * k * abs(sy)
    c, sn = abs(math.cos(rot)), abs(math.sin(rot))
    W2, H2 = w2 * c + h2 * sn, w2 * sn + h2 * c
    ox, oy = cx0 * s * math.cos(rot) - cy0 * s * math.sin(rot), cx0 * s * math.sin(rot) + cy0 * s * math.cos(rot)
    return (x + ox - W2, y + oy - H2, x + ox + W2, y + oy + H2)


_BB = {}


def _bbox(surf):
    if id(surf) not in _BB:
        import numpy as np
        a = np.ndarray((surf.get_height(), surf.get_stride() // 4, 4), np.uint8, surf.get_data())[..., 3]
        ys, xs = np.nonzero(a > 160)
        _BB[id(surf)] = (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else (0, 0, 1, 1)
        _BB.setdefault("keep", []).append(surf)
    return _BB[id(surf)]


def inter(a, b):
    return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))


bad = {}
n = int(R.DUR * 30)
for f in range(n):
    t = f / 30
    vis = [(i, box(i, t)) for i in R.ITEMS]
    vis = [(i, b) for i, b in vis if b]
    titles = [(i, b) for i, b in vis if i.z == 9]
    for i, b in titles:
        out = b[0] < 0 or b[2] > 1080 or b[1] < 0
        for j, c in vis:
            if j is i:
                continue
            ov = inter(b, c)
            if ov > 0.04 * (c[2] - c[0]) * (c[3] - c[1]):
                key = (getattr(i, "txt", "?"), j.z, round(j.x), round(j.y))
                bad.setdefault(key, []).append(round(t, 2))
        if out:
            bad.setdefault((getattr(i, "txt", "?"), "OUT"), []).append(round(t, 2))
for k, ts in sorted(bad.items(), key=lambda kv: kv[1][0]):
    print(f"{ts[0]:6.2f}-{ts[-1]:6.2f} ({len(ts)} fr)  {k}")

# image vs image: pairs of non-title items whose boxes cover >15% of the smaller one
import sys
if "img" in sys.argv:
    bad = {}
    for f in range(n):
        t = f / 30
        vis = [(i, box(i, t)) for i in R.ITEMS if i.z != 9 and i.st is not getattr(R, "STAR", None)]
        vis = [(i, b) for i, b in vis if b and (b[2] - b[0]) * (b[3] - b[1]) < 0.8 * 1080 * 1920]
        for a in range(len(vis)):
            for c in range(a + 1, len(vis)):
                (i, b), (j, d) = vis[a], vis[c]
                small = min((b[2] - b[0]) * (b[3] - b[1]), (d[2] - d[0]) * (d[3] - d[1]))
                if inter(b, d) > 0.15 * small:
                    key = (i.z, round(i.x), round(i.y), j.z, round(j.x), round(j.y))
                    bad.setdefault(key, []).append(round(t, 2))
    print("--- images")
    for k, ts in sorted(bad.items(), key=lambda kv: kv[1][0]):
        if len(ts) > 2:
            print(f"{ts[0]:6.2f}-{ts[-1]:6.2f} ({len(ts)} fr)  {k}")
