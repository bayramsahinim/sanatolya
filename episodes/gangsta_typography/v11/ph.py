import sys,cv2,numpy as np
sys.path[:0]=['v11','.'];from sr import up;from isn import isnet
U='/root/.claude/uploads/8ba8f4d5-50cb-5051-9efd-7812beae3a49/';f32=np.float32
P=dict(cubeA='fd4087b0',cubeB='967d24e6',pacA='8ab7a2c4',pacB='2108c044',ezA='60668c79',ezB='3bcdf6ae',ezC='f07b71a1')
d={}
for k,v in P.items():
    im=cv2.imread(U+v+'-image.jpg');m=np.clip((isnet(im)-.5)*2.4+.5,0,1).astype(f32);x=up(im);h,w=x.shape[:2];r=min(1,2000/h);x=cv2.resize(x,None,fx=r,fy=r,interpolation=3);b=cv2.resize(im,(x.shape[1],x.shape[0]),interpolation=cv2.INTER_CUBIC);x=.85*x+.15*b.astype(f32)
    m=cv2.resize(m,(x.shape[1],x.shape[0]),interpolation=cv2.INTER_CUBIC);m=np.clip(m*1.15-.12,0,1);d[k]=np.dstack([x,m*255]).clip(0,255).astype(np.uint8);print(k,d[k].shape,flush=True)
np.savez('v11/ph.npz',**d)
o=[]
for k,x in d.items():
    a=x[...,3:]/255;y=x[...,:3]*a+np.array([40,40,220])*(1-a);y=cv2.resize(np.uint8(y),(int(500*x.shape[1]/x.shape[0]),500),interpolation=3);o.append(y)
cv2.imwrite('v11/ph.jpg',np.hstack(o))
