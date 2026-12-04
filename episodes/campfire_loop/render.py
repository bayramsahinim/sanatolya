"""Seamless ambience loop from a still: sleeping knight + sleeping dragon campfire.

Every motion is periodic in the loop length T (integer cycles, integer tile scrolls,
or two-phase crossfaded flow), so the last frame wraps back to frame 0 with no seam.
T = 36 s: a shooting star every 9 s, alternating between two spots in the sky.

    python -m episodes.campfire_loop.render [--scene NAME] SOURCE_IMAGE [OUT.mp4] [preview frames...]

Scenes: "sleeping" (bare-headed knight, lantern, steaming bowl) and "helmet" (helmeted
knight, wider river, cloak rippling, armour glints, smoke from the dragon's nostrils).
"""
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

W, H = 1920, 1080
FPS = 30
T = 36.0
N = int(T * FPS)
TAU = 2 * np.pi
rng = np.random.default_rng(7)

# shooting stars: (start, end) in px, launch times in s (every 9 s, alternating spots)
STARS = [((1515, 12), (1365, 96)), ((1705, 100), (1585, 168))]
STAR_TIMES = [(4.0, 0), (13.0, 1), (22.0, 0), (31.0, 1)]
STAR_DUR = 0.85

SCENES = {
    "sleeping": dict(
        hair=True, lantern=True, bowl=True, cloak=False, glint=False, nose=None,
        chest=(460, 440, 120, 85, 560, (320, 330, 600, 570), 0.012), sword=None,
        river_box=(1190, 450, 1680, 650), river_roi=(1180, 440, 1690, 660),
        river_flow=dict(cycles_hz=1 / 2.4, dist=26.0, vx=-0.25, vy=1.0),
        fringe=(1168, 858, 1335, 922),
        energy=1.0, extras=False,
        grass=[((0, 835, 445, 1080), 1085, 860, [(190, 760, 430, 905)]),
               ((1610, 905, 1920, 1080), 1085, 860, [])],
        out="output/campfire_sleeping_knight_loop_36s.mp4"),
    "helmet": dict(
        hair=False, lantern=False, bowl=False, cloak=True, glint=True, nose=((1052, 794), (1070, 781)),
        # whole upper body (chest, shoulders, arms, helmet) rises with each breath
        chest=(390, 320, 200, 175, 600, (40, 80, 720, 640), 0.022),
        sword=dict(axis=((92, 478), (132, 715)), half_w=(19, 12), spark=(88, 463), times=(6.0, 18.0, 30.0)),
        river_box=(1190, 445, 1920, 662), river_roi=(1180, 435, W, 672),
        river_flow=dict(cycles_hz=1 / 2.0, dist=30.0, vx=0.55, vy=1.0),
        fringe=(1192, 862, 1335, 926),
        energy=2.3, extras=True,  # livelier: stronger wind, falling leaves, dust motes, more fireflies
        grass=[((0, 835, 445, 1080), 1085, 850, [(190, 760, 430, 905)]),
               ((1600, 885, 1920, 1080), 1085, 880, []),
               ((1470, 595, 1920, 778), 785, 630, [(1672, 648, 1815, 708), (1590, 762, 1920, 905)]),
               ((1555, 800, 1640, 905), 910, 800, [])],
        out="output/campfire_helmet_knight_loop_36s.mp4"),
}
SC = SCENES["sleeping"]


def cyc(hz):
    """Nearest whole number of cycles per loop for a frequency in Hz."""
    return max(1, round(hz * T))


def tiles(px_per_s, tile):
    """Whole tiles per loop for a scroll speed (keeps scrolling seamless)."""
    return round(px_per_s * T / tile)


# ---------------------------------------------------------------- helpers
def tile_noise(h, w, scale, seed):
    """Periodic (wrapping) smooth noise in [-1, 1] via FFT low-pass.
    scale is the feature size in px, or (size_y, size_x) for streaky noise."""
    sy, sx = scale if isinstance(scale, tuple) else (scale, scale)
    r = np.random.default_rng(seed)
    f = np.fft.fft2(r.standard_normal((h, w)))
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    f *= np.exp(-((fy * sy) ** 2 + (fx * sx) ** 2))
    n = np.real(np.fft.ifft2(f))
    return (n / (np.abs(n).max() + 1e-9)).astype(np.float32)


def scroll(tile, dy, dx, roi):
    """Window `roi` of an integer-scrolled periodic tile."""
    x0, y0, x1, y1 = roi
    th, tw = tile.shape
    ys = (np.arange(y0, y1) - int(round(dy))) % th
    xs = (np.arange(x0, x1) - int(round(dx))) % tw
    return tile[np.ix_(ys, xs)]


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


def flicker(t, hz, amps, phases):
    return sum(a * np.sin(TAU * cyc(f) * t / T + p) for f, a, p in zip(hz, amps, phases))


