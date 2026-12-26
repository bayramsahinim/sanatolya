cd /tmp/claude-0/s/912151684946/scratchpad; mkdir -p v11/st; o=$1; shift; a=("$@"); n=${#a[@]}
for i in 0 1 2;do l=();for((j=i;j<n;j+=3));do l+=(${a[j]});done; [ ${#l[@]} -gt 0 ] && python3 v12/movie.py s ${l[@]} 2>&1 | tail -4 & done; wait
python3 - $o "$@" <<'P'
import cv2,sys,numpy as np
o=[]
for a in sys.argv[2:]:
    x=cv2.imread(f'v12/st/{float(a):05.2f}.jpg')
    if x is None:x=np.zeros((1080,1920,3),np.uint8)
    x=cv2.resize(x,(640,360),interpolation=3);cv2.putText(x,a,(6,22),0,.7,(0,255,0),2);o.append(x)
while len(o)%3:o.append(o[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[i:i+3]) for i in range(0,len(o),3)]))
P
