import sys;sys.path.insert(0,'v11')
from lam import *
BX={75:(622,712,280),76:(622,712,280),77:(598,698,280),78:(583,684,280),79:(606,692,280),80:(616,694,280),81:(616,694,280),315:(570,678,90),422:(570,682,164),444:(568,674,78),488:(590,700,90),489:(590,690,90),490:(600,682,90),491:(580,678,90),492:(618,708,90),493:(580,674,90),521:(572,672,150),522:(596,692,150),523:(618,708,150),524:(598,700,150),525:(588,690,150),558:(572,670,114),557:(620,708,114)}
o=[]
for i in map(int,sys.argv[1:]):
    a,b,h=BX[i];x=rd(i);x0,y0,n=(60,380,600) if h>200 else (104,392,512);c=x[y0:y0+n,x0:x0+n];k=np.zeros((n,n),f32);k[a-y0:b-y0,360-h-x0:360+h-x0]=1
    C_=cv2.resize(c,(512,512),interpolation=3);K_=cv2.resize(k,(512,512),interpolation=0);r=L.run(None,{L.get_inputs()[0].name:(C_[...,::-1].astype(f32)/255).transpose(2,0,1)[None],L.get_inputs()[1].name:K_[None,None]})[0][0].transpose(1,2,0)[...,::-1]
    r=cv2.resize(r*(255 if r.max()<3 else 1),(n,n));w=cv2.GaussianBlur(k,(0,0),2)[...,None];y=x.copy();y[y0:y0+n,x0:x0+n]=np.uint8(np.clip(c*(1-w)+r*w,0,255));cv2.imwrite(f'v11/mg/{i:04d}.png',y)
    if os.path.exists(f'v11/hi/{i:04d}.jpg'):os.remove(f'v11/hi/{i:04d}.jpg')
    o.append(cv2.resize(y[500:760,60:660],None,fx=.45,fy=.45));cv2.putText(o[-1],str(i),(3,18),0,.6,(0,255,0),1)
cv2.imwrite(f'v11/x{sys.argv[1]}.jpg',np.hstack(o))