def warp_roi(src, out, roi, dx, dy, mask):
    """Resample src inside roi with displacement (dx, dy) weighted by mask."""
    x0, y0, x1, y1 = roi
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    m = mask[y0:y1, x0:x1]
    sy, sx = yy + dy * m, xx + dx * m
    for c in range(3):
        out[y0:y1, x0:x1, c] = map_coordinates(src[..., c], [sy, sx], order=1, mode="nearest")


def flow_advect(out, mask, roi, S, u, cycles, dist, vx, vy, perspective=None):
    """Move the painted texture along (vx, vy): two phase-offset samples crossfaded so
    each resets while invisible. Per-pixel phase noise hides the pulsing."""
    x0, y0, x1, y1 = roi
    src = out.copy()
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    m = mask[y0:y1, x0:x1]
    sp = smoothstep(perspective[0], perspective[1], yy) * 0.75 + 0.25 if perspective else 1.0
    n = np.hypot(vx, vy)
    off = scroll(S["n_phase"], 0, 0, roi)
    acc = np.zeros((y1 - y0, x1 - x0, 3), np.float32)
    for shift in (0.0, 0.5):
        ph = (u * cycles + off + shift) % 1.0
        w = 1 - np.abs(2 * ph - 1)
        d = (ph - 0.5) * dist * sp
        sy, sx = yy - vy / n * d, xx - vx / n * d
        for c in range(3):
            acc[..., c] += w * map_coordinates(src[..., c], [sy, sx], order=1, mode="nearest")
    out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - m[..., None]) + acc * m[..., None]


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


# ---------------------------------------------------------------- scene
def load(path):
    im = Image.open(path).convert("RGB")
    h = round(im.height * W / im.width)
    im = im.resize((W, h), Image.LANCZOS)
    top = (h - H) // 2
    return np.asarray(im.crop((0, top, W, top + H)), np.float32)


FIRE_ROI = (560, 520, 880, 960)
FIRE_BASE = 900.0


