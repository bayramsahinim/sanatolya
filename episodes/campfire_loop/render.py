"""Seamless 20 s ambience loop from a still: cozy knight + sleeping dragon campfire.

Every motion is periodic in the loop length (integer cycles, integer tile scrolls, or
two-phase crossfaded flow), so frame N wraps back to frame 0 with no seam.

    python -m episodes.campfire_loop.render SOURCE_IMAGE [OUT.mp4]
"""
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

W, H = 1920, 1080
FPS = 30
T = 20.0
N = int(T * FPS)
TAU = 2 * np.pi
rng = np.random.default_rng(7)


# ---------------------------------------------------------------- helpers
def tile_noise(h, w, scale, seed):
    """Periodic (wrapping) smooth noise in [-1, 1] via FFT low-pass."""
    r = np.random.default_rng(seed)
    f = np.fft.fft2(r.standard_normal((h, w)))
    fy = np.fft.fftfreq(h)[:, None] * h
    fx = np.fft.fftfreq(w)[None, :] * w
    k = np.sqrt((fy / h) ** 2 + (fx / w) ** 2)
    f *= np.exp(-(k * scale) ** 2)
    n = np.real(np.fft.ifft2(f))
    return (n / (np.abs(n).max() + 1e-9)).astype(np.float32)


def scroll(tile, dy, dx, shape):
    """Integer-scrolled window of a periodic tile, repeated to `shape`."""
    t = np.roll(tile, (int(round(dy)), int(round(dx))), axis=(0, 1))
    ry = -(-shape[0] // t.shape[0])
    rx = -(-shape[1] // t.shape[1])
    return np.tile(t, (ry, rx))[: shape[0], : shape[1]]


def gauss(cx, cy, sx, sy):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    return np.exp(-(((x - cx) / sx) ** 2 + ((y - cy) / sy) ** 2) / 2)


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def box_mask(x0, y0, x1, y1, feather):
    m = np.zeros((H, W), np.float32)
    m[y0:y1, x0:x1] = 1
    return gaussian_filter(m, feather)


def flicker(t, cycles, amps, phases):
    return sum(a * np.sin(TAU * c * t / T + p) for c, a, p in zip(cycles, amps, phases))


def warp_roi(img, out, roi, dx, dy, mask):
    """Resample img inside roi with displacement (dx, dy) weighted by mask."""
    x0, y0, x1, y1 = roi
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    m = mask[y0:y1, x0:x1]
    sy = yy + dy * m
    sx = xx + dx * m
    for c in range(3):
        out[y0:y1, x0:x1, c] = map_coordinates(img[..., c], [sy, sx], order=1, mode="nearest")


# ---------------------------------------------------------------- scene
def load(path):
    im = Image.open(path).convert("RGB")
    h = round(im.height * W / im.width)
    im = im.resize((W, h), Image.LANCZOS)
    top = (h - H) // 2
    return np.asarray(im.crop((0, top, W, top + H)), np.float32)


def build(base):
    R, G, B = base[..., 0], base[..., 1], base[..., 2]
    lum = 0.299 * R + 0.587 * G + 0.114 * B
    sat = base.max(-1) - base.min(-1)
    S = {}

    # fire: bright warm pixels in the fire box, strongest at the flame tips
    fire = ((R > 170) & (G > 80) & (R - B > 70)).astype(np.float32) * box_mask(560, 600, 880, 960, 4)
    fire = np.clip(gaussian_filter(fire, 5) * 1.8, 0, 1)
    tips = 1 - smoothstep(820, 900, np.arange(H, dtype=np.float32))[:, None]
    S["fire"] = fire * tips
    S["fire_core"] = np.clip(gaussian_filter(fire, 2), 0, 1)

    # steam above the mug: light, unsaturated pixels
    steam = smoothstep(70, 120, lum) * (1 - smoothstep(35, 70, sat))
    steam *= box_mask(530, 90, 700, 280, 6)
    S["steam"] = np.clip(gaussian_filter(steam, 6) * 2.2, 0, 1)

    # river and waterfall: light, blue-ish pixels
    water = smoothstep(55, 120, lum) * smoothstep(-5, 25, B - R)
    S["river"] = np.clip(gaussian_filter(water * box_mask(1190, 450, 1680, 650, 4), 3) * 1.6, 0, 1)
    S["fall"] = np.clip(gaussian_filter(water * box_mask(1400, 495, 1545, 545, 3), 2) * 2, 0, 1)

    # mist band behind the knight, in the forest and over the river
    S["mist"] = box_mask(820, 300, 1920, 600, 60) * (1 - smoothstep(560, 640, np.arange(H, dtype=np.float32)))[:, None]

    # light pools
    S["firelight"] = gauss(710, 840, 420, 300)
    S["lantern"] = gauss(1820, 735, 140, 130)
    S["lantern_core"] = gauss(1820, 735, 40, 45)
    S["moon"] = gauss(1597, 85, 90, 90)

    # dragon torso (breathing) — scaled about the ground line
    S["breath"] = gauss(1450, 790, 120, 75)

    S["n_fire"] = tile_noise(256, 256, 14, 1)
    S["n_fire2"] = tile_noise(256, 256, 22, 2)
    S["n_steam"] = tile_noise(256, 256, 28, 3)
    S["n_water"] = tile_noise(128, 512, 10, 4)
    S["n_mistA"] = tile_noise(512, 1024, 70, 5)
    S["n_mistB"] = tile_noise(512, 1024, 70, 6)
    S["n_flick"] = tile_noise(256, 256, 30, 8)
    return S


def make_particles():
    ff = []  # fireflies: closed Lissajous paths, integer cycles per loop
    zones = [(880, 1900, 280, 620, 14), (1180, 1900, 820, 1040, 6), (40, 420, 860, 1040, 4)]
    for x0, x1, y0, y1, n in zones:
        for _ in range(n):
            ff.append(dict(
                x=rng.uniform(x0, x1), y=rng.uniform(y0, y1),
                ax=rng.uniform(15, 45), ay=rng.uniform(10, 30),
                cx=rng.integers(1, 3), cy=rng.integers(1, 4),
                px=rng.uniform(0, TAU), py=rng.uniform(0, TAU),
                bc=rng.integers(2, 6), bp=rng.uniform(0, TAU),
                s=rng.uniform(1.6, 2.6)))
    em = []  # embers: each period divides the loop length
    for _ in range(34):
        em.append(dict(
            P=rng.choice([2.0, 2.5, 4.0, 5.0]), ph=rng.uniform(),
            x=rng.uniform(650, 790), y=rng.uniform(760, 840),
            h=rng.uniform(220, 480), dr=rng.uniform(-60, 60),
            wa=rng.uniform(4, 14), wp=rng.uniform(0, TAU),
            s=rng.uniform(0.9, 1.8)))
    return ff, em


def splat(acc, x, y, sigma, color, amp):
    r = int(sigma * 4) + 1
    xi, yi = int(x), int(y)
    x0, x1 = max(xi - r, 0), min(xi + r + 1, W)
    y0, y1 = max(yi - r, 0), min(yi + r + 1, H)
    if x0 >= x1 or y0 >= y1:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    g = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * sigma ** 2)) * amp
    acc[y0:y1, x0:x1] += g[..., None] * np.asarray(color, np.float32)


