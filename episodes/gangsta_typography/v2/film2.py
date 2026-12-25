from por import portrait
from e3 import *
from scenes import tone,crisp,full,smoke,glowdisc,memo,boom,deck,court
import film as f1, sys, os, subprocess
BT=f1.BT;beat=f1.beat
P_=dict(red=((10,4,12),(26,16,170),(120,170,255)),gold=((8,14,26),(20,96,196),(150,225,255)),night=((26,8,10),(130,46,48),(225,200,190)),mag=((30,6,20),(120,30,150),(160,190,255)))
def pal(im,p,g=1.,k=1.):return np.clip(tone(im,*P_[p],g=g)*k,0,1).astype(np.float32)
png=lambda p:cv2.imread(p).astype(np.float32)/255
@memo
def clouds(p,k=.9,g=1.1):
    c=cv2.resize(png('v2/kb1.png'),(2700,1800),interpolation=cv2.INTER_CUBIC);c=np.clip((c-.12)*1.25,0,1);return full(pal(crisp(c,.6,6),p,g,k))
@memo
def crt(p,k=1.,g=1.):return full(pal(court(),p,g,k))
@memo
def palms(p):
    a=f1.silhouette().copy();a[...,:3]=np.array(P_[p][0],np.float32)/255*1.2;return a
@memo
def live(n,h,rc,p='red'):  # concert photo -> cut-out in scene light
    if not os.path.exists(f'ph/k{n}_a.png'):
        from isn import isnet
        i=cv2.imread(f'v2/kb{n}.png');m=np.clip((isnet(i)-.35)*2.2,0,1);cv2.imwrite(f'ph/k{n}_a.png',np.uint8(m*255));cv2.imwrite(f'v2/k{n}_n.png',i)
    return portrait(f'k{n}',h,rimc=rc,lo=(10,5,8),mid=(70,82,132),hi=(190,220,250))
@memo
def face(k,h,rc):return portrait(k,h,rimc=rc)
@memo
def crop(k,h,rc,box):  # extreme close-up of the same photo
    a=portrait(k,h,rimc=rc);x,y,w_,h_=[int(v*a.shape[0]) for v in box];b=a[y:y+h_,max(0,x):x+w_].copy()
    H1,W1=b.shape[:2];yy1=np.clip((H1-np.arange(H1))/(H1*.18),0,1)[:,None];b[...,3]*=yy1;return b
@memo
def car(p=None,h=900):
    r=png('v2/car_c.png');m=cv2.imread('v2/car_m.png',0).astype(np.float32)/255;y=np.where(m.max(1)>.5)[0];x=np.where(m.max(0)>.5)[0];r,m=r[y[0]:y[-1]+1,x[0]:x[-1]+1],m[y[0]:y[-1]+1,x[0]:x[-1]+1]
    s=1.6;r=cv2.resize(r,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC);m=cv2.resize(m,(r.shape[1],r.shape[0]));hs=cv2.cvtColor(r,cv2.COLOR_BGR2HSV);g=(hs[...,0]>70)&(hs[...,0]<165)&(hs[...,1]>.25)
    k=cv2.GaussianBlur(g.astype(np.float32),(0,0),2)[...,None];l=r.max(2,keepdims=True);cand=l*np.array([.34,.10,1.])*1.05+np.clip(l-.6,0,1)*.5   # green paint -> candy red to fit the palette
    r=r*(1-k)+cand*k;r=crisp(np.clip(r*np.array([1.0,.86,.92])*.86,0,1).astype(np.float32),.7);mm=np.clip((m-.5)*3+.5,0,1)
    r=rim(r,mm,np.array([255,120,210])/255,s=9,k=.9);return rgba(r.astype(np.float32),mm)
@memo
def grill():
    c=png('v2/lr0.png')[430:1230,0:1920];c=cv2.resize(c,None,fx=1.35,fy=1.35,interpolation=cv2.INTER_CUBIC);g=c.mean(2,keepdims=True);c=c*.35+g*.65*np.array([1.15,.9,1.05]);return full(crisp(np.clip(c*.95,0,1).astype(np.float32),.8))
@memo
def dk():
    d=crisp(deck(),.4);return full(np.clip(d*np.array([1.15,.74,.82])*.9,0,1).astype(np.float32))
