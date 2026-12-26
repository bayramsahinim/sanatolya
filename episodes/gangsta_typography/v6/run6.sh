# usage: run6.sh [shot numbers]  one process per shot, three at a time; then join and add the soundtrack
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
[ -n "$1" ] && printf '%s\n' "$@" | xargs -P 3 -I{} sh -c 'python3 film6.py r {} >> fr6/log.txt 2>&1 || echo FAIL {} >> fr6/log.txt'
O=.
python3 - <<'P' || exit 1
import cv2,re,os
L=[(float(a),float(b)) for a,b in re.findall(r"^    S\(([\d.]+),([\d.]+),",open('film6.py').read(),re.M)];bad=[];c=''
for i,(a,b) in enumerate(L):
    f=f'fr6/s{i:02d}.mp4';n=int(cv2.VideoCapture(f).get(7)) if os.path.exists(f) else 0;w=min(int(round(27.95*30)),int(round(b*30)))-int(round(a*30));c+=f"file '{os.getcwd()}/{f}'\n"
    if n!=w:bad.append((i,n,w))
print('shots',len(L),'missing/short:',bad);open('fr6/c.txt','w').write(c);raise SystemExit(bool(bad))
P
ffmpeg -v error -y -f concat -safe 0 -i fr6/c.txt -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -movflags +faststart $O/Gangsta_Typography_v6_16x9_silent.mp4
ffmpeg -v error -y -i $O/Gangsta_Typography_v6_16x9_silent.mp4 -i mix6.wav -c:v copy -c:a aac -b:a 256k -movflags +faststart $O/Gangsta_Typography_v6_16x9.mp4
ls -la $O/*v6*
