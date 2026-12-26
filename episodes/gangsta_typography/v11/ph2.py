import sys,cv2,numpy as np
sys.path[:0]=['v11','.'];from sr import up;from isn import isnet
U='/root/.claude/uploads/8ba8f4d5-50cb-5051-9efd-7812beae3a49/';f32=np.float32;d=dict(np.load('v11/ph.npz'))
for k,v,q in(('pacP','ca0bf662',.75),('ezB','3bcdf6ae',1)):
    im=cv2.imread(U+v+'-image.jpg');m=np.clip((isnet(im)-.5)*2.4+.5,0,1).astype(f32);s=cv2.resize(im,None,fx=q,fy=q,interpolation=3);x=up(s);h,w=x.shape[:2];r=min(1,2000/h);x=cv2.resize(x,None,fx=r,fy=r,interpolation=3);b=cv2.resize(im,(x.shape[1],x.shape[0]),interpolation=2);x=.8*x+.2*b.astype(f32);m=np.clip(cv2.resize(m,(x.shape[1],x.shape[0]),interpolation=2)*1.15-.12,0,1)
    if k=='ezB':m[:]=1
    d[k]=np.dstack([x,m*255]).clip(0,255).astype(np.uint8);print(k,d[k].shape)
np.savez('v11/ph.npz',**d);x=d['pacP'];a=x[...,3:]/255;cv2.imwrite('v11/pp.jpg',cv2.resize(np.uint8(x[...,:3]*a+np.array([40,40,220])*(1-a)),(800,800),interpolation=3))
