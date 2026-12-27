import cv2,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor as E
f=sys.argv[1]
def rd(a,b):
    c=cv2.VideoCapture(f);c.set(1,a);o=[]
    for i in range(a,b):
        k,x=c.read()
        if not k:break
        o.append(cv2.resize(x,(320,180),interpolation=3))
    return o
with E(4) as e:F=sum(e.map(lambda q:rd(*q),[(k,min(k+240,958)) for k in range(0,958,240)]),[])
print(len(F));d=[np.abs(F[i].astype(int)-F[i-1]).mean() for i in range(1,len(F))]
print('nearly still:',[(i+1,round(x,2)) for i,x in enumerate(d) if x<1.4][:80])
for p in range(2):
    S=F[p*480:(p+1)*480:6];R=[]
    for j,x in enumerate(S):x=x.copy();cv2.putText(x,f'{28.236+(p*480+j*6)*1001/24000:.2f}',(3,174),0,.45,(0,220,0),1);R.append(x)
    while len(R)%8:R.append(R[0]*0)
    cv2.imwrite(f'h/c{p}.jpg',np.vstack([np.hstack(R[k:k+8]) for k in range(0,len(R),8)]),[1,88])
