"tools: one camera for everything, moving cut-outs, words, light"
import cv2,numpy as np,math,sys,os
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
cv2.setNumThreads(1);W,H,FPS=1920,1080,25;f32=np.float32;A=np.asarray
CUT=[1,39,94,128,183,241,319,369,434,526,563]
RED=A([.085,.045,.86],f32);DRED=A([.03,.015,.34],f32);WHT=A([.94,.955,.965],f32);BLK=A([.012,.010,.014],f32);GRN=A([.22,.62,.12],f32)
def cl(x):return min(1.,max(0.,x))
def ss(a,b,t):u=cl((t-a)/(b-a));return u*u*u*(u*(6*u-15)+10)
def eo(a,b,t):u=cl((t-a)/(b-a));return 1-(1-u)**4
def ei(a,b,t):return cl((t-a)/(b-a))**3
def mix(a,b,u):return a+(b-a)*u
def G(x,s):return cv2.GaussianBlur(x,(0,0),s)
def spring(q,f=3.0,d=7.):return 0. if q<=0 else 1-math.exp(-d*q)*math.cos(2*math.pi*f*q)
gy_,gx_=np.mgrid[0:H,0:W].astype(f32)
class Cam:                                                                     # screen = z*world + (x,y)
    z=1.;x=0.;y=0.
C=Cam()
def look(z=1.,wx=960.,wy=540.,sx=960.,sy=540.):C.z=z;C.x=sx-z*wx;C.y=sy-z*wy
def wx():return (gx_-C.x)/C.z
def wy():return (gy_-C.y)/C.z
def roi(M,w,h):
    p=M@A([[0,w,w,0],[0,0,h,h],[1,1,1,1.]]);x0,y0=np.maximum(0,np.floor(p.min(1)).astype(int)-1);x1,y1=np.minimum([W,H],np.ceil(p.max(1)).astype(int)+2);return x0,y0,x1,y1
