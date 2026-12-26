cd /tmp/claude-0/s/912151684946/scratchpad; o=$1; shift; rm -f g6/st/*.jpg
echo "$@" | tr ' ' '\n' > g6/tt; for j in 0 1 2 3;do timeout ${LIM:-100} python3 g6/movie.py s $(awk "NR%4==$j" g6/tt) 2>&1 | grep -v "^ \|WARN" | tail -2 & done; wait
python3 - "$o" "$@" <<'P'
import cv2,sys,os,numpy as np
o=[]
for t in map(float,sys.argv[2:]):
    f=f'g6/st/{t:05.2f}.jpg';x=cv2.resize(cv2.imread(f),(640,360),interpolation=3) if os.path.exists(f) else np.zeros((360,640,3),np.uint8);cv2.putText(x,f'{t:.2f}',(5,18),0,.6,(0,190,0),2);o.append(x)
while len(o)%3:o.append(o[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[i:i+3]) for i in range(0,len(o),3)]))
P
