import sys;sys.path.insert(0,'g6')
import bi,cv2,numpy as np
R=[]
for k in sys.argv[1:]:
    x=cv2.imread(f'g7/{k}.png');h,w=x.shape[:2];y=cv2.resize(x,(1024,1024),interpolation=3)[...,::-1].astype(np.float32)/255
    r=bi.s.run(None,{bi.nm:((y-bi.M)/bi.S).transpose(2,0,1)[None]})[-1][0,0];r=cv2.resize(np.float32(1/(1+np.exp(-r))),(w,h),interpolation=cv2.INTER_CUBIC);np.save(f'g7/{k}_m.npy',r)
    g=(x@np.float32([.18,.5,.32]))[...,None].repeat(3,2);a=np.clip((r-.18)/.74,0,1)[...,None];v=np.uint8(g*a+(1-a)*np.array([40,40,215]));R.append(cv2.resize(v,(int(w*800/h),800),interpolation=3))
cv2.imwrite('g6/ph.jpg',np.hstack(R))
