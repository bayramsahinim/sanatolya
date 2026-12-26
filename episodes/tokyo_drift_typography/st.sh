cd "$(dirname "$0")/.."; o=$1; shift; rm -f td/st/*.jpg; printf "%s\n" "$@" | xargs -P4 -n $(( ($#+3)/4 )) python3 td/movie.py s 2>&1 | grep -vi warn | tail -8
python3 -c "
import cv2,glob,numpy as np
R=[]
for f in sorted(glob.glob('td/st/*.jpg')):
    x=cv2.resize(cv2.imread(f),(840,472),interpolation=3);cv2.putText(x,f[-9:-4],(6,20),0,.6,(0,160,0),2);R.append(x)
while len(R)%3:R.append(np.zeros_like(R[0]))
cv2.imwrite('td/f/$o.jpg',np.vstack([np.hstack(R[i:i+3]) for i in range(0,len(R),3)]),[1,90])"
