import cv2,glob,numpy as np
c=cv2.VideoCapture(glob.glob('uploads/fcb2777f*')[0])
for n,a,b in(('G',262,320),('H',408,457),('A',1826,2001),('F',2612,2678),('C',2889,3020),('D',4914,4984),('K',6517,6546)):
    c.set(1,a);p=None;d=[]
    for i in range(a,b):
        q,x=c.read();x=x[70:470];cv2.imwrite(f'td3/src/{i:05d}.png',x);s=cv2.resize(x,(240,100),interpolation=3).astype(float)
        if p is not None:d.append(abs(s-p).mean())
        p=s
    print(n,'step sizes',[round(v,1) for v in d[:40]])