def build(base):
    R, G, B = base[..., 0], base[..., 1], base[..., 2]
    lum = 0.299 * R + 0.587 * G + 0.114 * B
    sat = base.max(-1) - base.min(-1)
    S = {}
    yv = np.arange(H, dtype=np.float32)[:, None]

    # painted flames: bright warm pixels in the fire box
    fire = ((R > 170) & (G > 80) & (R - B > 70)).astype(np.float32) * box_mask(570, 600, 870, 960, 4)
    S["fire_px"] = fire
    fire = np.clip(gaussian_filter(fire, 5) * 1.8, 0, 1)
    S["fire"] = fire * (1 - smoothstep(850, 910, yv))  # logs/coals stay put
    S["fire_core"] = np.clip(gaussian_filter(fire, 2), 0, 1)

    # per-column flame height (from the painted flames) for the procedural tongues
    x0, y0, x1, y1 = FIRE_ROI
    col = S["fire_px"][y0:y1, x0:x1]
    top = np.where(col.any(0), col.argmax(0) + y0, FIRE_BASE).astype(np.float32)
    h = gaussian_filter(np.clip(FIRE_BASE - top, 0, None), 10)
    S["flame_h"] = np.maximum(h, 25)
    S["flame_w"] = gaussian_filter((col.sum(0) > 4).astype(np.float32), 12)  # columns that burn
    S["flame_edge"] = box_mask(x0 + 20, y0 + 20, x1 - 20, y1 - 20, 10)[y0:y1, x0:x1]

    y, x = np.mgrid[0:H, 0:W].astype(np.float32)

    # knight's hair: the mop above the face (face itself excluded)
    face = (((x - 362) / 64) ** 2 + ((y - 210) / 80) ** 2 < 1).astype(np.float32)
    mop = (((x - 330) / 102) ** 2 + ((y - 128) / 56) ** 2 < 1).astype(np.float32)
    S["hair"] = np.clip(gaussian_filter(mop * (1 - gaussian_filter(face, 3)), 4), 0, 1) * SC["hair"]
    S["hair_tip"] = smoothstep(200, 80, y)  # loose strands on top move most

    # trees: overhanging branches along the top + forest behind the river (not the sky/moon)
    dark = smoothstep(95, 45, lum)
    forest = box_mask(660, 0, 1920, 470, 25) * dark * (1 - box_mask(1330, 150, 1720, 300, 20) * smoothstep(40, 70, lum))
    forest *= (1 - box_mask(590, 350, 860, 520, 12)) * (1 - box_mask(1640, 420, 1920, 520, 12))  # knee, bedroll
    top = box_mask(470, 0, 1450, 135, 20) * (1 - box_mask(180, 60, 660, 400, 15))
    S["trees"] = np.clip(np.maximum(forest, top), 0, 1)
    S["tree_amp"] = 1.2 + 2.8 * smoothstep(470, 60, y) + 2.0 * (y < 140) * (x < 1450)

    # sleeping knight's chest
    cx, cy, sx, sy = SC["chest"][:4]
    S["chest"] = gauss(cx, cy, sx, sy)

    # cloak: navy cloth on the ground (left) and draped over the log (behind the knee)
    navy = ((B > R + 5) & (lum < 95)).astype(np.float32)
    cl = navy * np.maximum(box_mask(135, 470, 400, 915, 4), box_mask(812, 498, 1012, 602, 4))
    S["cloak"] = np.clip(gaussian_filter(cl, 3) * 1.3, 0, 1) * SC["cloak"]
    S["cloak_amp"] = np.where(x < 600, 0.8 + 3.2 * smoothstep(560, 885, y), 2.6)

    # armour: bright metal on the knight catches the flicker of the fire
    metal = smoothstep(95, 185, lum) * box_mask(60, 95, 920, 920, 10) * (1 - box_mask(560, 600, 880, 980, 15))
    near = gauss(710, 820, 380, 320)
    S["glint"] = gaussian_filter(metal, 1.5) * (0.35 + 0.65 * near) * SC["glint"]

    # river and waterfall: light, blue-ish pixels
    water = smoothstep(55, 120, lum) * smoothstep(-5, 25, B - R)
    S["river"] = np.clip(gaussian_filter(water * box_mask(*SC["river_box"], 4), 3) * 1.6, 0, 1)
    S["fall"] = np.clip(gaussian_filter(water * box_mask(1400, 495, 1545, 545, 3), 2) * 2, 0, 1)

    S["mist"] = box_mask(820, 300, 1920, 600, 60) * (1 - smoothstep(560, 640, yv))
    S["firelight"] = np.maximum(gauss(710, 840, 420, 300), 0.75 * gauss(1080, 860, 330, 170))

    # foreground grass + daisies (bottom corners): tops sway, roots stay
    S["grass"] = np.zeros((H, W), np.float32)
    S["grass_amp"] = np.zeros((H, W), np.float32)
    for box, root, tip, holes in SC["grass"]:
        m = box_mask(*box, 12)
        for hb in holes:
            m *= 1 - box_mask(*hb, 10)
        inside = box_mask(*box, 0.01) > 0.5
        S["grass"] = np.maximum(S["grass"], m)
        S["grass_amp"] = np.where(inside, smoothstep(root, tip, y), S["grass_amp"])

    # dragon's scarf fringe: tassel tips swing most
    S["fringe"] = box_mask(*SC["fringe"], 3)
    S["fringe_amp"] = smoothstep(SC["fringe"][1] + 2, SC["fringe"][3] - 4, y)

    # clouds around the moon: lighter, low-saturation sky pixels (moon disc excluded)
    cloud = smoothstep(70, 110, lum) * box_mask(1320, 95, 1770, 200, 8)
    cloud *= 1 - gauss(1597, 85, 55, 55) * 1.6
    S["cloud"] = np.clip(gaussian_filter(np.clip(cloud, 0, 1), 3) * 1.4, 0, 1)
    S["lantern"] = gauss(1820, 735, 140, 130) * SC["lantern"]
    S["lantern_core"] = gauss(1820, 735, 40, 45) * SC["lantern"]
    S["moon"] = gauss(1597, 85, 90, 90)
    S["trees"] *= 1 - gauss(1597, 85, 60, 60)
    S["breath"] = gauss(1450, 790, 120, 75)

    S["n_fire"] = tile_noise(256, 256, (40, 16), 1)
    S["n_fire2"] = tile_noise(256, 256, (60, 26), 2)
    S["n_tongue"] = tile_noise(512, 256, (55, 14), 11)  # tall streaks: tongues of flame
    S["n_tongue2"] = tile_noise(256, 256, (24, 10), 12)  # finer detail
    S["n_smoke"] = tile_noise(512, 256, (45, 30), 16)
    S["n_smoke2"] = tile_noise(256, 256, (22, 22), 17)
    S["n_wind"] = tile_noise(512, 1024, (90, 160), 3)
    S["n_wind2"] = tile_noise(256, 256, (30, 30), 13)
    S["n_hair"] = tile_noise(256, 256, (18, 18), 14)
    S["n_phase"] = (tile_noise(256, 256, 25, 15) * 0.5 + 0.5)
    S["n_water"] = tile_noise(128, 512, 10, 4)
    S["n_mistA"] = tile_noise(512, 1024, 70, 5)
    S["n_mistB"] = tile_noise(512, 1024, 70, 6)
    S["n_flick"] = tile_noise(256, 256, 30, 8)
    S["n_surge"] = tile_noise(1, 1024, 40, 9)[0]  # per-column flare heights
    return S


