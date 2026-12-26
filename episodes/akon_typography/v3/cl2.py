import sys;sys.path.insert(0,'ak')
import cv2,numpy as np
from sr import one
f=np.float32;G=lambda x,s:cv2.GaussianBlur(f(x),(0,0),s)
O=[]
def fbm(h,w,r,o,s0):
    z=np.zeros((h,w),f);a=1.
    for k in range(o):n=s0*2**k;z+=f(a*cv2.resize(r.normal(size=(max(2,int(n*h/w)+2),n+2)).astype(f),(w,h),interpolation=cv2.INTER_CUBIC));a*=.62
    return z/z.std()
for k,(im,(x0,y0,x1,y1),z) in enumerate((('b0',(168,0,548,150),2),('b1',(428,84,600,158),2),('b1',(528,40,680,108),2))):
    x=cv2.imread(f'ak3/{im}.png')[y0:y1,x0:x1]
    x=G(cv2.resize(f(x),None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC),4.5);r=np.random.default_rng(k+3);H_,W_=x.shape[:2];yy,xx=np.mgrid[0:H_,0:W_].astype(f);x=cv2.remap(x,xx+fbm(H_,W_,r,5,14)*5,yy+fbm(H_,W_,r,5,14)*5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);nz=fbm(H_,W_,r,6,9);b=np.clip(x/255,0,1);s=b[...,0]-b[...,2];l=b.mean(2);a=np.clip((.27-s)/.20,0,1)*np.clip((l-.45)/.25,0,1);h,w=a.shape
    n,lb,st,_=cv2.connectedComponentsWithStats(np.uint8(a>.25));j=1+st[1:,4].argmax();m=G(cv2.dilate(np.uint8(lb==j),np.ones((25,25),np.uint8)),6);a=a*np.clip(m,0,1)
    e=lambda n_,q:np.clip(np.minimum(np.arange(n_)+1,n_-np.arange(n_))/q,0,1)
    a=a*e(w,30)[None]*np.clip(np.arange(h)/(26 if k==0 else 14),0,1)[:,None]*np.clip((h-np.arange(h))/14,0,1)[:,None];a=np.clip(a+.22*nz*a*(1-a)*2.2,0,1);a=a*a*(3-2*a)
    g=np.clip((l-.45)/.52,0,1);v=np.arange(h)/h;g=.34+.62*g**1.3+.022*nz;g=g*(1.06-.42*v[:,None]**1.4)
    np.save(f'ak3/cl{k}.npy',np.dstack([g,a]).astype(np.float16));O.append(cv2.resize(np.uint8(255*np.clip(g*a+.07*(1-a),0,1)),(900,int(900*h/w))));print(h,w)
cv2.imwrite('ak3/t.jpg',np.vstack(O))
