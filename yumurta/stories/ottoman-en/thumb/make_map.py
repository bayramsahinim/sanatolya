"""Flat 'poster' map for the thumbnail: blue sea, yellow land, red Ottoman territory (1600), thick black coastlines."""
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
D = os.path.dirname(os.path.abspath(__file__))
base = Image.open(os.path.join(D, '..', 'assets', 'map', 'base.jpg')).convert('RGB')
BW, BH = base.size
W, H = 2560, 1440
LON0, LON1 = 4.0, 64.0
LAT1 = 57.0
k = W / (LON1 - LON0)                         # px per degree (equirect)
LAT0 = LAT1 - H / k
def P(lon, lat): return ((lon - LON0) * k, (LAT1 - lat) * k)
# crop base to view, find sea
x0, x1 = (LON0 + 15) / 80 * BW, (LON1 + 15) / 80 * BW
y0, y1 = (58 - LAT1) / 50 * BH, (58 - LAT0) / 50 * BH
crop = base.crop((int(x0), int(y0), int(x1), int(y1))).resize((W, H), Image.LANCZOS)
a = np.asarray(crop).astype(int)
sea = (a[..., 2] > a[..., 0] + 25) & (a[..., 0] < 90)
sea = np.asarray(Image.fromarray((sea * 255).astype('uint8')).filter(ImageFilter.MedianFilter(9))) > 127
# empire mask
terr = Image.new('L', (W, H), 0); d = ImageDraw.Draw(terr)
for poly in json.load(open(os.path.join(D, '..', 'territories.json')))['1600']:
    d.polygon([P(*p) for p in poly], fill=255)
emp = (np.asarray(terr) > 127) & ~sea
SEA, LAND, RED = (38, 112, 214), (245, 196, 30), (222, 36, 46)
out = np.zeros((H, W, 3), 'uint8'); out[:] = LAND; out[sea] = SEA
sh = np.zeros_like(emp); sh[16:, 12:] = emp[:-16, :-12]          # drop shadow of the empire onto land and sea
sh = np.asarray(Image.fromarray((sh * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(6))) / 255.0
out = (out * (1 - .38 * sh[..., None])).astype('uint8'); out[emp] = RED
# wavy dashes on sea like the reference
img = Image.fromarray(out); d = ImageDraw.Draw(img)
rng = np.random.default_rng(3)
for _ in range(900):
    x, y = rng.integers(0, W), rng.integers(0, H)
    if sea[y, x] and sea[y, min(W - 1, x + 30)]: d.line([(x, y), (x + 14, y - 3)], fill=(70, 140, 230), width=4)
# black outlines: coast + empire border
def edge(m, w):
    im = Image.fromarray((m * 255).astype('uint8'))
    return np.asarray(im.filter(ImageFilter.MaxFilter(w))) != np.asarray(im.filter(ImageFilter.MinFilter(w)))
o = np.asarray(img).copy(); o[edge(sea, 7) | edge(emp, 7)] = (15, 15, 15)
Image.fromarray(o).save(os.path.join(D, 'map.png'))
json.dump({'W': W, 'H': H, 'lon0': LON0, 'lat1': LAT1, 'k': k}, open(os.path.join(D, 'map.json'), 'w'))
print('ok', P(28.97, 41.01), P(16.37, 48.21))
