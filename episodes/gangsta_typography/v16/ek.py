import sys;sys.path.insert(0,'g6')
import bi,cv2,numpy as np
x=cv2.imread('g5/eazK.png')[...,:3];h,w=x.shape[:2];y=cv2.resize(x,(1024,1024),interpolation=3)[...,::-1].astype(np.float32)/255
r=bi.s.run(None,{bi.nm:((y-bi.M)/bi.S).transpose(2,0,1)[None]})[-1][0,0];r=cv2.resize(np.float32(1/(1+np.exp(-r))),(w,h),interpolation=cv2.INTER_CUBIC);np.save('g6/eazK_m.npy',r)
o=np.load('g5/eazK_a.npy');v=lambda a:np.uint8(x*a[...,None].clip(0,1)+(1-a[...,None].clip(0,1))*np.array([60,60,220]));cv2.imwrite('g6/ph.jpg',cv2.resize(np.hstack([v(o),v(r)]),(1500,1000),interpolation=3))