def make_particles():
    ff = []  # fireflies: closed Lissajous paths, whole cycles per loop
    k = 2.5 if SC["extras"] else 1.0
    zones = [(880, 1900, 280, 620, int(16 * k)), (1180, 1900, 820, 1040, int(7 * k)),
             (40, 420, 860, 1040, int(5 * k))]
    if SC["extras"]:
        zones += [(1450, 1900, 600, 780, 10), (450, 1000, 150, 420, 8)]
    for x0, x1, y0, y1, n in zones:
        for _ in range(n):
            ff.append(dict(
                x=rng.uniform(x0, x1), y=rng.uniform(y0, y1),
                ax=rng.uniform(20, 55), ay=rng.uniform(12, 35),
                cx=rng.integers(1, 4), cy=rng.integers(2, 5),
                px=rng.uniform(0, TAU), py=rng.uniform(0, TAU),
                bc=rng.integers(4, 11), bp=rng.uniform(0, TAU),
                s=rng.uniform(1.6, 2.6)))
    em = []  # embers: each lifetime divides the loop length
    for _ in range(90 if SC["extras"] else 55):
        em.append(dict(
            P=rng.choice([1.5, 2.0, 2.25, 3.0, 4.0]), ph=rng.uniform(),
            x=rng.uniform(640, 800), y=rng.uniform(740, 840),
            h=rng.uniform(250, 520), dr=rng.uniform(-70, 70),
            wa=rng.uniform(4, 16), wp=rng.uniform(0, TAU),
            s=rng.uniform(0.9, 1.9)))
    steam = [dict(P=rng.choice([3.0, 4.0, 4.5]), ph=rng.uniform(), dx=rng.uniform(-10, 10),
                  dr=rng.uniform(-1, 1), wp=rng.uniform(0, TAU)) for _ in range(14)]
    return ff, em, steam


# ---------------------------------------------------------------- effects
def flames(base, out, S, t, u):
    roi = FIRE_ROI
    x0, y0, x1, y1 = roi
    # roaring: overall intensity surges a few times per loop plus fast flutter
    surge = (0.5 + 0.5 * np.sin(TAU * cyc(0.17) * u + 0.6)) ** 2
    roar = 0.75 + 0.35 * surge + flicker(t, [1.9, 3.1, 4.7], [0.07, 0.05, 0.04], [0.2, 1.3, 2.4])

    # 1) heat-warp and stretch the painted flames upward
    n1 = scroll(S["n_fire"], -u * 256 * tiles(190, 256), 0, roi)
    n2 = scroll(S["n_fire2"], -u * 256 * tiles(120, 256), u * 256, roi)
    yy = np.arange(y0, y1, dtype=np.float32)[:, None]
    stretch = (FIRE_BASE - yy).clip(0) * (0.10 + 0.12 * surge)  # sample from lower down
    warp_roi(base, out, roi, n1 * 9 + n2 * 4, n2 * 10 + n1 * 6 + stretch, S["fire"])

    # 2) procedural tongues of flame licking above the painted fire
    nt = scroll(S["n_tongue"], -u * 512 * tiles(260, 512), 0, roi)
    nd = scroll(S["n_tongue2"], -u * 256 * tiles(330, 256), u * 256 * 2, roi)
    col = np.arange(x0, x1)
    surge_col = np.roll(S["n_surge"], int(u * 1024 * 3))[col % 1024]
    hgt = S["flame_h"] * (1.05 + 0.35 * surge + 0.25 * surge_col) * roar
    v = (FIRE_BASE - yy) / hgt[None, :]                       # 0 at the base, 1 at the tip
    heat = 1.1 - v + 0.6 * nt + 0.2 * nd
    heat *= S["flame_w"][None, :]
    a = smoothstep(0.35, 0.8, heat) * smoothstep(0.0, 0.3, v) * S["flame_edge"]  # logs stay visible
    c = np.clip(heat, 0, 1.4)[..., None]
    color = np.concatenate([np.full_like(c, 255), 70 + 150 * np.clip(c - 0.2, 0, 1),
                            15 + 160 * np.clip(c - 0.85, 0, 1)], -1)
    fl = out[y0:y1, x0:x1]
    screen = 255 - (255 - fl) * (255 - color * a[..., None] * 0.8) / 255
    out[y0:y1, x0:x1] = screen

    # 3) brightness flicker of the flames and of the firelight on the scene
    fk = flicker(t, [0.8, 1.3, 2.0, 3.1, 4.6], [0.05, 0.035, 0.03, 0.02, 0.012], [0.3, 1.7, 2.9, 0.8, 4.1])
    fk += 0.05 * (surge - 0.5)
    nf = scroll(S["n_flick"], -u * 256 * tiles(80, 256), 0, (0, 0, W, H))
    out *= (1 + 0.15 * nf * S["fire_core"] + fk * 1.5 * S["fire_core"])[..., None]
    light = S["firelight"] * fk * 2.2
    out *= (1 + light)[..., None]
    out += (light * 40)[..., None] * np.array([1.0, 0.55, 0.15], np.float32)
    return out


SMOKE_ROI = (500, 60, 1060, 680)


