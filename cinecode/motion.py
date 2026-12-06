"""Animation helpers for chibi performances: keyframed poses, walk/run cycles, impacts.

    p = act(T, Pose(x=500, y=1000, s=1.3), [(2.0, dict(arm_r=(150, -30), expr="angry")),
                                           (2.6, dict(arm_r=(30, 20)))])
Numbers and (a, b) tuples tween with an ease (overshoot optional); strings/None switch at the key time.
"""
import math

from cinecode.core import clamp, ease_io, back_out

TWEEN = ("x", "y", "s", "turn", "lean", "head_tilt", "bob", "legs", "stride", "alpha")
PAIRS = ("arm_l", "arm_r", "look")


def _lerp(a, b, u):
    if isinstance(a, tuple):
        return tuple(x + (y - x) * u for x, y in zip(a, b))
    return a + (b - a) * u


def act(T, base, keys, dur=0.35, ease=ease_io, overshoot=False):
    """base Pose + timed changes. Each key (t, {field: value}) starts tweening at t over `dur` seconds."""
    cur = {f: getattr(base, f) for f in TWEEN + PAIRS + ("expr", "blink", "flip", "hold_l", "hold_r")}
    for k in keys:
        t, ch = k[0], k[1]
        d = k[2] if len(k) > 2 else dur
        u = clamp((T - t) / max(1e-3, d))
        if u <= 0:
            break
        e = back_out(u) if overshoot else ease(u)
        for f, v in ch.items():
            if f in TWEEN or f in PAIRS:
                cur[f] = _lerp(cur[f], v, e)
            elif u > 0:
                cur[f] = v
    return base.but(**cur)


def walk(T, t0, t1, x0, x1, hz=1.7, lift=0.8, swing=28):
    """Walk from x0 to x1 between t0 and t1 (eased start/stop). Returns pose fields to merge into a Pose."""
    u = clamp((T - t0) / max(1e-3, t1 - t0))
    x = x0 + (x1 - x0) * ease_io(u)
    moving = 0 < u < 1
    ph = (T - t0) * hz * 2 * math.pi
    amp = math.sin(math.pi * u) ** 0.4 if moving else 0.0
    st = math.sin(ph) * lift * amp
    return dict(x=x, stride=st, bob=abs(math.sin(ph)) * 10 * amp,
                arm_l=(20 + swing * math.sin(ph) * amp, 15), arm_r=(20 - swing * math.sin(ph) * amp, 15),
                lean=4 * amp * (1 if x1 > x0 else -1))


def run(T, t0, t1, x0, x1, hz=2.8):
    d = walk(T, t0, t1, x0, x1, hz=hz, lift=1.0, swing=55)
    d["lean"] *= 2.5
    d["bob"] *= 1.6
    return d


def hop(T, t0, h=60, d=0.45):
    """Vertical offset of a little jump (negative = up)."""
    u = (T - t0) / d
    return -h * math.sin(math.pi * u) if 0 <= u <= 1 else 0.0


def recoil(T, t0, amt=1.0, d=0.5):
    """0..1..0 pulse with a fast attack (hits, flinches)."""
    u = (T - t0) / d
    if u < 0 or u > 1:
        return 0.0
    return amt * (u / 0.15 if u < 0.15 else (1 - (u - 0.15) / 0.85) ** 2)


def nod(T, t0, n=2, amp=8, d=0.6):
    u = (T - t0) / d
    return amp * math.sin(u * n * math.pi) if 0 <= u <= 1 else 0.0


def talk(T, amp=3.0):
    """A little head motion while someone speaks."""
    return amp * math.sin(T * 7.3) * math.sin(T * 2.1)
