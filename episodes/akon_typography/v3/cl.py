import sys;sys.path.insert(0,'ak')
import cv2,numpy as np
from sr import one
f=np.float32;G=lambda x,s:cv2.GaussianBlur(f(x),(0,0),s)
c=cv2.VideoCapture('ak/clip.mp4');best=None
for i in range(int(224.95*23.976),int(226.35*23.976)):
    c.set(1,i);q,x=c.read();x=x[:,120:840];b=x.astype(f)/255;s=b[...,0]-b[...,2];e=((s<.2)&(b.mean(2)>.6))[3:6,150:560].mean()
    if best is None or e<best[0]:best=(e,i,x)
print(best[:2]);X={0:(best[2],None)}
c.set(1,int(132.4*23.976));q,a=c.read();X[1]=(a[:,120:840],(420,85,600,165));c.set(1,int(131.8*23.976));q,a2=c.read();X[2]=(a2[:,120:840],None)
cv2.imwrite('ak3/b0.png',best[2]);cv2.imwrite('ak3/b1.png',X[1][0]);cv2.imwrite('ak3/b2.png',X[2][0])
cv2.imwrite('ak3/t.jpg',np.hstack([v[0][:260] for v in X.values()]))
