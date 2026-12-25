from text3 import *
import math
rd=lambda p,sc=1.:cv2.resize(cv2.imread(p),None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_CUBIC).astype(np.float32)/255
def tone(im,c0=(8,4,14),c1=(24,18,170),c2=(150,205,255),g=1.):
    "photo -> black / blood red / warm cream tritone (keeps photographic detail)"
    l=np.clip(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),0,1)**g;return np.dstack([np.interp(l,[0,.5,1],[c0[i]/255,c1[i]/255,c2[i]/255]) for i in range(3)]).astype(np.float32)
def crisp(im,a=.8,s=3):return np.clip(im+a*(im-cv2.GaussianBlur(im,(0,0),s)),0,1)
full=lambda im:rgba(im,np.ones(im.shape[:2],np.float32))
def smoke(w,h,seed,col=(120,120,215),d=1.):
    n=noise(h,w,240,seed,6);y,x=np.mgrid[-1:1:h*1j,-1:1:w*1j];a=np.clip((n-.42)*3.4,0,1)*np.clip(1.15-np.hypot(x,y)**1.6,0,1)*d
    sh=np.clip(.55+(n-np.roll(n,18,0))*7,.15,1.25)[...,None]*np.array(col,np.float32)/255
    return rgba(cv2.GaussianBlur(sh.astype(np.float32),(0,0),6),cv2.GaussianBlur(a.astype(np.float32),(0,0),10))
def glowdisc(w,h,col,a=1.):
    y,x=np.mgrid[-1:1:h*1j,-1:1:w*1j];r=np.clip(1-np.hypot(x,y),0,1).astype(np.float32)**2.2;return rgba(col,r*a)
_c={}
def memo(f):
    def g(*a,**k):
        q=(f.__name__,a,tuple(sorted(k.items())))
        if q not in _c:_c[q]=f(*a,**k)
        return _c[q]
    return g
@memo
def art(k,h):
    im=cv2.imread(f'ph/{k}_c.png');m=cv2.imread(f'ph/{k}_a.png',0).astype(np.float32)/255
    return sticker(im,m,scale=h/im.shape[0],p=6,mix=.27,border=10)
@memo
def boom():
    im=cv2.imread('st/boom6.png');b=np.uint8(im.min(2)<238);b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((41,41)));b=cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((15,15)))
    c=max(cv2.findContours(b,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea);m=np.zeros(b.shape,np.uint8);cv2.drawContours(m,[c],-1,255,-1);m=cv2.erode(m,np.ones((5,5)))
    x,y,w,h=cv2.boundingRect(c);im=im[y:y+h,x:x+w].astype(np.float32)/255;m=cv2.GaussianBlur(m[y:y+h,x:x+w],(0,0),1.2).astype(np.float32)/255
    g=im.mean(2,keepdims=True);im=crisp(np.clip((im*.45+g*.55)*np.array([.82,.9,1.08])*1.0,0,1).astype(np.float32),.7);return rgba(im,m)
@memo
def deck(): return cv2.imread('st/vinyl8.png').astype(np.float32)/255
@memo
def court(): return cv2.resize(cv2.imread('st/palm5.png'),(2880,1920),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