def warp(im,M):
    "crop of the screen covered by the picture, or None"
    h,w=im.shape[:2];s=math.hypot(M[0,0],M[1,0]);M=A(M,float).copy()
    while s<.5 and min(h,w)>8:im=cv2.resize(im,(w//2,h//2),interpolation=cv2.INTER_AREA);M=M@np.diag([w/(w//2),h/(h//2),1.]);s*=2;h,w=im.shape[:2]
    x0,y0,x1,y1=roi(M,w,h)
    if x1<=x0 or y1<=y0:return None
    M=M.copy();M[:,2]-=[x0,y0];r=cv2.warpAffine(im,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR);return r,(slice(y0,y1),slice(x0,x1))
def mat(cx,cy,sx,sy,ang,w,h):
    "picture of w x h whose middle sits at the world point cx,cy"
    c,n=math.cos(ang),math.sin(ang);M=A([[c*sx,-n*sy,0],[n*sx,c*sy,0.]])*C.z;q=A([C.z*cx+C.x,C.z*cy+C.y]);M[:,2]=q-M[:,:2]@A([w/2,h/2]);return M
# ---------- moving footage
EDGE={434:[(585,440),(600,560),(630,690),(715,880)],438:[(505,470),(560,640),(612,760),(690,900)],442:[(545,465),(562,640),(606,760),(660,900)],446:[(560,480),(520,560),(625,760),(700,900)],448:[(560,480),(525,560),(640,760),(715,900)],450:[(560,480),(612,600),(700,760),(725,850)],456:[(560,455),(622,535),(705,640),(730,700)],460:[(600,455),(650,535),(715,640),(730,700)]}
def only(i,a):
    "only Eazy: nobody from the crowd behind him"
    a=np.clip((a.astype(f32)/255-.28)/.60,0,1);m=np.ones_like(a)
    if i<=460:
        k=sorted(EDGE);p=[A([np.interp(i,k,[EDGE[q][j][c] for q in k]) for c in(0,1)]) for j in range(4)];cv2.fillPoly(m,[np.int32(p+[A([800,p[-1][1]]),A([800,p[0][1]])])],0.)
    if 458<=i<=484:cv2.fillPoly(m,[np.int32([(0,490),(72,490),(62,640),(0,705)])],0.)
    return np.uint8(a*np.clip(G(m,5)*2-1,0,1)*255)
@lru_cache(6)
def tex(i):
    f=f'v11/hi/{i:04d}.jpg'
    x=cv2.imread(f) if os.path.exists(f) else cv2.resize(cv2.imread(f'v11/mg/{i:04d}.png'),(1440,2560),interpolation=cv2.INTER_CUBIC)
    a=cv2.imread(f'v11/al/{i:04d}.png',0)
    if 434<=i<=525:a=only(i,a)
    a=cv2.resize(a,(1440,2560),interpolation=cv2.INTER_CUBIC);return np.dstack([x,a])
def frno(k,t):
    "frame of shot k at song time t; past its ends the picture glides to rest instead of freezing"
    a,b=CUT[k],CUT[k+1]-1;u=(t-.06)*25+1
    if k==3:return float(np.interp(t,[5.9,6.38,6.56,6.561,7.1,7.6,8.1],[155,158,157,179,181,179.6,181]))      # the frames in which his face is clear, slowed down
    if k==1:b=88
    if k==2:a=98
    if k==6 and t>14.2:return float(np.interp(t,[14.2,14.85],[354.5,360]))
    if k==5:return float(np.interp(t,[10.8,11.3,12.1,12.95],[300,301.5,308.5,317.8]))        # him leaning back, slowed down
    if u<a+3:u=a+3*math.exp((u-a-3)/3.)
    if u>b-3:u=b-3*math.exp(-(u-b+3)/3.)
    return int(round(min(b,max(a,u))))
GR={0:(.03,.62,.80),1:(.035,.62,.78),2:(.04,.68,.86),3:(.02,.78,.70),4:(.055,.60,.80),5:(.07,.92,.95),6:(.06,.80,.86),7:(.05,.56,.86),8:(.09,.86,.98),9:(.05,.50,.86)}
def grade(x,k,rk=.25):
    lo,hi,g=GR[k];c=x.astype(f32)/255;l=c@A([.18,.50,.32],f32);l=np.clip((l-lo)/(hi-lo),0,1)**g;l=l*(1-.35)+.35*(l*l*(3-2*l));o=l[...,None]*A([.985,.985,1.],f32);o+=(rk*l*(1-l))[...,None]*A([-.10,-.12,.55],f32);return o
def shot(F,k,t,s,x0,y0,bg=0.,fl=0,fr=0,rk=.25,rim=.35,op=1.,shade=.35,redc=0.,fd=0,i=None,gain=1.,white=False,ghost=None,rimc=RED,bgl=0,bgr=0):
    "clip point (u,v) of 720x1280 lies at x0+s*u, y0+s*v. bg: how much of the real background stays"
    i=i or frno(k,t);T=texf(i);z=C.z*s/2;M=A([[z,0,C.z*x0+C.x],[0,z,C.z*y0+C.y]]);v0=max(0,int((-M[1,2])/z)-4);v1=min(2560,int((H-M[1,2])/z)+6)
    if v1<=v0:return
    M[1,2]+=v0*z;r=warp(T[v0:v1],M)
    if r is None:return
    r,S=r;a=r[...,3].astype(f32)/255;u=(gx_[S]-C.x-C.z*x0)/(C.z*s);v=(gy_[S]-C.y-C.z*y0)/(C.z*s);e=np.clip(np.minimum(u,720-u)*C.z*s+.5,0,1)
    if fl:e=e*np.clip(u/fl,0,1)**1.3
    if fr:e=e*np.clip((720-u)/fr,0,1)**1.3
    if fd:e=e*np.clip((fd-v)/140,0,1)
    if ghost is not None:
        l=grade(r[...,:3],k,0)[...,2:]*.8+.25;F[S]+=l*ghost*(a*e*op)[...,None];return a,S
    c=grade(r[...,:3],k,rk)*gain
    if redc:q=r[...,:3].astype(f32)/255;m=np.clip((np.maximum(q[...,0],q[...,1])-q[...,2]*1.15-.10)*4,0,1)[...,None]*redc;c=c*(1-m)+m*q[...,1:2]*A([.10,.06,1.25],f32)
    if rim:
        b=a if min(a.shape)<60 else cv2.resize(cv2.GaussianBlur(cv2.resize(a,None,fx=.25,fy=.25,interpolation=3),(0,0),max(1,3.2*C.z**.5)),(a.shape[1],a.shape[0]));c=c+(np.clip(1-b-.12,0,1)*a*rim)[...,None]*rimc*1.6
    if white:c=np.maximum(c,((1-a)[...,None]*WHT)) if False else c
    g_=bg*(np.clip(u/bgl,0,1)**1.5 if bgl else 1)*(np.clip((720-u)/bgr,0,1)**1.5 if bgr else 1);al=a+(1-a)*g_;al=al*e*op
    if shade and bg<.5:
        b=np.zeros((H//4,W//4),f32);y0_,x0_=S[0].start//4,S[1].start//4;q=cv2.resize(a*e,(a.shape[1]//4+1,a.shape[0]//4+1),interpolation=3);q=q[:H//4-y0_,:W//4-x0_];b[y0_:y0_+q.shape[0],x0_:x0_+q.shape[1]]=q;F*=(1-shade*op*cv2.resize(G(b,9),(W,H)))[...,None]
    F[S]=F[S]*(1-al[...,None])+c*al[...,None];return a,S
@lru_cache(8)
def between(i):
    "motion between frame i and i+1"
    q=[cv2.resize(tex(j)[...,:3],(360,640),interpolation=3) for j in(i,i+1)];g=[cv2.cvtColor(v,6) for v in q];D=cv2.DISOpticalFlow_create(2);return D.calc(g[0],g[1],None),D.calc(g[1],g[0],None)
@lru_cache(4)
def texf(f):
    "frame at a fractional position: both neighbours moved to the moment and mixed"
    i=int(f);u=f-i
    if u<.04:return tex(i)
    if u>.96:return tex(i+1)
    a,b=between(i);y,x=np.mgrid[0:2560,0:1440].astype(f32);A_=cv2.resize(a,(1440,2560))*4;B_=cv2.resize(b,(1440,2560))*4
    p=cv2.remap(tex(i),x-A_[...,0]*u,y-A_[...,1]*u,1,borderMode=1);q=cv2.remap(tex(i+1),x-B_[...,0]*(1-u),y-B_[...,1]*(1-u),1,borderMode=1);return cv2.addWeighted(p,1-u,q,u,0)
# ---------- photos
@lru_cache(None)
def photo(k):
    x=np.load('v11/ph.npz')[k];a=x[...,3].astype(f32)/255;c=x[...,:3].astype(f32)/255@A([.18,.50,.32],f32)
    if k in('cubeA','ezB'):a=np.ones_like(a)
    else:
        q=np.uint8(a>.4);q=cv2.morphologyEx(q,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(61,61)));n,l,st,_=cv2.connectedComponentsWithStats(1-q);h,w=q.shape
        for j in range(1,n):
            if st[j][0]>0 and st[j][0]+st[j][2]<w and st[j][1]+st[j][3]<h:q[l==j]=1
        a=np.maximum(a,cv2.erode(q,np.ones((9,9),np.uint8)).astype(f32));a=G(a,1.)
    v=c[a>.8];lo,hi=np.percentile(v,[1.5,99]);c=np.clip((c-lo)/(hi-lo),0,1)**.9;c=c*.6+.4*c*c*(3-2*c);c=np.clip(c+.25*(c-G(c,2)),0,1);rm=np.clip(1-G(a,14)-.1,0,1)*a
    o=np.dstack([c[...,None]*A([.985,.985,1.],f32),a]);o[...,:3]+=(c*(1-c)*.25)[...,None]*A([-.1,-.12,.55],f32)+rm[...,None]*RED*.5;o[...,:3]*=a[...,None];return o.astype(f32)
def pic(F,k,cx,cy,h,ang=0.,op=1.):
    x=photo(k);s=h/x.shape[0];r=warp(x,mat(cx,cy,s,s,ang,x.shape[1],x.shape[0]))
    if r:r,S=r;F[S]=F[S]*(1-r[...,3:]*op)+r[...,:3]*op
# ---------- words
ROCK='fonts/NewRocker-Regular.ttf';KAU='fonts/kaushan-script.ttf';rng=np.random.default_rng(3)
@lru_cache(None)
def word(txt,script=False,size=520):
    f=ImageFont.truetype(KAU if script else ROCK,size);b=f.getbbox(txt);P=30;w,h=b[2]-b[0]+2*P,b[3]-b[1]+2*P;m=Image.new('L',(w,h));ImageDraw.Draw(m).text((P-b[0],P-b[1]),txt,font=f,fill=255);m=A(m).astype(f32)/255
    n=G(np.random.default_rng(len(txt)).normal(size=(h//2+1,w//2+1)).astype(f32),1.1);n=cv2.resize(n,(w,h));sc=np.clip((n*2.2+1.55)*3,0,1);t=m*(.90+.10*sc);y=np.linspace(0,1,h,dtype=f32)[:,None];return dict(m=m,c=t,w=w,h=h,P=P)
def stamp(F,m,M,col,op=1.,cut=None):
    r=warp(m,M)
    if r is None:return
    r,S=r;r=r*op
    if cut is not None:r=r*cut[S]
    r=r[...,None];F[S]=F[S]*(1-r)+r*col
def write(F,txt,cx,cy,wid,t,t0,t1=99,col=WHT,script=False,ang=0.,depth=9,side=None,mode='slam',out=.14,op=1.,size=520,glow=.0,cut=None):
    "word centred at cx,cy (world), 'wid' wide. slam: lands on the beat; write: drawn from the left"
    if t<t0-.001 or t>t1+out:return
    q=t-t0;w=word(txt,script,size);s=wid/(w['w']-2*w['P']);o=op*(1-ss(t1,t1+out,t));rv=None
    if mode=='slam':z=1+.42*math.exp(-q*17)*math.cos(q*16);o*=cl(q/.05+.35)
    elif mode=='write':z=1.;rv=ss(-.02,.20,q)
    else:z=1.
    m=w['m'];c=w['c']
    if rv is not None and rv<1:x=np.linspace(0,1,w['w'],dtype=f32);k=np.clip((rv*1.15-x)/.15,0,1)[None];m=m*k;c=c*k
    side=side if side is not None else (DRED if col is not RED else BLK)
    dx,dy=.55*math.cos(ang)+0,1.
    if glow:F+=0
    n=max(1,int(depth/2.2*min(1.5,C.z)))
    for i in range(n,0,-1):d=depth*i/n;stamp(F,m,mat(cx+dx*d,cy+dy*d,s*z,s*z,ang,w['w'],w['h']),side*(1-.35*i/n),o,cut)
    M=mat(cx,cy,s*z,s*z,ang,w['w'],w['h']);stamp(F,c,M,col,o,cut);return M
def disc(cx,cy,r,soft=1.5):return np.clip((r*C.z-np.hypot(gx_-(C.z*cx+C.x),gy_-(C.z*cy+C.y)))/soft+.5,0,1)
def ring(cx,cy,r,w):return np.exp(-((np.hypot(gx_-(C.z*cx+C.x),gy_-(C.z*cy+C.y))/C.z-r)/w)**2)
def lay(F,col,m):F[:]=F*(1-m[...,None])+m[...,None]*col
def full(c):return np.broadcast_to(c,(H,W,3)).astype(f32).copy()
def wall(col,cx,cy,r,lo=.35):
    "painted wall lit by one lamp"
    d=((wx()-cx)**2+(wy()-cy)**2)/(r*r);return (lo+(1-lo)*np.exp(-d))[...,None]*col
@lru_cache(None)
def dots():return None
def halft(col,cx,cy,r0,r1,p=22):
    "printed dots that thin out from the middle"
    x,y=wx(),wy();u,v=(x+y)*.7071/p,(x-y)*.7071/p;d=np.hypot(u-np.round(u),v-np.round(v));k=np.clip((r1-np.hypot(x-cx,y-cy))/(r1-r0),0,1);return np.clip((k*.62-d)*p*C.z*.7+.5,0,1)
BT=A([0.488, 1.115, 1.788, 2.415, 3.065, 3.715, 4.365, 5.016, 5.642, 6.293, 6.943, 7.593, 8.22, 8.893, 9.543, 10.17, 10.797, 11.471, 12.098, 12.748, 13.375, 13.978, 14.675, 15.325, 15.952, 16.625, 17.252, 17.903, 18.553, 19.203, 19.83, 20.457, 21.13, 21.75, 22.37, 23.04, 23.66, 24.32, 24.95, 25.62, 26.24, 26.91])
def bt(t,k=8.):
    q=t-BT;q=q[(q>=0)&(q<1)];return float(np.exp(-q.min()*k)) if len(q) else 0.
def post(F,n,dark=1.):
    s=cv2.resize(F,(W//4,H//4),interpolation=3);b=np.clip(s-.70,0,None);b=G(b,5)*.35+G(b,24)*.40;F=F+cv2.resize(b,(W,H));vg=(1-.26*np.clip(((gx_/W-.5)**2*1.5+(gy_/H-.5)**2*1.9)*1.55,0,1)**1.3)[...,None];F=F*vg;F=np.where(F>.85,.85+(F-.85)/(1+np.maximum(F-.85,0)*3.2),F)
    q=np.random.default_rng(n%9).normal(size=(H//2,W//2)).astype(f32);F=F+cv2.resize(q,(W,H))[...,None]*.017;return np.uint8(np.clip(F,0,1)*255+.5)
