"""Soft transitions like the reference Shorts: every HARD cut in a rendered video (one frame that changes a lot, its
neighbours calm) becomes a short zoom-dissolve: the last frame of the old shot grows a little and fades over the new
shot's first N frames. Whips (motion spread over several frames) are left alone.
usage: python3 yumurta/tools/dissolve.py in.mp4 out.mp4 [frames=8] [zoom=1.06]"""
import sys, subprocess, json, numpy as np
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
N = int(sys.argv[3]) if len(sys.argv) > 3 else 8
Z = float(sys.argv[4]) if len(sys.argv) > 4 else 1.06
pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'json', src], capture_output=True, text=True).stdout)['streams'][0]
w, h, fps = pr['width'], pr['height'], pr['r_frame_rate']
# pass 1: frame differences on a small copy
p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', src, '-vf', 'scale=54:96', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
a = np.frombuffer(p, np.uint8).reshape(-1, 96, 54).astype(float)
d = np.r_[0, np.abs(np.diff(a, axis=0)).mean((1, 2)), 0]          # d[i] = change from frame i-1 to i
cuts = [i for i in range(1, len(a)) if d[i] > 14 and d[i - 1] < 7 and d[i + 1] < 7]
print('hard cuts:', len(cuts), [round(c / 30, 2) for c in cuts])
# pass 2: stream, blend
rd = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', fps, '-i', '-',
                       '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
cutset = set(cuts); prev = None; held = None; k0 = -1; i = 0; fs = w * h * 3
while True:
    buf = rd.stdout.read(fs)
    if len(buf) < fs: break
    f = np.frombuffer(buf, np.uint8).reshape(h, w, 3)
    if i in cutset and prev is not None: held, k0 = prev, i
    out = f
    if held is not None and i - k0 < N:
        k = (i - k0 + 1) / (N + 1); e = k * k * (3 - 2 * k)
        s = 1 + (Z - 1) * e; im = Image.fromarray(held).resize((int(w * s), int(h * s)), Image.BILINEAR)
        L, T = (im.width - w) // 2, (im.height - h) // 2; A = np.asarray(im.crop((L, T, L + w, T + h)), np.float32)
        out = (A * (1 - e) + f.astype(np.float32) * e).astype(np.uint8)
    wr.stdin.write(out.tobytes()); prev = f; i += 1
wr.stdin.close(); wr.wait(); print(dst, i, 'frames')
