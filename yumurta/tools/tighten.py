"""Tighten a narration take like the reference Shorts (3.5-4 words/s, almost no pauses):
pauses longer than MAXGAP are cut down to it (20 ms crossfades), then the take is sped up by TEMPO (atempo, pitch kept).
usage: python3 yumurta/tools/tighten.py in.wav out.wav [tempo=1.2] [maxgap=.22]"""
import sys, subprocess, numpy as np, soundfile as sf
src, dst = sys.argv[1], sys.argv[2]
tempo = float(sys.argv[3]) if len(sys.argv) > 3 else 1.2
maxgap = float(sys.argv[4]) if len(sys.argv) > 4 else .22
x, sr = sf.read(src); x = x if x.ndim == 1 else x.mean(1)
hop = int(.01 * sr); e = np.array([np.sqrt(np.mean(x[k:k + hop] ** 2)) for k in range(0, len(x) - hop, hop)])
q = e < .02 * np.percentile(e, 98)
nz = np.where(~q)[0]; x = x[max(0, nz[0] * hop - int(.02 * sr)): (nz[-1] + 1) * hop + int(.08 * sr)]
e = e[max(0, nz[0] - 2): nz[-1] + 9]; q = e < .02 * np.percentile(e, 98)
out, last, k, xf = [], 0, 0, int(.02 * sr)
while k < len(q):
    if q[k]:
        j = k
        while j < len(q) and q[j]: j += 1
        if (j - k) * .01 > maxgap + .04:
            a0 = (k + int(maxgap / 2 * 100)) * hop; b0 = (j - int(maxgap / 2 * 100)) * hop
            seg = x[last:a0].copy()
            if out and len(seg) > xf: seg[:xf] = seg[:xf] * np.linspace(0, 1, xf) + out[-1][-xf:] * np.linspace(1, 0, xf); out[-1] = out[-1][:-xf]
            out.append(seg); last = b0
        k = j
    else: k += 1
out.append(x[last:]); y = np.concatenate(out).astype(np.float32)
tmp = dst + '.tmp.wav'; sf.write(tmp, y, sr)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-af', f'atempo={tempo}', dst], check=True)
import os; os.remove(tmp)
print(dst, round(sf.info(dst).duration, 2), 's')
