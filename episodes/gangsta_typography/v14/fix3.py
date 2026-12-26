import cv2,numpy as np,sys
sys.path.insert(0,'v11')
from lam import L
f32=np.float32;o=[]
# polygon round the caption and its glow: it stays under the lower lip, so the mouth is the clip's own
PG={156:[(290,606),(352,606),(368,590),(407,588),(407,690),(290,690)],157:[(292,608),(352,608),(368,596),(414,592),(414,694),(292,694)],158:[(296,602),(352,602),(368,588),(412,584),(412,684),(296,684)]}
for i,p in PG.items():
    x=cv2.imread(f'v11/ref/f/{i:04d}.png');n=512;x0,y0=104,392;c=x[y0:y0+n,x0:x0+n];k=np.zeros((n,n),np.uint8);cv2.fillPoly(k,[np.int32([(a-x0,b-y0) for a,b in p])],1)
    r=L.run(None,{L.get_inputs()[0].name:(c[...,::-1].astype(f32)/255).transpose(2,0,1)[None],L.get_inputs()[1].name:k.astype(f32)[None,None]})[0][0].transpose(1,2,0)[...,::-1]
    r=r*(255 if r.max()<3 else 1);w=cv2.GaussianBlur(cv2.erode(k,np.ones((3,3)))*1.,(0,0),1.5)[...,None];y=x.copy();y[y0:y0+n,x0:x0+n]=np.uint8(np.clip(c*(1-w)+r*w,0,255));cv2.imwrite(f'v14/n{i}.png',y)
    q=cv2.imread(f'v11/mgb3/{i:04d}.png')[y0:y0+n,x0:x0+n];z=x.copy();z[y0:y0+n,x0:x0+n]=np.uint8(np.clip(c*(1-w)+q*w,0,255));cv2.imwrite(f'v14/o{i}.png',z);o.append(np.vstack([v[380:720,150:480] for v in(y,z)]))
cv2.imwrite('cov/t.jpg',np.hstack(o))