# ---------------------------------------------------------------- frame
def frame(base, S, ff, em, f):
    t = f / FPS
    u = t / T  # 0..1 over the loop
    out = base.copy()

    # flames: upward-scrolling heat noise (integer tiles per loop => seamless)
    roi = (540, 560, 900, 970)
    shp = (H, W)
    n1 = scroll(S["n_fire"], -u * 256 * 14, 0, shp)
    n2 = scroll(S["n_fire2"], -u * 256 * 9, u * 256 * 1, shp)
    dx = (n1 * 4.0 + n2 * 2.0)
    dy = (n2 * 5.0 + 3.0 * n1)
    warp_roi(base, out, roi, dx[roi[1]:roi[3], roi[0]:roi[2]], dy[roi[1]:roi[3], roi[0]:roi[2]], S["fire"])

    # global fire flicker (incommensurate-looking but integer cycles in T)
    fl = flicker(t, [29, 47, 71, 113, 167], [0.05, 0.035, 0.03, 0.02, 0.012], [0.3, 1.7, 2.9, 0.8, 4.1])
    nf = scroll(S["n_flick"], -u * 256 * 11, 0, shp)
    flame_gain = 1 + 0.18 * nf * S["fire_core"] + fl * 1.5 * S["fire_core"]
    out *= flame_gain[..., None]
    light = S["firelight"] * fl * 2.2
    out *= (1 + light)[..., None]
    out += (light * 40)[..., None] * np.array([1.0, 0.55, 0.15], np.float32)

    # steam: rising, swaying
    roi = (520, 60, 720, 300)
    ns = scroll(S["n_steam"], -u * 256 * 4, 0, shp)
    sway = 3 * np.sin(TAU * 2 * u)
    warp_roi(base, out, roi, (ns * 7 + sway)[roi[1]:roi[3], roi[0]:roi[2]],
             (ns * 4 + 6)[roi[1]:roi[3], roi[0]:roi[2]], S["steam"])
    sm = S["steam"][..., None]
    out = out * (1 - sm) + out * sm * (0.92 + 0.08 * np.sin(TAU * 3 * u))

    # river shimmer (flows toward the viewer) and waterfall (down)
    roi = (1180, 440, 1690, 660)
    nw = scroll(S["n_water"], u * 128 * 6, -u * 512 * 2, shp)
    warp_roi(out.copy(), out, roi, (nw * 3.0)[roi[1]:roi[3], roi[0]:roi[2]],
             (nw * 1.2)[roi[1]:roi[3], roi[0]:roi[2]], S["river"])
    roi = (1395, 490, 1550, 550)
    nfa = scroll(S["n_water"], -u * 128 * 20, 0, shp)
    warp_roi(out.copy(), out, roi, (nfa * 1.0)[roi[1]:roi[3], roi[0]:roi[2]],
             (nfa * 4.0)[roi[1]:roi[3], roi[0]:roi[2]], S["fall"])
    glint = np.clip(nw, 0, 1) ** 3 * S["river"]
    out += (glint * 35)[..., None] * np.array([0.8, 0.9, 1.0], np.float32)

    # dragon breathing: 5 slow breaths per loop
    br = 0.5 - 0.5 * np.cos(TAU * 5 * u)
    roi = (1280, 640, 1620, 920)
    yy = np.mgrid[roi[1]:roi[3], roi[0]:roi[2]][0].astype(np.float32)
    dyb = (yy - 905) * 0.018 * br * -1  # sample from nearer the ground => swell upward
    warp_roi(out.copy(), out, roi, np.zeros_like(dyb), -dyb, S["breath"])

    # lantern flicker
    lf = flicker(t, [37, 59, 97, 131], [0.06, 0.04, 0.03, 0.02], [1.1, 0.2, 2.2, 3.3])
    out *= (1 + S["lantern"] * lf * 1.4 + S["lantern_core"] * lf * 2.5)[..., None]

    # drifting mist: two crossfaded flows (resets hidden at zero weight)
    v = 260.0  # px per loop
    wA = np.sin(np.pi * u) ** 2
    wB = 1 - wA
    mA = scroll(S["n_mistA"], 0, v * u, shp)
    mB = scroll(S["n_mistB"], 0, v * ((u + 0.5) % 1.0), shp)
    mist = np.clip((mA * wA + mB * wB) * 0.9 + 0.25, 0, 1) * S["mist"]
    out = out + (mist * 30)[..., None] * np.array([0.75, 0.82, 1.0], np.float32)

    # moon breathing glow (one cycle)
    out += (S["moon"] * (8 + 5 * np.sin(TAU * u)))[..., None] * np.array([0.9, 0.95, 1.0], np.float32)

    # particles
    acc = np.zeros_like(out)
    for p in ff:
        x = p["x"] + p["ax"] * np.sin(TAU * p["cx"] * u + p["px"])
        y = p["y"] + p["ay"] * np.sin(TAU * p["cy"] * u + p["py"])
        b = max(0.0, np.sin(TAU * p["bc"] * u + p["bp"])) ** 3
        if b > 0.01:
            splat(acc, x, y, p["s"], (1.0, 0.95, 0.55), 230 * b)
            splat(acc, x, y, p["s"] * 5, (0.9, 1.0, 0.4), 22 * b)
    for e in em:
        k = (t / e["P"] + e["ph"]) % 1.0
        x = e["x"] + e["dr"] * k + e["wa"] * np.sin(TAU * 2 * k + e["wp"])
        y = e["y"] - e["h"] * k
        b = np.sin(np.pi * k) ** 1.5 * (1 - k) ** 0.5
        splat(acc, x, y, e["s"], (1.0, 0.6, 0.2), 260 * b)
        splat(acc, x, y, e["s"] * 4, (1.0, 0.45, 0.1), 18 * b)
    out += acc

    return np.clip(out, 0, 255).astype(np.uint8)


def main():
    src = sys.argv[1]
    dst = sys.argv[2] if len(sys.argv) > 2 else "output/campfire_dragon_loop_20s.mp4"
    base = load(src)
    S = build(base)
    ff, em = make_particles()
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", dst]
    only = [int(a) for a in sys.argv[3:]]
    if only:  # preview stills
        for f in only:
            Image.fromarray(frame(base, S, ff, em, f)).save(f"{dst}.{f:03d}.png")
        return
    global _CTX
    _CTX = (base, S, ff, em)
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(4) as pool:  # forked workers inherit _CTX
        for f, img in enumerate(pool.imap(_work, range(N), chunksize=4)):
            p.stdin.write(img.tobytes())
            if f % 60 == 0:
                print(f"frame {f}/{N}", flush=True)
    p.stdin.close()
    p.wait()


_CTX = None


def _work(f):
    return frame(*_CTX, f)


if __name__ == "__main__":
    main()