@memo
def sign():
    g=cv2.imread('v2/ezsig.png',0).astype(np.float32)/255;H1,W1=g.shape;s=g[int(H1*.80):int(H1*.99),int(W1*.17):int(W1*.62)];s=cv2.resize(s,None,fx=2.4,fy=2.4,interpolation=cv2.INTER_CUBIC);a=np.clip((.72-s)*3.2,0,1);a=cv2.GaussianBlur(cv2.dilate(a,np.ones((3,3))),(0,0),1)
    y,x=a.shape;a=cv2.copyMakeBorder(a,60,60,60,60,cv2.BORDER_CONSTANT);gl=np.clip(a+cv2.GaussianBlur(a,(0,0),9)*.8+cv2.GaussianBlur(a,(0,0),28)*.8,0,1);return rgba((235,240,255),gl)
@memo
def sm(seed,p,d=1.):return smoke(1900,1000,seed,tuple(int(v*.75) for v in P_[p][2]),d)
@memo
def spr(t,s=190,c=(238,246,255)):
    a=spray(t,c,'sedg',s,3,4);g=cv2.GaussianBlur(a[...,3],(0,0),16);return over(rgba(c,g*.6),a)
@memo
def ray(p):
    h,w=1500,2400;y,x=np.mgrid[0:h,0:w].astype(np.float32);th=np.arctan2(y+300,x-w*.72);r=np.hypot(y+300,x-w*.72)
    a=(np.sin(th*23)+np.sin(th*37+1)+np.sin(th*61+2))/6+.35;a=np.clip(a,0,1)**2*np.clip(1-r/2300,0,1);return rgba(P_[p][2],a*.55)
class Sky(Q):
    "endless backdrop: plane at z with mirrored tiling, so whips never run out of world"
    def draw(s,F_,t,C):
        x,y,z=s.p;h,w=s.im.shape[:2];f=FOC*C[2]
        A=C[1]@np.array([[1,0,-W/2],[0,1,-H/2],[0,0,f]],np.float64);D=z-C[0][2]  # pixel -> ray in world
        m=s.sc*f/D;i=int(np.clip(math.floor(math.log2(1/m)+.35),0,len(s.mip)-1)) if m<1 else 0
        T_=s.mip[i];r=T_.shape[1]/w
        N=np.array([A[0]*D+A[2]*(C[0][0]-x),A[1]*D+A[2]*(C[0][1]-y),A[2]*s.sc]);N[0]+=N[2]*w/2;N[1]+=N[2]*h/2;N[:2]*=r
        F_[:]=cv2.warpPerspective(T_[...,:3],N,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT_101)