def smoke(out, S, t, u):
    """Thin plume above the fire, rising and leaning with the wind."""
    x0, y0, x1, y1 = SMOKE_ROI
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    rise = np.clip(640 - yy, 0, None)
    lean = 0.28 + 0.06 * np.sin(TAU * cyc(1 / 12) * u + 1.0)
    cx = 712 + rise * lean + 14 * np.sin(TAU * cyc(0.15) * u - rise / 90)
    wdt = 22 + rise * 0.32
    prof = np.exp(-((xx - cx) / wdt) ** 2) * smoothstep(650, 560, yy) * smoothstep(70, 330, yy)
    n1 = scroll(S["n_smoke"], -u * 512 * tiles(42, 512), u * 256 * tiles(12, 256), SMOKE_ROI)
    n2 = scroll(S["n_smoke2"], -u * 256 * tiles(60, 256), 0, SMOKE_ROI)
    dens = prof * np.clip(0.45 + 0.9 * n1 + 0.35 * n2, 0, 1)
    a = (0.40 * dens)[..., None]
    warm = smoothstep(330, 620, yy)[..., None]
    col = np.array([125, 132, 150], np.float32) * (1 - warm) + np.array([205, 150, 105], np.float32) * warm
    out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - a) + col * a
    return out


def nose_smoke(out, t):
    """Soft wisps from the dragon's nostrils on every exhale (in sync with its breathing)."""
    k = cyc(0.25)  # breaths per loop, same as the body swell
    life = 3.0
    dens = np.zeros((H, W), np.float32)
    for i in range(k):
        for j in range(7):
            t0 = (i + 0.55 + 0.05 * j) * T / k            # exhale = chest falling
            age = (t - t0) % T
            if age > life:
                continue
            q = age / life
            r = np.random.default_rng(i * 31 + j)
            nx, ny = SC["nose"][j % 2]
            drift = r.uniform(0.7, 1.3)
            x = nx - (95 * q + 30 * q * q) * drift + 4 * np.sin(TAU * q * 1.2 + j)
            y = ny + 22 * q - 150 * max(0.0, q - 0.35) ** 2 * drift
            sig = 2.5 + 12 * q
            b = (1 - q) ** 1.4 * min(1.0, q * 8)
            rr = int(sig * 3) + 1
            x0, x1, y0, y1 = int(x) - rr, int(x) + rr + 1, int(y) - rr, int(y) + rr + 1
            yy, xx = np.mgrid[y0:y1, x0:x1]
            dens[y0:y1, x0:x1] += np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * sig ** 2)) * b * 0.52
    a = np.clip(dens, 0, 0.65)[..., None]
    col = np.array([215, 212, 215], np.float32)
    return out * (1 - a) + col * a


_r = np.random.default_rng(99)
LEAVES = [dict(P=float(_r.choice([9.0, 12.0, 18.0])), ph=_r.uniform(), x=_r.uniform(420, 1750),
               y0=_r.uniform(-40, 60), y1=_r.uniform(650, 1010), dr=_r.uniform(-140, 140),
               A=_r.uniform(25, 60), nsw=int(_r.integers(2, 5)), phi=_r.uniform(0, TAU),
               th=_r.uniform(0, np.pi), sz=_r.uniform(0.8, 1.3)) for _ in range(16)]
MOTES = [dict(x=_r.uniform(430, 1150), y=_r.uniform(330, 900), ax=_r.uniform(20, 70), ay=_r.uniform(15, 50),
              cx=int(_r.integers(1, 4)), cy=int(_r.integers(1, 4)), px=_r.uniform(0, TAU), py=_r.uniform(0, TAU),
              bc=int(_r.integers(3, 9)), bp=_r.uniform(0, TAU), s=_r.uniform(0.7, 1.2)) for _ in range(45)]


def falling_leaves(out, t):
    """Leaves / needle clusters tumbling down from the canopy (each fall divides T)."""
    fl = gauss(710, 840, 520, 380)
    for L in LEAVES:
        k = (t / L["P"] + L["ph"]) % 1.0
        y = L["y0"] + (L["y1"] - L["y0"]) * k
        x = L["x"] + L["dr"] * k + L["A"] * np.sin(TAU * L["nsw"] * k + L["phi"])
        ang = L["th"] + 1.3 * np.sin(TAU * L["nsw"] * k + L["phi"] + 1.2)
        flip = 0.35 + 0.65 * abs(np.cos(TAU * L["nsw"] * k * 1.5 + L["phi"]))  # tumbling
        vis = smoothstep(0.0, 0.05, k) * (1 - smoothstep(0.86, 1.0, k))
        a_, b_ = 11.0 * L["sz"], 4.5 * L["sz"] * flip
        r = 15
        x0, y0 = int(x) - r, int(y) - r
        if x0 < 0 or y0 < 0 or x0 + 2 * r + 1 > W or y0 + 2 * r + 1 > H or vis <= 0:
            continue
        yy, xx = np.mgrid[y0:y0 + 2 * r + 1, x0:x0 + 2 * r + 1].astype(np.float32)
        dx, dy = xx - x, yy - y
        xr = dx * np.cos(ang) + dy * np.sin(ang)
        yr = -dx * np.sin(ang) + dy * np.cos(ang)
        m = np.exp(-(((xr / a_) ** 2 + (yr / b_) ** 2) ** 2)) * 0.9 * vis
        lit = 0.35 + 0.9 * fl[int(y), int(x)]
        col = np.array([175, 130, 60], np.float32) * lit
        reg = out[y0:y0 + 2 * r + 1, x0:x0 + 2 * r + 1]
        out[y0:y0 + 2 * r + 1, x0:x0 + 2 * r + 1] = reg * (1 - m[..., None]) + col * m[..., None]
    return out


