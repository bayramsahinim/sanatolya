import cv2,glob,numpy as np,sys
a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];R=[];p=None;st=[]
for f in sorted(glob.glob('td2/r/r*.mp4')):
    n=int(f[-8:-4])
    if not a<=n<b:continue
    c=cv2.VideoCapture(f);i=n
    while 1:
        q,x=c.read()
        if not q:break
        s=cv2.resize(x,(96,54),interpolation=3).astype(float)
        if p is not None and abs(s-p).mean()<.25:st.append(i)
        p=s
        if i%8==3:y=cv2.resize(x,(280,158),interpolation=3);cv2.putText(y,f'{i/25:.2f}',(4,14),0,.42,(0,150,0),1,cv2.LINE_AA);R.append(y)
        i+=1
while len(R)%9:R.append(np.zeros_like(R[0]))
cv2.imwrite(f'td2/f/{o}.jpg',np.vstack([np.hstack(R[k:k+9]) for k in range(0,len(R),9)]),[1,90]);print('still frames',st)