class Embers:
    "sparks travelling through the scene: constant depth cues, streak with camera motion"
    def __init__(s,p,n=110,seed=1,z0=-900,z1=900,up=170):
        r=np.random.default_rng(seed);s.P=np.stack([r.uniform(-1500,1500,n),r.uniform(-900,900,n),r.uniform(z0,z1,n)],1);s.v=np.stack([r.normal(40,70,n),-r.uniform(.4,1.6,n)*up,r.normal(-60,60,n)],1);s.r=r.uniform(1.2,4.2,n);s.c=np.array(P_[p][2],np.float32)/255;s.ph=r.uniform(0,9,n)
    def pr(s,t,C):
        p=s.P+s.v*t;p[:,1]=(p[:,1]+900)%1800-900;q=(p+[C[0][0]*.9,C[0][1]*.9,0]-C[0])@C[1];return q
    def draw(s,F_,t,C,C0=None):
        q=s.pr(t,C);o=np.zeros((H//2,W//2),np.float32)
        q0=s.pr(t-.02,C0) if C0 else q
        for a,b,r,ph in zip(q,q0,s.r,s.ph):
            if a[2]<150 or b[2]<150:continue
            A=a[:2]/a[2]*FOC/2+[W/4,H/4];B=b[:2]/b[2]*FOC/2+[W/4,H/4]
            if abs(A-B).max()>260 or not(0<A[0]<W/2 and 0<A[1]<H/2):continue
            cv2.line(o,tuple(int(v) for v in A),tuple(int(v) for v in B),float(.5+.5*math.sin(t*7+ph)),max(1,int(r*600/a[2])),cv2.LINE_AA)
        o=cv2.GaussianBlur(o,(0,0),1.2)+cv2.GaussianBlur(o,(0,0),9)*.9;F_+=cv2.resize(o,(W,H))[...,None]*s.c*1.1
RD,GD,BL,PK=(50,80,255),(70,190,255),(255,150,70),(255,110,220)
osc=lambda a,w,ph=0:lambda t:{'y':a*math.sin(t*w+ph),'rz':.12*a*math.sin(t*w*.8+ph)}
drift=lambda vx,vy=0:lambda t:{'x':vx*(t%30),'y':vy*(t%30)}
bump=lambda k,a=0:lambda t:{'k':1+k*beat(t),'y':-a*beat(t)}
def T(txt,xl,xr,yc,z=0,rz=-5,**k):
    "fit a word into screen span xl..xr (1920 space) at depth z"
    size=430;f=ImageFont.truetype(F['goth'],size);b=f.getbbox(txt);D=z+1330;sc=(xr-xl)*D/FOC/(b[2]-b[0]);return Letters(txt,'goth',size,((xl+xr)/2-960)*D/FOC,(yc-540)*D/FOC,z,sc,rz,**k)
@memo
def tree(p,right=False):
    a=palms(p);return (a[560:1920,2180:2880] if right else a[640:1920,220:860]).copy()
def fg(seed,p,x=0,t0=0.,v=90):  # out-of-focus smoke sweeping past the lens
    return Q(sm(seed,p),x,430,-560,1.0,op=.75,dof=16,anim=lambda t:{'x':v*(t-t0)})
def shots():
    L=[]
    def S(a,b,ls,**k):L.append((a,b,ls,{**dict(ke=11.,kx=15.),**k}))
    R=40
    # ---- ICE CUBE  (0 - 4.9)
    S(0,1.0,lambda:[Sky(clouds('red'),0,-60,1500,1.9),Q(ray('red'),0,0,1000,1.6,add=True,anim=osc(20,1)),Q(live(2,1500,RD),240,250,120,1.),Q(spr('I started this',210),-335,-230,-160,.80,(0,14,-7),t0=.26,anim=lambda t:{'k':.7+.3*back((t-.26)/.2)}),fg(3,'red',-600)],
      p0=(-160,-30,-1500),p1=(60,20,-1220),r0=(-3,0,-2),r1=(3,0,1),ent=(0,0,-900,0,0,-14),ext=(1700,0,0,30,0,0),em='red')
    S(1.0,2.35,lambda:[Sky(clouds('red',.8),300,-100,1500,2.),Q(sm(8,'red'),0,300,700,1.7,anim=drift(-60)),T('Gangsta',90,1190,440,330,-6,t0=1.04,step=.045,tex='rust',fly=1100),Q(live(11,1560,RD),430,320,0,.98),Q(tree('red'),-760,330,-380,.75,op=.96,dof=7),fg(5,'red',300,1,-140)],
      p0=(-140,30,-1560),p1=(150,-20,-1330),r0=(-6,0,2),r1=(6,0,-2),ent=(-1700,0,0,-30,0,0),ext=(0,-1300,0,0,26,8),em='red')
    S(2.35,3.72,lambda:[Sky(clouds('red',.75),0,0,1500,2.),Q(glowdisc(1500,1500,(40,60,255)),200,0,500,1.5,op=.8),Q(boom(),-560,170,420,.74,(0,24,-4),anim=bump(.05)),Q(face('cube',1250,RD),380,210,0,1.),Q(spr('and this is the',200),-300,-300,-150,.86,(0,16,-6),t0=2.7,anim=lambda t:{'k':.7+.3*back((t-2.7)/.2)}),fg(6,'red',-300,2,150)],
      p0=(130,20,-1530),p1=(-130,-10,-1300),r0=(7,0,-2),r1=(-5,0,2),ent=(0,1300,0,0,-26,8),ext=(0,0,1150,0,0,38),em='red')
    S(3.72,4.92,lambda:[Sky(clouds('red'),0,-40,1500,2.),Q(ray('red'),0,0,1000,1.6,add=True),T('Thanks',150,1080,300,300,-5,t0=3.8,step=.022,fly=1000),Q(live(10,1420,RD),540,300,40,1.),T('I get?',190,860,730,-60,-5,t0=4.06,step=.03,tex='rust'),fg(9,'red',200,3.7,-160)],
      p0=(-120,-20,-1480),p1=(130,10,-1240),r0=(-5,0,-3),r1=(5,0,2),ent=(0,0,-1100,0,0,-38),ext=(0,-900,500,0,24,0),em='red',melt=1)
    # ---- 2PAC  (4.92 - 9.45)
    S(4.92,6.42,lambda:[Sky(crt('gold'),0,-120,1400,1.7),Q(glowdisc(1700,1700,(90,190,255)),260,-60,900,1.4,add=True,op=.55),Q(palms('gold'),0,-120,900,1.35),T("It's on",170,1110,360,420,-5,t0=6.02,step=.03,tex='gold',pre=.5),Q(face('pac',1650,GD),380,560,0,1.),fg(12,'gold',-200,5,150)],
      p0=(-170,60,-1700),p1=(120,-20,-1330),r0=(-6,0,2),r1=(4,0,-1),ent=(0,900,-300,0,-24,0),ext=(0,0,1250,0,0,-26),em='gold')
    S(6.42,7.46,lambda:[Sky(clouds('gold',.95),0,0,1500,2.),Q(ray('gold'),0,0,1000,1.6,add=True),T('For life',80,1090,400,420,-5,t0=6.46,step=.028,tex='gold'),Q(crop('pac',3000,GD,(.02,.0,.62,.52)),450,170,0,.86),fg(14,'gold',300,6.3,-170)],
      p0=(150,0,-1500),p1=(-110,30,-1260),r0=(6,0,2),r1=(-5,0,-2),ent=(0,0,-1100,0,0,26),ext=(1700,0,0,32,0,6),em='gold')
    S(7.46,8.42,lambda:[Sky(crt('gold'),200,-160,1300,1.75),T('West Side',130,1790,430,620,-4,t0=7.5,step=.032,tex='rust',fly=1300),Q(palms('gold'),200,-160,520,1.3),Q(tree('gold',True),760,260,-380,.62,dof=7),fg(15,'gold',0,7.4,200)],
      p0=(-280,60,-1650),p1=(220,-40,-1400),r0=(-8,0,-2),r1=(7,0,2),ent=(-1700,0,0,-32,0,6),ext=(0,-1300,0,0,28,0),em='gold',imp=7.5)
    S(8.42,9.46,lambda:[Sky(clouds('gold',.8),0,-100,1500,2.),Q(glowdisc(1500,1500,(120,215,255)),-150,-120,800,1.2,add=True,op=.8),T('Tonight',90,1190,340,330,-5,t0=8.44,step=.03,tex='gold'),Q(face('pac',1560,GD),420,500,0,1.),Q(tree('gold'),-730,330,-330,.7,dof=6),fg(16,'gold',-300,8.4,190)],
      p0=(150,40,-1250),p1=(-90,-20,-1500),r0=(5,0,-2),r1=(-4,0,1),ent=(0,1300,0,0,-28,0),ext=(-1200,0,500,-26,0,0),em='gold',melt=1)
    # ---- EAZY-E  (9.46 - 22.3)
    S(9.46,10.62,lambda:[Sky(crt('night'),-100,-120,1400,1.75),Q(glowdisc(1500,1500,(255,150,110)),250,-100,900,1.3,add=True,op=.5),T('Oh yeah',90,1160,340,360,-5,t0=9.95,step=.035,pre=.5),Q(face('ezb',1750,BL),420,400,0,1.),Q(tree('night'),-760,340,-350,.7,dof=7),fg(20,'night',200,9.4,-170)],
      p0=(-150,30,-1650),p1=(130,-10,-1340),r0=(-6,0,2),r1=(5,0,-2),ent=(1200,0,0,26,0,0),ext=(0,0,900,0,0,-30),em='night')
    S(10.62,12.2,lambda:[Sky(clouds('night',.7),0,0,1500,2.),Q(ray('mag'),0,0,900,1.5,add=True),Q(boom(),0,120,200,1.02,anim=lambda t:{'k':1+.03*beat(t),'rz':1.2*math.sin(t*4.8)*beat(t)}),T("Let's take",130,1300,240,-40,-6,t0=10.66,step=.022,t1=12.0),T('a trip',930,1780,760,-200,-6,t0=11.36,step=.03,tex='rust',t1=11.98),fg(22,'mag',-200,10.6,140)],
      p0=(130,0,-1520),p1=(0,40,-1330),r0=(6,0,-2),r1=(0,0,0),ent=(0,0,-1000,0,0,30),ext=(0,200,1290,0,0,26),em='night',kx=6.5)
    S(12.2,13.12,lambda:[Sky(dk(),210*1.1,5,300,1.1),Q(f1.label(),0,0,298,1.1,anim=lambda t:{'rz':t*230}),T('Sit back',220,1620,330,-60,-5,t0=12.33,step=.026,tex='gold',fly=900),fg(24,'mag',100,12,200)],
      p0=(-40,0,-1250),p1=(120,40,-1420),r0=(-5,8,-6),r1=(6,-4,5),ent=(0,0,1150,0,0,-90),ext=(1700,0,0,30,0,0),em='mag')
    S(13.12,14.36,lambda:[Sky(clouds('mag',.6),0,0,1500,2.),Q(sm(31,'mag'),100,100,500,1.9,anim=drift(-70,-10)),T('Light',100,1130,420,330,-5,t0=13.16,step=.035,tex='rust'),Q(face('eazy',1500,PK),330,330,0,1.),Q(sm(32,'mag'),200,300,-260,1.1,op=.7,dof=5,anim=drift(110,-15)),fg(33,'mag',-600,13,220)],
      p0=(-170,20,-1500),p1=(130,-20,-1240),r0=(-6,0,3),r1=(5,0,-2),ent=(-1700,0,0,-30,0,0),ext=(0,1200,0,0,-24,-24),em='mag')
    S(14.36,15.28,lambda:[Sky(crt('mag',.9),0,-100,1400,1.75),T("Don't",120,1040,320,120,-7,t0=14.4,step=.02),T('slip',240,1040,740,40,-7,t0=14.72,step=.03,tex='rust',fly=1200),Q(face('ezb',2100,PK),420,560,60,1.),fg(35,'mag',300,14,-220)],
      p0=(140,30,-1500),p1=(-130,-10,-1300),r0=(5,0,16),r1=(-5,0,-8),ent=(0,-1200,0,0,24,24),ext=(0,0,1100,0,0,-60),em='mag')
    S(15.28,16.32,lambda:[Sky(dk(),-300,80,700,1.6),Q(f1.label(),-300-210*1.6,72,696,1.6,anim=lambda t:{'rz':t*260}),T('Funky',200,1060,280,0,-5,t0=15.3,step=.025,tex='gold'),T('dope track',190,1200,720,-60,-5,t0=15.7,step=.028),Q(face('eazy',1400,BL),520,300,-80,.95),fg(37,'night',-400,15,230)],
      p0=(-150,20,-1550),p1=(120,-10,-1290),r0=(-6,0,-3),r1=(5,0,3),ent=(0,0,-1000,0,0,60),ext=(0,0,820,0,0,0),em='gold')
    S(16.32,17.02,lambda:[Sky(crt('night'),0,-120,1500,1.9),Q(glowdisc(1700,1700,(255,140,120)),0,0,900,1.3,add=True,op=.6),Q(face('ezb',1900,BL),0,420,0,1.),T('Jump back',120,1800,800,-220,-4,t0=16.3,step=.016,fly=1500),Q(tree('night',True),800,240,-350,.62,dof=7)],
      p0=(0,60,-1500),p1=(60,-10,-1720),r0=(0,0,3),r1=(4,0,-2),ent=(0,0,1300,0,0,12),ext=(1700,0,0,30,0,0),em='night',imp=16.33,neg=16.33)
    S(17.02,18.86,lambda:[Sky(clouds('mag',.75),0,0,1500,2.),Q(ray('mag'),0,0,1000,1.6,add=True),T('Strapped',160,1180,330,330,-5,t0=17.05,step=.03,tex='gold'),Q(crop('ezb',3600,PK,(.10,.02,.40,.42)),470,200,0,.96),Q(sign(),-360,230,-200,.72,(0,14,-8),t0=17.7,anim=lambda t:{'k':.6+.4*back((t-17.7)/.25)}),fg(41,'mag',-500,17,190)],
      p0=(-240,30,-1560),p1=(210,-20,-1230),r0=(-8,0,2),r1=(7,0,-2),ent=(-1700,0,0,-30,0,0),ext=(-1700,0,200,-32,0,0),em='mag')
    S(18.86,20.36,lambda:[Sky(crt('mag',1.05),0,-230,1500,1.9),T("'78 'Lac",200,1720,300,480,-3,t0=19.1,step=.045,tex='gold'),Q(palms('mag'),0,-230,1000,1.45),Q(glowdisc(2600,520,(20,4,14)),0,560,60,1.2,op=1.),Q(car(),0,290,40,.70,anim=lambda t:{'x':-900*math.exp(-5*(t-18.86))+70*(t-18.86),'y':-46*abs(math.sin((t-18.9)*math.pi/.65)),'rz':-3.2*math.sin((t-18.9)*math.pi/.65)}),fg(43,'mag',300,18.8,-260)],
      p0=(150,40,-1500),p1=(-120,60,-1220),r0=(7,0,-1),r1=(-6,0,2),ent=(1500,0,0,30,0,0),ext=(300,120,1000,0,0,10),em='mag')
    S(20.36,21.12,lambda:[Sky(grill(),0,60,300,.96),T('Clean',200,1720,500,-120,-5,t0=20.5,step=.03,fly=900),Q(ray('mag'),0,0,200,1.,add=True,op=.6),fg(44,'mag',0,20.3,260)],
      p0=(-330,20,-1150),p1=(330,10,-1190),r0=(-10,0,-3),r1=(9,0,3),ent=(-200,0,-800,0,0,-10),ext=(0,-1300,0,0,26,0),em='night')
    S(21.12,22.6,lambda:[Sky(crt('mag',1.05),0,-200,1500,1.95),Q(palms('mag'),0,-200,1000,1.45),T('Gangsta',190,1230,280,420,-4,t0=21.14,step=.026,tex='gold'),Q(car(),-420,250,240,.66,anim=lambda t:{'rz':-7*eio((t-21.5)/.35),'y':-40*eio((t-21.5)/.35)}),T('Lean',130,1010,740,-80,-9,t0=21.62,step=.035,fly=1200),Q(face('ezb',1720,PK),500,410,-60,1.),fg(46,'mag',-400,21,200)],
      p0=(140,30,-1560),p1=(-40,0,-1270),r0=(6,0,2),r1=(-3,0,-9),ent=(0,1300,0,0,-26,0),ext=(0,0,900,0,0,-20),em='mag')
    return L
SH=shots();_L={}
def shot(i):
    if i not in _L:
        for k in [k for k in _L if k<i-1]:del _L[k]
        a,b,ls,k=SH[i];k=dict(k);em=k.pop('em');X={q:k.pop(q,None) for q in('melt','imp','neg')};s=Shot(a,b,ls(),**k);s.em=Embers(em,seed=i+1);s.X=X;_L[i]=s
    return _L[i]
idx=lambda t:max(i for i in range(len(SH)) if t>=SH[i][0]-1e-6)
END=22.34
def raw(i,t):
    s=shot(i);C=s.cam(t,beat(t));F_=np.zeros((H,W,3),np.float32)
    for l in s.ls:l.draw(F_,t,C)
    s.em.draw(F_,t,C,s.cam(t-.02,beat(t-.02)));return F_
def frame(n):
    t=n/FPS
    if t>=END:return np.zeros((H,W,3),np.uint8)
    i=idx(t);s=shot(i);b=SH[i][1]
    # screen-space speed of a point at the focal plane decides the shutter samples
    def pj(q):
        C=s.cam(q);p=(np.array([[0,0,0],[500,250,0],[-500,-250,0]])-C[0])@C[1];return p[:,:2]/np.maximum(p[:,2:],200)*FOC
    A,B=pj(t),pj(min(t+.7/FPS,b));d=B-A;sp=np.linalg.norm(d,axis=1).max();N=1 if sp<9 else 3 if sp<45 else 6 if sp<140 else 9
    F_=sum(raw(i,min(t+.7*j/N/FPS,b-1e-4)) for j in range(N))/N
    if N>1:
        v=d.mean(0);F_=dirblur(F_,min(120,np.hypot(*v)/N*1.7),math.degrees(math.atan2(v[1],v[0])))
    hit=0.
    ds=t-s.a;de=b-t
    if s.X['melt'] and de<.17:F_=melt(F_,(1-de/.17)**1.2*.9)
    if ds<.13 and i:F_=F_*(1+.3*math.exp(-ds*26))+math.exp(-ds*24)*.14*np.array(P_[SH[i][3]['em']][2],np.float32)/255;hit=max(hit,1-ds/.13)
    if s.X['imp']:
        q=t-s.X['imp']
        if 0<=q<.3:hit=max(hit,1-q/.3)
    if s.X['neg'] and 0<=t-s.X['neg']<.04:F_=(1-F_.mean(2,keepdims=True))*np.array([1.,.95,.95],np.float32)
    hit=max(hit,.35*beat(t));F_=np.clip((F_-.012)*1.06,0,None)
    if END-t<.12:F_=F_*cl((END-t)/.12)
    return post(F_.astype(np.float32),n,t,hit)
if __name__=='__main__':
    if sys.argv[1]=='still':
        for t in map(float,sys.argv[2:]):cv2.imwrite(f'fr2/{t:05.2f}.jpg',frame(int(round(t*FPS))),[1,92])
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]);p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1920x1080 -r 30 -i - -c:v libx264 -preset fast -crf 14 -pix_fmt yuv420p fr2/p{a:04d}.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(a,b):p.stdin.write(frame(n).tobytes())
        p.stdin.close();p.wait()