def sword_glint(acc, S, t):
    """Every 12 s: a star-shaped sparkle on the crossguard, then light runs down the blade."""
    sw = SC["sword"]
    (ax, ay), (bx, by) = sw["axis"]
    for t0 in sw["times"]:
        age = (t - t0) % T
        if age > 1.6:
            continue
        if age < 0.7:  # sparkle on the guard
            e = np.sin(np.pi * age / 0.7) ** 1.5
            sx, sy = sw["spark"]
            rot = 0.4 * age
            for k, ln in ((0, 60), (1, 60), (2, 26), (3, 26)):
                a = rot + k * np.pi / 2 if k < 2 else rot + np.pi / 4 + (k - 2) * np.pi / 2
                for sgn in (1, -1):
                    for i in range(1, 30):
                        q = i / 30
                        splat(acc, sx + sgn * np.cos(a) * ln * q, sy + sgn * np.sin(a) * ln * q, 1.0 + 0.6 * (1 - q),
                              (1.0, 0.97, 0.88), 210 * e * (1 - q) ** 1.8)
            splat(acc, sx, sy, 3.0, (1.0, 1.0, 0.95), 255 * e)
            splat(acc, sx, sy, 14, (1.0, 0.85, 0.6), 45 * e)
        p = (age - 0.25) / 1.35  # light sweeping down the blade
        if 0 <= p <= 1:
            e = np.sin(np.pi * p)
            x0, y0, x1, y1 = 40, 460, 180, 730
            yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
            L = np.hypot(bx - ax, by - ay)
            dx, dy = (bx - ax) / L, (by - ay) / L
            along = (xx - ax) * dx + (yy - ay) * dy
            across = np.abs(-(xx - ax) * dy + (yy - ay) * dx)
            hw = sw["half_w"][0] + (sw["half_w"][1] - sw["half_w"][0]) * np.clip(along / L, 0, 1)
            blade = smoothstep(hw + 1, hw - 3, across) * (along > 0) * (along < L)
            band = np.exp(-((along - p * L) / 26) ** 2)
            edge = 0.55 + 0.45 * smoothstep(hw * 0.2, hw * 0.9, across)  # bevels catch more light
            g = blade * band * edge * e * 220
            acc[y0:y1, x0:x1] += g[..., None] * np.array([1.0, 0.97, 0.9], np.float32)


def shooting_stars(acc, t):
    for t0, k in STAR_TIMES:
        p = ((t - t0) % T) / STAR_DUR
        if not 0 <= p <= 1:
            continue
        (sx, sy), (ex, ey) = STARS[k]
        e = 1 - (1 - p) ** 2                            # decelerating head
        hx, hy = sx + (ex - sx) * e, sy + (ey - sy) * e
        b = np.sin(np.pi * p) ** 0.7                    # fade in and out
        L = np.hypot(ex - sx, ey - sy)
        dx, dy = (ex - sx) / L, (ey - sy) / L
        tail = 70 * min(1.0, p * 3) * (1 - 0.4 * p)
        for i in range(40):
            q = i / 39
            splat(acc, hx - dx * tail * q, hy - dy * tail * q, 1.1 + 0.4 * (1 - q),
                  (0.85, 0.92, 1.0), 220 * b * (1 - q) ** 1.6)
        splat(acc, hx, hy, 2.2, (1.0, 1.0, 1.0), 255 * b)
        splat(acc, hx, hy, 9, (0.7, 0.85, 1.0), 35 * b)


