from kit import *
from eng import *
def word(txt,font='goth',size=380,tex='chrome',seed=1):
    """reference-style word: per-letter dict(dim, lit) layers so each letter ignites when sung"""
    base=chrome(txt,font,size,seed);m=tmask(txt,font,size,80)
    if tex=='rust':
        H0,W0=m.shape;n=noise(H0,W0,30,seed)*.5+noise(H0,W0,5,seed+1)*.5
        c=np.array([.12,.13,.62],np.float32)*(.45+1.1*n[...,None])
        l=base[...,:3].mean(2,keepdims=True);c=c*.75+l*c*1.3
        base=over(base,rgba(np.clip(c,0,1).astype(np.float32),cv2.GaussianBlur(m,(0,0),1)))
    if tex=='gold':
        l=base[...,:3].mean(2);g=np.dstack([np.interp(l,[0,.35,.7,1],q) for q in((.02,.05,.28,.75),(.04,.38,.74,.97),(.10,.68,.97,1.))]).astype(np.float32);base=np.dstack([g,base[...,3]])
    dim=base.copy();dim[...,:3]*=.32
    b=(m>.5).astype(np.uint8);o=(cv2.dilate(b,np.ones((3,3)))-cv2.erode(b,np.ones((5,5)))).astype(np.float32);o=cv2.GaussianBlur(o,(0,0),1)
    glow=np.clip(o*1.1+cv2.GaussianBlur(o,(0,0),7)*1.3+cv2.GaussianBlur(o,(0,0),26)*1.5,0,1)
    col=np.array([.90,.95,1.],np.float32)
    lit=over(base,rgba(np.ones(m.shape+(3,),np.float32)*col,glow))
    ln=rgba(np.ones(m.shape+(3,),np.float32)*col,o*.8)     # thin outline seen where the word runs behind a person
    f=ImageFont.truetype(F[font],size);x0=f.getbbox(txt)[0];ed=[80-x0+f.getlength(txt[:i]) for i in range(len(txt)+1)];ed[0]=0;ed[-1]=m.shape[1]
    return dim,lit,ln,ed
class Word(L):
    "t0 = sung time; before that it already hangs in the scene unlit"
    def __init__(s,w,x,y,sc,rot=0,z=1,t0=0,step=.045,outline=False,vis=-9,**k):
        s.dim,s.lit,s.ln,s.ed=[a if isinstance(a,list) else np.dstack([a[...,:3]*a[...,3:],a[...,3]]) for a in w];s.sing=t0;s.step=step;s.outl=outline
        super().__init__(w[0],x,y,sc,rot,z,t0=vis,**k)
    def draw(s,F_,t,cam):
        if s.outl: s.im=s.ln*(.5*cl((t-s.sing)/.2))
        else:
            H0,W0=s.dim.shape[:2];g=np.zeros(W0,np.float32)
            for i in range(len(s.ed)-1):
                u=t-s.sing-i*s.step
                v=0 if u<0 else (1. if u>.16 else (1. if int(u*30)%2==0 else .25))
                g[int(s.ed[i]):int(s.ed[i+1])]=v
            g=cv2.GaussianBlur(g[None],(0,0),6)[0][None,:,None];s.im=s.dim*(1-g)+s.lit*g
        super().draw(F_,t,cam)
# ---- lens / post
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
vg=1-.55*np.clip(np.hypot((xx-W/2)/(W/2),(yy-H/2)/(H/2))-.45,0,1)[...,None]**1.4
GR=[cv2.GaussianBlur(np.random.default_rng(i).normal(0,1,(H,W)).astype(np.float32),(0,0),.8)[...,None] for i in range(6)]
def melt(F_,k,seed=0):
    "glass lens melt seen in references 1/2: bright blobs, spectral edges"
    if k<=.01:return F_
    s=cv2.resize(F_,(W//2,H//2));l=cv2.GaussianBlur(s.mean(2),(0,0),4+10*k)
    gx=cv2.Sobel(l,cv2.CV_32F,1,0,ksize=5);gy=cv2.Sobel(l,cv2.CV_32F,0,1,ksize=5);x=xx[:H//2,:W//2];y=yy[:H//2,:W//2]
    o=[cv2.remap(cv2.GaussianBlur(s[...,c],(0,0),.6+5*k),x-gx*k*a,y-gy*k*a*1.7,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT) for c,a in((0,26),(1,34),(2,43))]
    return cv2.resize(np.dstack(o),(W,H))*(1+.35*k)
def dirblur(F_,L_,ang):
    if L_<3:return F_
    s=cv2.resize(F_,(W//2,H//2));n=int(L_/2)|1;K=np.zeros((n,n),np.float32);c=n//2;d=np.deg2rad(ang)
    cv2.line(K,(int(round(c-np.cos(d)*c)),int(round(c-np.sin(d)*c))),(int(round(c+np.cos(d)*c)),int(round(c+np.sin(d)*c))),1.);K/=K.sum()
    b=cv2.resize(cv2.filter2D(s,-1,K,borderType=cv2.BORDER_REFLECT),(W,H));a=cl(L_/14);return F_*(1-a)+b*a
def post(F_,n,t,hit=0.):
    s=cv2.resize(F_,(W//4,H//4),interpolation=cv2.INTER_AREA);b=np.clip(s-.62,0,None)
    b=cv2.GaussianBlur(b,(0,0),6)*1.1+cv2.GaussianBlur(b,(0,0),26)*1.3;F_=F_+cv2.resize(b,(W,H))*.8
    ca=1.0012+.006*hit
    R=lambda c,k:cv2.warpAffine(F_[...,c],np.float32([[k,0,W/2*(1-k)],[0,k,H/2*(1-k)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    F_=np.dstack([R(0,2-ca),F_[...,1],R(2,ca)])
    F_=F_*vg;F_=F_/(1+np.clip(F_-.8,0,None)*.6);F_=F_+(GR[n%6])*.028*(1.1-np.clip(F_.mean(2,keepdims=True),0,1))
    return np.uint8(np.clip(F_,0,1)*255)
