import cv2,math,json,os,sys,numpy as np
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);cv2.ocl.setUseOpenCL(False)
W,H=2560,1440;f32=np.float32;FPS=24000/1001;T0=28.236;A=lambda *x:np.array(x,f32)
RED=A(.085,.045,.90);WHT=A(.905,.925,.94);BLK=A(.035,.03,.035);DRK=A(.05,.02,.30)
Y_,X_=np.mgrid[0:H,0:W].astype(f32)
cl=lambda x,a=0.,b=1.:min(max(x,a),b);cn=np.clip;mix=lambda a,b,u:a+(b-a)*u
def ss(a,b,x):
    u=cn((x-a)/(b-a),0,1);return u*u*(3-2*u)
eo=lambda a,b,t:1-(1-cl((t-a)/(b-a)))**3
ei=lambda a,b,t:cl((t-a)/(b-a))**3
eb=lambda a,b,t:(lambda u:1+2.4*(u-1)**3+1.4*(u-1)**2)(cl((t-a)/(b-a)))
def G(x,s):return cv2.GaussianBlur(x,(0,0),s)
def G4(x,s):
    h,w=x.shape[:2];return cv2.resize(G(cv2.resize(x,(w//4,h//4),interpolation=3),s/4),(w,h))
full=lambda c:np.ones((H,W,3),f32)*c
# ---------------------------------------------------------------- drums
BT=60/95.2;_b=json.load(open('h/beat.json'))
KICK=[x for x,p,k,s,h in _b if k>.62];SNR=[x for x,p,k,s,h in _b if s>.6]
def hit(t,S=None,d=9.):
    "1 on the stroke, then it dies"
    S=SNR if S is None else S;q=[t-x for x in S if -.012<=t-x<.6];return math.exp(-d*max(0,min(q))) if q else 0.
def shake(t,a=1.):
    k=hit(t,KICK,11)*a;return (math.sin(t*91)*7*k,math.cos(t*77)*8*k)
# ---------------------------------------------------------------- paper
@lru_cache(None)
def paper():
    r=np.random.default_rng(3);p=np.zeros((1240,2120),f32)
    for s,a in((1.2,.018),(5,.012),(60,.02),(220,.03)):
        q=cv2.resize(r.normal(size=(int(1240/s)+3,int(2120/s)+3)).astype(f32),(2120,1240),interpolation=2);p+=q*a
    y,x=np.mgrid[0:1240,0:2120].astype(f32)
    for i in range(9):                                       # folds of an old poster
        a=r.uniform(0,math.pi);c=r.uniform(-900,900);d=(x-1060)*math.cos(a)+(y-620)*math.sin(a)-c;w=np.interp((-(x-1060)*math.sin(a)+(y-620)*math.cos(a)),[-1000,-300,300,1000],r.uniform(0,1,4)).astype(f32);p+=w*(.035*np.exp(-(d/2.2)**2)-.03*np.exp(-((d-5)/5)**2)+.012*np.tanh(d/60)*np.exp(-np.abs(d)/160))
    return 1+p
def pap(col=WHT,dx=0,dy=0,k=1.):
    x,y=int(100+dx*.0)%200,int(80+dy*.0)%160;q=paper()[y:y+H,x:x+W];return ((1+(q-1)*k)[...,None]*col).astype(f32)
@lru_cache(None)
def grit():
    "worn printing ink"
    r=np.random.default_rng(9);n=cv2.resize(r.normal(size=(700,1000)).astype(f32),(2000,1400),interpolation=2)+.9*cv2.resize(r.normal(size=(180,250)).astype(f32),(2000,1400),interpolation=2)+.8*cv2.resize(r.normal(size=(40,60)).astype(f32),(2000,1400),interpolation=2);return cn((2.35-n)/.35,0,1)
@lru_cache(None)
def grain(i):return cv2.resize(np.random.default_rng(100+i).normal(size=(H//2,W//2)).astype(f32),(W,H),interpolation=1)
@lru_cache(None)
def dots(p=7.):
    u,v=(X_+Y_)*.7071/p,(X_-Y_)*.7071/p;return .5+.25*(np.cos(2*np.pi*u)+np.cos(2*np.pi*v))
def tone(g,k=1.,p=7.):
    "printed dots in the middle greys"
    return cn(g+(dots(p)-.5)*.34*k*cn(1-np.abs(g-.45)/.42,0,1),0,1)
# ---------------------------------------------------------------- placing
def mat(cx,cy,sx,sy,ang,w,h,shx=0.):
    c,s=math.cos(ang),math.sin(ang);m=np.array([[c*sx,-s*sy+shx*sy,0],[s*sx,c*sy,0]],np.float64);m[:,2]=[cx-m[0,0]*w/2-m[0,1]*h/2,cy-m[1,0]*w/2-m[1,1]*h/2];return m
def warp(im,m,inter=cv2.INTER_LINEAR):
    h,w=im.shape[:2];p=m@np.array([[0,w,w,0],[0,0,h,h],[1,1,1,1.]]);x0,y0=np.maximum(0,np.floor(p.min(1)-1).astype(int));x1,y1=np.minimum([W,H],np.ceil(p.max(1)+1).astype(int))
    if x1<=x0 or y1<=y0:return None
    m=m.copy();s=math.sqrt(abs(m[0,0]*m[1,1]-m[0,1]*m[1,0]))
    while s<.55 and min(im.shape[:2])>8:
        h2,w2=im.shape[0]//2,im.shape[1]//2;m[:,0]*=im.shape[1]/w2;m[:,1]*=im.shape[0]/h2;im=cv2.resize(im,(w2,h2),interpolation=3);s*=2
    m[:,2]-=[x0,y0];return cv2.warpAffine(im,m,(x1-x0,y1-y0),flags=inter),(slice(y0,y1),slice(x0,x1))
def stamp(F,mask,m,col,op=1.):
    r=warp(mask,m)
    if r is None:return
    a=(r[0]*op)[...,None];F[r[1]]=F[r[1]]*(1-a)+a*col
def paste(F,im,al,m,op=1.):
    r=warp(np.dstack([im*al[...,None],al]) if im.ndim==3 else np.dstack([im*al,al]),m)
    if r is None:return
    q,s=r;a=q[...,-1:]*op;F[s]=F[s]*(1-a)+q[...,:-1]*op
def disc(F,x,y,r,col,op=1.,soft=1.2):
    a=(cn((r-np.hypot(X_-x,Y_-y))/soft+.5,0,1)*op)[...,None];F*=1-a;F+=a*col
def persp(im,q,inter=cv2.INTER_LINEAR):
    "picture onto the four corners q (tl,tr,br,bl)"
    h,w=im.shape[:2];M=cv2.getPerspectiveTransform(A((0,0),(w,0),(w,h),(0,h)),np.array(q,f32));return cv2.warpPerspective(im,M,(W,H),flags=inter)
# ---------------------------------------------------------------- letters
FN=dict(a='fonts/Anton-Regular.ttf',r='fonts/NewRocker-Regular.ttf',u='fonts/UnifrakturCook-Bold.ttf',p='fonts/PirataOne-Regular.ttf',k='fonts/kaushan-script.ttf')
@lru_cache(None)
def T(txt,fn='r',size=600,worn=0):
    f=ImageFont.truetype(FN[fn],size);b=f.getbbox(txt);p=24;w,h=b[2]-b[0]+2*p,b[3]-b[1]+2*p;im=Image.new('L',(w,h));ImageDraw.Draw(im).text((p-b[0],p-b[1]),txt,font=f,fill=255);a=np.asarray(im).astype(f32)/255
    if worn:
        g=grit();o=(hash(txt)%300 if 0 else sum(map(ord,txt))*37%300);k=cv2.resize(g,(max(w,2000),max(h,1400)))[o%max(1,1400-h) if h<1400 else 0:,o:][:h,:w] if w+o<=2000 and h+200<=1400 else cv2.resize(g,(w,h));a=a*k
    return a,f.getlength(txt),b[3]-b[1],b
def put(F,txt,cx,cy,size,col,fn='r',ang=0.,op=1.,sx=1.,side=None,dep=0,out=None,shx=0.):
    "cy is the middle of a capital letter"
    a,l,h,b=T(txt,fn);s=size/600;cap=T('H',fn)[3];off=((b[1]+b[3])/2-(cap[1]+cap[3])/2)*s;c,n=math.cos(ang),math.sin(ang);x,y=cx-n*off,cy+c*off;M=lambda dx,dy:mat(x+dx,y+dy,s*sx,s,ang,a.shape[1],a.shape[0],shx)
    if out is not None:
        k=max(3,int(13/s*min(1,size/260)));e=T_out(txt,fn,k);stamp(F,e,mat(x,y,s*sx,s,ang,e.shape[1],e.shape[0],shx),out,op)
    if side is not None:
        for i in range(dep,0,-2):stamp(F,a,M(i*.75,i),side,op)
    stamp(F,a,M(0,0),col,op)
@lru_cache(None)
def T_out(txt,fn,k):
    a=T(txt,fn,300,0)[0];return G(cv2.dilate(np.pad(a,k+4),cv2.getStructuringElement(2,(2*k+1,2*k+1))),1.2)
def width(txt,size,fn='r'):return T(txt,fn)[1]*size/600
SMALL=set("WE ON WHILE FOR YOUR AT THE YOU HOW I'LL IN NOW BE WITH TO SO LET THEM IT'S AND WHEN BUT OF A ABOUT YOU'RE ME KNOW KEEP".split())
def tc(w):
    if w.count('.')>2:return w
    i=next((j for j,c in enumerate(w) if c.isalpha()),0);return w[:i+1]+w[i+1:].lower()
def line(F,t,ws,cx,cy,size,col=WHT,fn='r',gap=.20,ang=0.,wid=None,pop=.32,op=1.,**k):
    "ws: (time,word[,colour]); every word lands on the moment it is sung"
    ws=[w if len(w)>2 else (*w,col) for w in ws];size*=1.16;sm=[w[1] in SMALL and not(len(ws)==1 and size>400) for w in ws];tx=[(w[1][0]+w[1][1:].lower() if w[1][:2]=="I'" else w[1].lower()) if s else tc(w[1]) for w,s in zip(ws,sm)];fs=['k' if s else 'r' for s in sm];z_=[.74 if s else 1. for s in sm]
    L=[width(x,size*z,f) for x,z,f in zip(tx,z_,fs)];g=gap*size;tot=sum(L)+g*(len(ws)-1)
    if wid and tot>wid:q=wid/tot;size*=q;L=[l*q for l in L];g*=q;tot=wid
    x=-tot/2
    for w,l,s,f,q in zip(ws,L,tx,fs,z_):
        a=t-w[0]
        if a>=-.021:
            z=1+pop*math.exp(-max(a,0)*17);px=x+l/2;put(F,s,cx+px*math.cos(ang),cy+px*math.sin(ang)+(.06*size if f=='k' else 0),size*z*q,w[2],f,ang,op*(1 if a>.03 else .85),**{**k,**({'out':k['out'](w[2])} if callable(k.get('out')) else {})})
        x+=l+g
# ---------------------------------------------------------------- the clip
@lru_cache(3)
def raw(n):
    x=cv2.imread(f'h/u/{n}.jpg')
    return x if x is not None else cv2.resize(cv2.imread(f'h/{n[0]}/{int(n[1:5])+1:04d}.png'),(1920,1440),interpolation=2)
@lru_cache(34)
def ink(n,k=1.,fill=3500):
    "the men of the white studio: grey picture and matte; k: how far a dissolve has come"
    x=raw(n).astype(f32)/255
    if k<.995:x=cn(1-(1-x)/k,0,1)
    w=x.min(2);a=cn((.90-w)/.17,0,1);b=np.uint8(a<.5);N,lab,st,_=cv2.connectedComponentsWithStats(b,connectivity=4)
    sm=np.zeros(N,bool);sm[1:]=st[1:,4]<fill;h_=sm[lab]
    if h_.any():a=np.maximum(a,cv2.dilate(h_.astype(f32),np.ones((5,5))))
    a[:14]=0;a[-6:]=0;a[:,:26]=0;a[:,-20:]=0
    g=x@A(.10,.35,.55);d=g-G(g,2.);g=cn(g+.5*d,0,1);g=cn((g-.03)/.80,0,1)**.80;return (g*.94+.02).astype(f32),a.astype(f32)
@lru_cache(4)
def room(n):
    "red corridor: the walls get our red, the people are black and white; also the matte of the people"
    x=raw(n).astype(f32)/255;b,g,r=x[...,0],x[...,1],x[...,2];mx,mn=x.max(2),x.min(2);sat=(mx-mn)/(mx+.02);rd=cn((r-g-.10)/.22,0,1)*cn((r-.35)/.2,0,1)*cn((sat-.18)/.15,0,1);rd*=np.maximum(cn((r-.60)/.15,0,1),cn((b-g+.02)/.05,0,1));b_=np.uint8(rd>.5);N,lab,st,_=cv2.connectedComponentsWithStats(b_,connectivity=4);sm=st[:,4]<9000;sm[0]=False;rd=rd*(1-cv2.dilate(sm[lab].astype(f32),np.ones((11,11))));rd=G(rd,1.1)
    l=cn(.75*g+.25*b,0,1);w=RED*(.30+1.0*cn(l*1.5,0,.85))[...,None]+cn((l-.52)*1.25,0,.55)[...,None]*A(1,1,1.);q=x@A(.25,.45,.30);q=cn((q-.02)/.86,0,1)**.9;p=q[...,None]*A(.97,.99,1.)
    m=rd[...,None];return (w*m+p*(1-m)).astype(f32),(1-rd).astype(f32)
def tri(v):
    "black - red - white"
    v=v[...,None];lo=RED*cn(v/.52,0,1)**1.35;return (lo+(WHT*1.05-RED)*cn((v-.52)/.40,0,1)**1.2).astype(f32)
@lru_cache(4)
def fire(n):
    x=raw(n).astype(f32)/255;v=.30*x[...,2]+.62*x[...,1]+.08*x[...,0];return cn((v-.05)/.86,0,1).astype(f32)
@lru_cache(4)
def star(n):
    x=raw(n).astype(f32)/255;g=x@A(.15,.35,.50);return (cn((g-.04)/.80,0,1)**.92).astype(f32)
def fit(im,cx=960,cy=540,s=1.,ox=960,oy=720,ang=0.):
    "film picture (1920 x 1440): its point ox,oy lands on cx,cy"
    c,n=math.cos(ang)*s,math.sin(ang)*s;m=A((c,-n,cx-c*ox+n*oy),(n,c,cy-n*ox-c*oy));return cv2.warpAffine(im,m,(W,H),flags=cv2.INTER_LINEAR if s<1.02 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def man(F,g,a,cx,cy,s,ox=960,oy=720,ang=0.,op=1.,dots_=.6,lift=0.,flip=False):
    c,n=math.cos(ang)*s,math.sin(ang)*s
    if flip:g=g[:,::-1];a=a[:,::-1];ox=1920-ox
    m=np.array([[c,-n,cx-c*ox+n*oy],[n,c,cy-n*ox-c*oy]]);r=warp(np.dstack([g*a,a]),m)
    if r is None:return
    q,z=r;al=q[...,1:]*op;v=q[...,:1]*op
    if dots_:
        d=dots()[z][...,None];gg=v/np.maximum(al,.02);v=v+al*(d-.5)*.22*dots_*cn(1-np.abs(gg-.42)/.40,0,1)
    F[z]=F[z]*(1-al)+(v*(1-lift)+al*lift)*A(.97,.99,1.)
fi=lambda t,o=0:int(round((t+o-26.568)*FPS+1e-3))
f_=lambda i:f'f{i:04d}'