# ---------------------------------------------------------------- frame
def frame(base, S, ff, em, steam, f):
    t = f / FPS
    u = t / T  # 0..1 over the loop
    out = base.copy()
    full = (0, 0, W, H)

    out = flames(base, out, S, t, u)
    out = smoke(out, S, t, u)
    if SC["glint"]:  # firelight dancing on the armour
        gk = flicker(t, [0.8, 1.3, 2.0, 3.1, 4.6], [0.05, 0.035, 0.03, 0.02, 0.012], [0.3, 1.7, 2.9, 0.8, 4.1])
        ng = scroll(S["n_flick"], -u * 256 * tiles(45, 256), u * 256 * tiles(20, 256), full)
        out *= (1 + S["glint"] * (gk * 1.8 + 0.08 * ng))[..., None]

    # wind: slow gusts travel across the scene; trees and hair share them
    gust = 0.55 + 0.45 * (0.5 + 0.5 * np.sin(TAU * cyc(1 / 12) * u + 1.0)) * (0.7 + 0.3 * np.sin(TAU * cyc(1 / 4.5) * u))
    roi = (460, 0, W, 480)
    nw1 = scroll(S["n_wind"], 0, u * 1024 * tiles(55, 1024), roi)
    nw2 = scroll(S["n_wind2"], u * 256 * tiles(10, 256), u * 256 * tiles(35, 256), roi)
    xx = np.arange(roi[0], roi[2], dtype=np.float32)[None, :]
    sway = np.sin(TAU * cyc(0.28) * u - xx / 260.0)
    E = SC["energy"]
    amp = S["tree_amp"][roi[1]:roi[3], roi[0]:roi[2]] * gust * E
    warp_roi(out.copy(), out, roi, amp * (0.6 * sway + 0.7 * nw1 + 0.35 * nw2),
             amp * (0.25 * nw2 + 0.15 * sway), S["trees"])

    roi = (215, 60, 450, 200)
    if SC["hair"]:
        nh = scroll(S["n_hair"], u * 256 * tiles(15, 256), u * 256 * tiles(60, 256), roi)
        hs = np.sin(TAU * cyc(0.45) * u) * 0.6 + np.sin(TAU * cyc(0.83) * u + 1.3) * 0.4
        ha = (0.8 + 2.4 * S["hair_tip"][roi[1]:roi[3], roi[0]:roi[2]]) * gust
        warp_roi(out.copy(), out, roi, ha * (1.1 * hs + 0.8 * nh), ha * 0.6 * nh, S["hair"])

    # cloak rippling: waves run down the cloth toward the hem
    if SC["cloak"]:
        for roi in ((125, 460, 410, 925), (800, 488, 1022, 612)):
            nc = scroll(S["n_wind2"], -u * 256 * tiles(20, 256), u * 256 * tiles(25, 256), roi)
            yy, xx = np.mgrid[roi[1]:roi[3], roi[0]:roi[2]].astype(np.float32)
            wave = np.sin(TAU * cyc(0.33) * u - yy / 55.0 - xx / 140.0)
            a = S["cloak_amp"][roi[1]:roi[3], roi[0]:roi[2]] * gust * (0.6 + 0.4 * E)
            warp_roi(out.copy(), out, roi, a * (0.8 * wave + 0.6 * nc), a * (0.35 * wave + 0.3 * nc), S["cloak"])

    # river: the painted water itself flows toward the viewer (two-phase flow map)
    rf = SC["river_flow"]
    flow_advect(out, S["river"], SC["river_roi"], S, u, cycles=cyc(rf["cycles_hz"]), dist=rf["dist"],
                vx=rf["vx"], vy=rf["vy"], perspective=(450, 650))
    flow_advect(out, S["fall"], (1395, 490, 1550, 552), S, u, cycles=cyc(1 / 0.8), dist=12.0,
                vx=0.0, vy=1.0)
    roi = SC["river_roi"]
    nw = scroll(S["n_water"], u * 128 * tiles(14, 128), 0, roi)
    warp_roi(out.copy(), out, roi, nw * 1.5, nw * 0.6, S["river"])
    x0, y0, x1, y1 = roi
    glint = np.clip(nw, 0, 1) ** 3 * S["river"][y0:y1, x0:x1]
    out[y0:y1, x0:x1] += (glint * 30)[..., None] * np.array([0.8, 0.9, 1.0], np.float32)

    # sleeping knight: one slow breath every 5 s
    ph = (u * cyc(0.2)) % 1.0  # quicker inhale (40 %), slower exhale
    kb = 0.5 - 0.5 * np.cos(np.pi * ph / 0.4) if ph < 0.4 else 0.5 + 0.5 * np.cos(np.pi * (ph - 0.4) / 0.6)
    cx, base_y, roi, ka = SC["chest"][0], SC["chest"][4], SC["chest"][5], SC["chest"][6]
    yy, xx = np.mgrid[roi[1]:roi[3], roi[0]:roi[2]].astype(np.float32)
    warp_roi(out.copy(), out, roi, -(xx - cx) * ka * 0.3 * kb, -(yy - base_y) * ka * kb, S["chest"])  # inhale lifts

    # grass and daisies in the same gusts
    gx = np.sin(TAU * cyc(0.31) * u) * 0.6 + np.sin(TAU * cyc(0.53) * u + 0.7) * 0.4
    for box, *_ in SC["grass"]:
        roi = (max(box[0] - 25, 0), max(box[1] - 25, 0), min(box[2] + 25, W), min(box[3] + 25, H))
        ng = scroll(S["n_wind2"], 0, u * 256 * tiles(40, 256), roi)
        a = S["grass_amp"][roi[1]:roi[3], roi[0]:roi[2]] * gust * 4.5 * (0.5 + 0.5 * E)
        xx = np.arange(roi[0], roi[2], dtype=np.float32)[None, :]
        warp_roi(out.copy(), out, roi, a * (gx * np.cos(xx / 90.0 - u * TAU * 3) * 0.6 + 0.6 * ng),
                 a * 0.25 * ng, S["grass"])

    # scarf fringe stirring
    fx0, fy0, fx1, fy1 = SC["fringe"]
    roi = (fx0 - 10, fy0 - 10, fx1 + 10, fy1 + 10)
    nfr = scroll(S["n_hair"], 0, u * 256 * tiles(30, 256), roi)
    fa = S["fringe_amp"][roi[1]:roi[3], roi[0]:roi[2]] * gust * 2.6 * (0.6 + 0.4 * E)
    fs = np.sin(TAU * cyc(0.6) * u) * 0.6 + np.sin(TAU * cyc(1.1) * u + 2.0) * 0.4
    warp_roi(out.copy(), out, roi, fa * (fs + 0.7 * nfr), fa * 0.2 * nfr, S["fringe"])

    # clouds drifting slowly across the moonlit sky
    flow_advect(out, S["cloud"], (1300, 80, 1790, 215), S, u, cycles=cyc(1 / 12), dist=30.0 * E, vx=1.0, vy=0.0)

    # dragon breathing: one slow breath every 4 s
    br = 0.5 - 0.5 * np.cos(TAU * cyc(0.25) * u)
    roi = (1280, 640, 1620, 920)
    yy = np.mgrid[roi[1]:roi[3], roi[0]:roi[2]][0].astype(np.float32)
    warp_roi(out.copy(), out, roi, np.zeros_like(yy), (yy - 905) * 0.018 * br, S["breath"])

    # lantern flicker
    lf = flicker(t, [1.0, 1.6, 2.7, 3.6], [0.06, 0.04, 0.03, 0.02], [1.1, 0.2, 2.2, 3.3])
    out *= (1 + S["lantern"] * lf * 1.4 + S["lantern_core"] * lf * 2.5)[..., None]

    # drifting mist: two crossfaded flows (each resets while its weight is zero)
    v = 13.0 * T * (0.5 + 0.5 * E)  # px per loop
    wA = np.sin(np.pi * u) ** 2
    mA = scroll(S["n_mistA"], 0, v * u, full)
    mB = scroll(S["n_mistB"], 0, v * ((u + 0.5) % 1.0), full)
    mist = np.clip((mA * wA + mB * (1 - wA)) * 0.9 + 0.25, 0, 1) * S["mist"]
    out += (mist * 30 * (0.6 + 0.4 * E))[..., None] * np.array([0.75, 0.82, 1.0], np.float32)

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
        splat(acc, x, y, e["s"], (1.0, 0.6, 0.2), 270 * b)
        splat(acc, x, y, e["s"] * 4, (1.0, 0.45, 0.1), 20 * b)
    for st in (steam if SC["bowl"] else []):
        k = (t / st["P"] + st["ph"]) % 1.0
        x = 1712 + st["dx"] + 10 * k * st["dr"] + 6 * k * np.sin(TAU * (1.5 * k) + st["wp"])
        y = 792 - 95 * k
        b = np.sin(np.pi * k) * (1 - k) ** 0.6
        splat(acc, x, y, 4 + 10 * k, (0.85, 0.85, 0.85), 16 * b)
    shooting_stars(acc, t)
    if SC["sword"]:
        sword_glint(acc, S, t)
    if SC["extras"]:
        for m in MOTES:  # dust/pollen drifting in the firelight
            x = m["x"] + m["ax"] * np.sin(TAU * m["cx"] * u + m["px"])
            y = m["y"] + m["ay"] * np.sin(TAU * m["cy"] * u + m["py"])
            b = 0.5 + 0.5 * np.sin(TAU * m["bc"] * u + m["bp"])
            splat(acc, x, y, m["s"], (1.0, 0.8, 0.5), 110 * b * b)
    out += acc
    if SC["extras"]:
        out = falling_leaves(out, t)
    if SC["nose"]:
        out = nose_smoke(out, t)

    return np.clip(out, 0, 255).astype(np.uint8)


_CTX = None


def _work(f):
    return frame(*_CTX, f)


def main():
    global _CTX, SC
    args = sys.argv[1:]
    if args and args[0] == "--scene":
        SC = SCENES[args[1]]
        args = args[2:]
    src = args[0]
    dst = args[1] if len(args) > 1 else SC["out"]
    base = load(src)
    S = build(base)
    ff, em, steam = make_particles()
    _CTX = (base, S, ff, em, steam)
    only = [int(a) for a in args[2:]]
    if only:  # preview stills
        for f in only:
            Image.fromarray(_work(f)).save(f"{dst}.{f:04d}.png")
        return
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", dst]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(4) as pool:  # forked workers inherit _CTX
        for f, img in enumerate(pool.imap(_work, range(N), chunksize=4)):
            p.stdin.write(img.tobytes())
            if f % 120 == 0:
                print(f"frame {f}/{N}", flush=True)
    p.stdin.close()
    p.wait()


if __name__ == "__main__":
    main()
