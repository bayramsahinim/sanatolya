import numpy as np,cv2
from kit import *
cv2.setNumThreads(1)
W,H,FPS=1920,1080,30
cl=lambda x,a=0.,b=1.:max(a,min(b,x))
def eo(x,p=3): return 1-(1-cl(x))**p
def eio(x): x=cl(x);return x*x*(3-2*x)
def back(x,s=1.9): x=cl(x)-1;return x*x*((s+1)*x+s)+1
class L:
    "layer: img straight rgba; pos in comp px; z = parallax factor (1 = focal plane)"
    def __init__(s,img,x,y,sc=1.,rot=0.,z=1.,t0=-9,t1=99,inn='pop',d=.22,op=1.,blur=0,anim=None,add=False):
        p=img.copy();p[...,:3]*=p[...,3:];s.im=p;s.x,s.y,s.sc,s.rot,s.z,s.t0,s.t1,s.inn,s.d,s.op,s.anim,s.add=x,y,sc,rot,z,t0,t1,inn,d,op,anim,add
        if blur: s.im=cv2.GaussianBlur(s.im,(0,0),blur)
    def draw(s,F,t,cam):
        if t<s.t0 or t>=s.t1:return
        u=(t-s.t0)/s.d;x,y,k,r,o,ry=s.x,s.y,s.sc,s.rot,s.op,0.
        if s.t0>-5:
            e=eo(u)
            if s.inn=='slam':k*=1+1.1*(1-eo(u,4));o*=cl(u*3)
            elif s.inn=='pop':k*=.55+.45*back(u);o*=cl(u*3)
            elif s.inn=='left':x-=1500*(1-e)
            elif s.inn=='right':x+=1500*(1-e)
            elif s.inn=='up':y+=1000*(1-eo(u,4))
            elif s.inn=='down':y-=1000*(1-eo(u,4))
            elif s.inn=='swing':ry=(1-back(u))*1.35;o*=cl(u*3)
            elif s.inn=='fade':o*=cl(u)
            elif s.inn=='flick':o*=1 if u>=1 else (1 if int(u*7)%2 else .15)
        if s.anim:
            a=s.anim(t);x+=a.get('x',0);y+=a.get('y',0);k*=a.get('k',1);r+=a.get('r',0);o*=a.get('o',1);ry+=a.get('ry',0)
        if o<=.003:return
        cx,cy,cz,cr=cam;z=1+(cz-1)*s.z
        h,w=s.im.shape[:2];q=np.float32([[-w/2,-h/2],[w/2,-h/2],[w/2,h/2],[-w/2,h/2]])*k
        th=np.deg2rad(r);R=np.float32([[np.cos(th),np.sin(th)],[-np.sin(th),np.cos(th)]])
        if ry:
            X=q[:,0]*np.cos(ry);Z=q[:,0]*np.sin(ry);f=1600/(1600+Z);q=np.stack([X*f,q[:,1]*f],1)
        q=q@R+np.float32([x-W/2-cx*s.z,y-H/2-cy*s.z]);q*=z
        t2=np.deg2rad(cr);q=q@np.float32([[np.cos(t2),np.sin(t2)],[-np.sin(t2),np.cos(t2)]])+np.float32([W/2,H/2])
        x0,y0=np.floor(q.min(0)).astype(int)-1;x1,y1=np.ceil(q.max(0)).astype(int)+1
        x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,W),min(y1,H)
        if x1-x0<2 or y1-y0<2:return
        M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),(q-np.float32([x0,y0])).astype(np.float32))
        g=cv2.warpPerspective(s.im,M,(int(x1-x0),int(y1-y0)),flags=cv2.INTER_AREA if k*z<.6 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)*o
        v=F[y0:y1,x0:x1]
        if s.add:v+=g[...,:3]
        else:
            v*=1-g[...,3:];v+=g[...,:3]
def load(n,sc=1.,g=False):
    a=cv2.imread(f'as/{n}.png',-1).astype(np.float32)/255
    if sc!=1:a=cv2.resize(a,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_CUBIC);a=np.clip(a,0,1)
    if g:
        l=a[...,:3].mean(2)+(noise(*a.shape[:2],5,9)-.5)*.35;a=rgba(halftone(np.clip(l,0,1),6,mix=.55),a[...,3])
    return a
def sticker(photo,mask,border=16,p=7,scale=1.,gamma=1.,mix=.42,col=CREAM):
    "real photo -> b/w halftone cut-out with cream paper edge. Only tone changes, never the person."
    g=cv2.cvtColor(photo,cv2.COLOR_BGR2GRAY);g=cv2.resize(g,None,fx=scale,fy=scale,interpolation=cv2.INTER_CUBIC);m=cv2.resize(mask,(g.shape[1],g.shape[0]),interpolation=cv2.INTER_CUBIC)
    m=np.clip((cv2.GaussianBlur(m,(0,0),1.5)-.5)*5+.5,0,1)
    v=g[m>.7];lo,hi=np.percentile(v,[1.5,98.5]);x=np.clip((g.astype(np.float32)-lo)/(hi-lo),0,1)**gamma
    x=np.clip(x+.45*(x-cv2.GaussianBlur(x,(0,0),14)),0,1);hh,ww=x.shape;x=np.clip(x+(noise(hh,ww,2,4,2)-.5)*.12,0,1)
    B=border+14;x=cv2.copyMakeBorder(x,B,0,B,B,cv2.BORDER_REPLICATE);m=cv2.copyMakeBorder(m,B,0,B,B,cv2.BORDER_CONSTANT)
    e=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*border+1,)*2));e=np.clip((cv2.GaussianBlur(e,(0,0),5)-.5)*6+.5,0,1)
    out=rgba((0,0,0),cv2.GaussianBlur(np.roll(e,(12,14),(0,1)),(0,0),12)*.75)
    n=noise(*e.shape,40,8)[...,None];out=over(out,rgba((np.array(CREAM,np.float32)/255*(.86+.2*n)).astype(np.float32),e))
    return over(out,rgba(halftone(x,p,mix=mix,hi=col),m))
