import sys,cv2,numpy as np
sys.argv=['x'];import mix9 as M
R=(.12,.09,1.);d={}
def c(src,crop,h,name,lift=1.):
    x=cv2.imread(src);H,W=x.shape[:2];x=x[int(crop[1]*H):int(crop[3]*H),int(crop[0]*W):int(crop[2]*W)];cv2.imwrite(f'v10/{name}_src.png',x);d[name]=M.cutout(f'v10/{name}_src.png',h,lift,.0,R)
import os;os.makedirs('v10',exist_ok=True)
c('v3/p/ez_15.jpg',(.13,.16,.50,.98),1500,'ezs');c('v2/ezb_n.png',(.13,.0,1.,1.),2000,'ezb');c('v3/p/lac_c.jpg',(0,.25,1,1),900,'lac');c('v3/p/low_32.jpg',(0,.33,1,.95),900,'low')
np.savez('v10/cut.npz',**d);o=[]
for k,x in d.items():
    x=x.astype(np.float32);y=x[...,:3]+(1-x[...,3:])*[.4,0,.4];s=560/y.shape[0];s=min(s,800/y.shape[1]);y=cv2.resize(y,None,fx=s,fy=s);z=np.zeros((560,800,3));z[:y.shape[0],:y.shape[1]]=y;o.append(z);print(k,x.shape)
cv2.imwrite('v10/c.jpg',np.vstack([np.hstack(o[:2]),np.hstack(o[2:])])*255)
