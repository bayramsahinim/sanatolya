from film2 import *
import film2 as f2
from txt5 import T4
P_.update(neu=((10,10,12),(120,120,120),(215,225,235)),amb=((8,12,20),(30,110,190),(150,215,255)),cyan=((20,14,8),(150,120,50),(255,235,190)),grn=((8,14,8),(50,120,50),(180,245,200)))
E_=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
@memo
def pic(n,w=2200,con=1.12,sat=1.15,gain=1.,tint=None,blur=0,crop=None):
    "real photo, real colours: only contrast, saturation and a light tint"
    p=n if '/' in n else f'v3/p/{n}.jpg';i=cv2.imread(p).astype(np.float32)/255
    if crop:h,w0=i.shape[:2];x0,y0,x1,y1=crop;i=i[int(y0*h):int(y1*h),int(x0*w0):int(x1*w0)]
    s=w/i.shape[1];i=cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC if s>1 else cv2.INTER_AREA)
    if s>1.15:
        i=np.clip(i+.45*(i-cv2.GaussianBlur(i,(0,0),2.2*s**.5)),0,1)
    l=i.mean(2,keepdims=True);i=l+(i-l)*sat;i=(i-.45)*con+.45
    if tint:i=i*.8+.2*np.clip(l,0,1)*np.array(tint,np.float32)/255*2
    i=np.clip(i*gain,0,1)
    if blur:i=cv2.GaussianBlur(i,(0,0),blur)
    return full(i.astype(np.float32))
def BG(n,z=700,fx=.5,fy=.5,cover=1.18,**k):
    "photo as the whole world of the shot; (fx,fy) = photo point placed at screen centre"
    a=pic(n,**k);h,w=a.shape[:2];D=z+1330;sc=max(W*D/FOC/w,H*D/FOC/h)*cover
    return Sky(a,(.5-fx)*w*sc,(.5-fy)*h*sc,z,sc)
@memo
def obj(n,h,rc=None,poly=None,crop=None,con=1.12,sat=1.15,gain=1.,thr=.45,big=True):
    "object cut-out of the same photo, keeps its colours"
    a=pic(n,w=1500,con=con,sat=sat,gain=gain,crop=crop);im=a[...,:3];f=f'v3/p/{n}_{0 if crop is None else abs(hash(crop))%997}_m.png'.replace('/v3/p/','/')
    H0,W0=im.shape[:2]
    if poly:
        m=np.zeros((H0,W0),np.uint8);cv2.fillPoly(m,[np.int32(np.array(poly)*[W0,H0])],255);m=cv2.GaussianBlur(m,(0,0),2).astype(np.float32)/255
    else:
        from isn import isnet
        q=isnet(np.uint8(im*255));m=np.clip((q-thr)*4+.5,0,1).astype(np.float32)
        if big:
            c,l,s,_=cv2.connectedComponentsWithStats(np.uint8(m>.5));m=m*(cv2.dilate(np.uint8(l==1+s[1:,4].argmax()),E_(7)))
    y=np.where(m.max(1)>.4)[0];x=np.where(m.max(0)>.4)[0];im,m=im[y[0]:y[-1]+1,x[0]:x[-1]+1],m[y[0]:y[-1]+1,x[0]:x[-1]+1]
    s=h/im.shape[0];im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC);m=cv2.resize(m,(im.shape[1],im.shape[0]))
    im=np.clip(im+.4*(im-cv2.GaussianBlur(im,(0,0),2)),0,1)
    if rc:im=rim(im.astype(np.float32),m,np.array(rc)/255,s=9,k=1.)
    P=70;im=cv2.copyMakeBorder(im,P,P,P,P,cv2.BORDER_REPLICATE);m=cv2.copyMakeBorder(m,P,P,P,P,cv2.BORDER_CONSTANT)
    sh=cv2.GaussianBlur(cv2.warpAffine(m,np.float32([[1,0,18],[0,1,24]]),(m.shape[1],m.shape[0])),(0,0),18)*.6
    return over(rgba((4,4,6),sh),rgba(im.astype(np.float32),m))
@memo
def man(src,h,rc,crop=None,lift=1.,bw=False,fade=.12,thr=.4,cut=None):
    "artist cut-out in the photo's own colours, with rim light of the scene"
    i=cv2.imread(src)
    if crop:h0,w0=i.shape[:2];i=i[int(crop[1]*h0):int(crop[3]*h0),int(crop[0]*w0):int(crop[2]*w0)]
    if i.shape[0]<1200:
        s=1200/i.shape[0];i=cv2.resize(cv2.bilateralFilter(i,5,14,3),None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
    from isn import isnet
    m=np.clip((isnet(i)-thr)*3.5+.5,0,1).astype(np.float32);c,l,st,_=cv2.connectedComponentsWithStats(np.uint8(m>.5));m*=cv2.dilate(np.uint8(l==1+st[1:,4].argmax()),E_(7))
    im=i.astype(np.float32)/255;v=im.mean(2)[m>.8];a,b=np.percentile(v,[1,99]);im=np.clip((im-a)/(b-a),0,1)**(1/lift)
    l=im.mean(2,keepdims=True);im=np.clip(l+(im-l)*(1-float(bw))*1.05,0,1);im=np.clip(im+.35*(im-cv2.GaussianBlur(im,(0,0),2)),0,1)
    if fade:
        y=np.where(m.max(1)>.5)[0].max();m=m*np.clip((y-np.arange(m.shape[0]))/(m.shape[0]*fade),0,1)[:,None].astype(np.float32)
    s=h/im.shape[0];q=cv2.INTER_CUBIC if s>1 else cv2.INTER_AREA;im=cv2.resize(im,None,fx=s,fy=s,interpolation=q);m=cv2.resize(m,(im.shape[1],im.shape[0]),interpolation=q);m=np.clip(m,0,1)
    im=rim(im.astype(np.float32),m,np.array(rc)/255,s=10,k=1.1);P=80;im=cv2.copyMakeBorder(im,P,P,P,P,cv2.BORDER_REPLICATE);m=cv2.copyMakeBorder(m,P,P,P,P,cv2.BORDER_CONSTANT)
    g=cv2.GaussianBlur(m,(0,0),24)*.5;return over(rgba(tuple(int(v*.9) for v in rc),g*(1-m)),rgba(im.astype(np.float32),m))
@memo
def shade(side='l',a=.75):
    "soft dark area under the lettering so it always reads"
    y,x=np.mgrid[0:540,0:960].astype(np.float32);u={'l':x/960,'r':1-x/960,'t':y/540,'b':1-y/540}[side];m=np.clip(1-u/.75,0,1)**1.2*a;return rgba((4,4,6),cv2.resize(m,(1920,1080)))
class Scr:
    "screen-fixed layer"
    def __init__(s,a):s.a=a[...,3:];s.c=a[...,:3]
    def draw(s,F_,t,C):F_*=1-s.a;F_+=s.c*s.a
def bob(a=14,w=5,k0=0,t0=0,r=2.):
    def f(t):
        d={'y':a*math.sin(t*w),'rz':r*math.sin(t*w*.7)}
        if t0:d['k']=.55+.45*back((t-t0)/.22) if t>t0 else 0.55;d['o']=cl((t-t0+.04)/.06)
        return d
    return f
WL,WR,WU,WD=dict(ent=(-1700,0,0,-30,0,0)),dict(ent=(1700,0,0,30,0,0)),dict(ent=(0,-1300,0,0,26,0)),dict(ent=(0,1300,0,0,-26,0))
ZI=dict(ent=(0,0,-1000,0,0,-26));ZO=dict(ent=(0,0,900,0,0,22))
XL,XR,XU,XD=dict(ext=(1700,0,0,30,0,0)),dict(ext=(-1700,0,0,-30,0,0)),dict(ext=(0,1300,0,0,-26,0)),dict(ext=(0,-1300,0,0,26,0))
ZX=dict(ext=(0,0,1050,0,0,24));ZY=dict(ext=(0,0,-700,0,0,-20))
def shots3():
    L=[]
    def S(a,b,ls,em='neu',c=1,**k):
        d=dict(ke=16.,kx=24.,p0=(-110*c,18,-1470),p1=(110*c,-12,-1260),r0=(-4.5*c,0,-1.5*c),r1=(4.5*c,0,1.5*c),em=em);d.update(k);L.append((a,b,ls,d))
    # ICE CUBE
    S(0,.98,lambda:[BG('start_13',fx=.42,cover=1.12,gain=1.15,con=1.05),Scr(shade('b',.6)),T4('i started',240,960,700,-40,-7,'script',260,t0=.26,step=.012,tex='tail'),T4('This',760,1500,860,-60,-5,'gold',330,t0=.50,step=.02,tex='silver')],em='amb',**{**ZI,**XL},r0=(-6,0,-14),r1=(3,0,4))
    S(.98,1.86,lambda:[BG('low_10',gain=.62,blur=3,fx=.5),Q(man('v2/kb11.png',1500,(60,80,255)),450,330,0,.98),Scr(shade('l',.45)),T4('Gangsta',130,1230,520,-20,-5,'rock',470,t0=1.02,step=.024,tex='ivory')],em='red',c=-1,**{**WL,**XU})
    S(1.86,3.6,lambda:[BG('funky_70',gain=.8,blur=2),Q(man('v3/p/cube_44.jpg',1380,(70,150,255),lift=1.05),430,260,0,1.),Scr(shade('l',.5)),T4('and this',250,930,380,-40,-7,'script',270,t0=2.62,step=.015,tex='flame'),T4('Is The',270,1040,690,-60,-5,'gold',340,t0=2.90,step=.02,tex='gold')],em='amb',**{**WD,**ZX})
    S(3.6,4.5,lambda:[BG('v2/kb10.png',gain=.42,blur=16,cover=1.5,tint=(200,60,60)),Q(man('v2/kb10.png',1420,(255,120,110)),470,300,0,1.),T4('Thanks',140,1130,360,-20,-5,'rock',400,t0=3.72,step=.016,tex='silver'),T4('i get?',330,1040,760,-60,-7,'script',330,t0=4.03,step=.018,tex='tail')],em='night',c=-1,**{**ZI,**XL})
    S(4.5,5.04,lambda:[BG('hello_54',cover=1.06,fy=.38,fx=.42,gain=1.05),Scr(shade('r',.8)),T4('Hello',880,1800,560,-60,-6,'gold',430,t0=4.52,step=.02,tex='gold')],em='amb',**{**WL,**ZX})
    # 2PAC
    S(5.04,5.98,lambda:[BG('know_3',gain=.4,blur=14,cover=1.4,tint=(40,120,255)),Q(face('pac',1450,(70,150,255)),560,330,120,1.),Q(obj('know_3',800,(90,170,255)),-330,190,-60,1.,(0,0,0),anim=lambda t:{'k':1+.10*abs(math.sin(t*16)),'rz':-6+3*math.sin(t*22)}),T4("let 'em",150,760,190,-60,-7,'script',240,t0=5.12,step=.02,tex='neon'),T4('Know',560,1290,400,-90,-5,'gold',340,t0=5.45,step=.03,tex='silver')],em='amb',c=-1,**{**ZI,**XR})
    S(5.98,6.44,lambda:[BG('on_27',cover=1.0,fy=.36,gain=1.1),Scr(shade('b',.7)),T4("it's on",380,1540,800,-40,-7,'script',430,t0=5.99,step=.012,tex='tail')],em='mag',**{**WR,**ZX})
    S(6.44,7.3,lambda:[BG('life_18',gain=.95,cover=1.12,sat=.8,tint=(150,110,60)),Scr(shade('b',.55)),T4('for',330,760,330,-60,-7,'script',290,t0=6.47,step=.02,tex='ice'),T4('LIFE',560,1500,640,-40,-3,'block',520,t0=6.62,step=.03,tex='steel')],em='cyan',c=-1,**{**ZI,**XD})
    S(7.3,8.1,lambda:[BG('west_35',cover=1.08,fy=.60,fx=.62,sat=1.25,tint=(60,150,255)),T4('West Side',330,1640,290,-20,-4,'gold',440,t0=7.52,step=.018,tex='gold')],em='amb',p0=(-220,40,-1560),p1=(200,-30,-1250),**{**WU,**ZX})
    S(8.1,8.42,lambda:[BG('fwy_7',cover=1.1,gain=1.25),T4('Ride',500,1420,560,0,-5,'rock',560,t0=8.1,step=.01,tex='silver')],em='red',p0=(0,0,-1600),p1=(0,40,-1000),**{**ZI,**ZX})
    S(8.42,9.5,lambda:[BG('v3/p/night_4.jpg',crop=(.12,.0,1,.72),cover=1.12,gain=1.2,sat=1.3,blur=1.5),Q(man('v3/p/pac_16.jpg',1060,(255,170,90),lift=.72,bw=.42,fade=.08),520,60,0,1.),Scr(shade('l',.4)),T4('Tonight',140,1210,540,-20,-5,'rock',470,t0=8.44,step=.024,tex='gold')],em='cyan',c=-1,**{**ZI,**XL})
    # EAZY-E
    S(9.5,10.56,lambda:[BG('ez_11',cover=1.0,fy=.30,gain=.52,sat=1.15),Q(face('ezb',1750,(60,190,255)),470,400,0,1.),T4('oh',170,560,640,-60,-7,'script',300,t0=9.90,step=.03,tex='neon'),T4('Yeah',330,1130,850,-60,-5,'rock',360,t0=10.0,step=.03,tex='blood')],em='gold',**{**WL,**ZX})
    S(10.56,12.12,lambda:[BG('trip_1',cover=1.15,fy=.55,sat=1.3),Scr(shade('t',.35)),T4("let's take",280,1180,330,-60,-6,'script',290,t0=10.62,step=.02,tex='neon'),T4('A Trip',740,1640,640,-60,-4,'gold',430,t0=11.3,step=.025,tex='amber')],em='amb',p0=(-60,260,-1500),p1=(60,-160,-900),r0=(0,-9,-3),r1=(0,6,3),**{**ZI,**XU})
    S(12.12,13.06,lambda:[BG('sit_12',gain=.6,blur=10,cover=1.3),Q(obj('sit_12',820,(120,190,255)),430,210,0,1.,anim=bob(8,4,r=3)),T4('just',170,620,240,-20,-7,'script',290,t0=12.16,step=.014,tex='neon'),T4('Sit Back',140,1150,570,-20,-4,'gold',430,t0=12.32,step=.02,tex='ivory')],em='amb',c=-1,**{**WD,**XL})
    S(13.06,14.36,lambda:[BG('light_19',cover=1.1,fx=.42,sat=1.2,gain=1.05),Scr(shade('b',.5)),T4('Light',440,1520,700,-60,-4,'rock',480,t0=13.1,step=.035,tex='ivory')],em='red',p0=(-200,-60,-1500),p1=(-60,-60,-1100),**{**WL,**XR})
    S(14.36,15.28,lambda:[BG('slip_8',gain=.62,blur=9,cover=1.3),Q(obj('slip_8',980,(90,240,255)),520,40,0,1.,anim=lambda t:{'rz':-26*max(0,1-math.exp(-7*(t-14.72)))*math.cos(9*(t-14.72)) if t>14.72 else 0,'x':90*cl((t-14.72)/.3)}),T4("don't",170,840,300,-20,-8,'script',330,t0=14.38,step=.016,tex='neon'),T4('Slip',190,1050,700,0,-11,'gold',500,t0=14.72,step=.035,fly=1200,tex='silver')],em='gold',**{**WR,**dict(ext=(0,0,800,0,0,50))})
    S(15.28,16.32,lambda:[BG('funky_35',cover=1.15,sat=1.2,gain=1.05),Scr(shade('t',.45)),T4('funky',150,950,250,-30,-8,'warm',360,t0=15.3,step=.022,tex='flame'),T4('Dope Track',430,1700,830,-60,-4,'rock',360,t0=15.68,step=.02,tex='ivory')],em='red',c=-1,r0=(5,0,-9),r1=(-4,0,6),ent=(0,0,800,0,0,-50),ext=(0,0,1050,0,0,24))
    S(16.32,16.96,lambda:[BG('jump_8',gain=.5,blur=14,cover=1.5,tint=(60,60,255)),T4('Jump',130,960,330,60,-6,'rock',420,t0=16.33,step=.016,tex='silver'),Q(obj('jump_8',900,(90,120,255),big=True),380,40,0,1.,anim=lambda t:{'y':-260*math.sin(cl((t-16.3)/.66)*math.pi),'rz':-150*cl((t-16.3)/.66)+60,'k':1.}),T4('back',230,960,760,-60,-9,'warm',360,t0=16.56,step=.016,tex='tail')],em='red',imp=16.33,neg=16.33,**{**ZO,**XR})
    S(16.96,17.88,lambda:[BG('strap_1',gain=.42,blur=14,cover=1.6,tint=(40,90,170)),Q(obj('strap_1',980,(120,180,255)),560,20,0,1.,anim=bob(10,6,t0=17.0,r=5)),T4('Strapped',110,1320,540,0,-5,'rock',460,t0=16.98,step=.022,tex='brass')],em='amb',c=-1,**{**WR,**XD})
    S(17.88,19.05,lambda:[BG('sack_10',gain=.45,blur=16,cover=1.6,tint=(40,110,200)),Q(obj('sack_10',1000,(120,200,255)),540,30,0,1.,anim=lambda t:{'k':.8+.32*back((t-18.2)/.3) if t>18.2 else .8,'rz':4*math.sin(t*4)}),T4('fat',270,760,280,0,-8,'warm',360,t0=17.92,step=.03,tex='neon'),T4('SACK',260,1040,700,0,-4,'block',470,t0=18.25,step=.04,tex='ivory')],em='gold',**{**WU,**XL})
    S(19.05,20.5,lambda:[BG('lac_9',cover=1.1,fy=.52,sat=1.25,gain=1.05),Scr(shade('t',.5)),T4("'78 'Lac",330,1590,285,-40,-2,'rock',330,t0=19.12,step=.045,tex='gold')],em='gold',c=-1,p0=(160,60,-1560),p1=(-140,20,-1130),r0=(5,0,-3),r1=(-5,0,5),**{**WL,**ZX})
    S(20.5,21.08,lambda:[BG('v2/lr0.png',cover=1.12,fy=.55,con=1.25,sat=.7,gain=.95,crop=(0,.33,1,1)),T4('Clean',360,1560,560,-40,-5,'gold',500,t0=20.52,step=.022,tex='silver')],em='red',**{**ZI,**XU})
    S(21.08,21.98,lambda:[BG('ez_34',cover=1.15,fx=.62,fy=.62,gain=.5),Q(man('v3/p/ez_15.jpg',1500,(80,190,255),crop=(.13,.16,.50,.98),lift=1.05),-560,330,0,1.),T4('gangsta',900,1760,235,-20,-7,'script',360,t0=21.1,step=.02,tex='neon'),T4('Lean',980,1700,745,-20,-11,'rock',500,t0=21.6,step=.03,tex='silver')],em='neu',r0=(-4,0,0),r1=(4,0,-7),**{**WD,**ZX})
    S(21.98,22.6,lambda:[BG('usd_19',cover=1.0,sat=1.1,gain=.42,tint=(70,190,90)),T4('i got',300,900,320,-60,-7,'script',300,t0=21.98,step=.014,tex='green'),T4('Green',430,1620,640,-60,-4,'rock',470,t0=22.06,step=.012,tex='money')],em='grn',**{**ZI,**ZX})
    return L
f2.SH[:]=shots3();SH=f2.SH
if __name__=='__main__':
    if sys.argv[1]=='still':
        for t in map(float,sys.argv[2:]):cv2.imwrite(f'fr3/{t:05.2f}.jpg',f2.frame(int(round(t*FPS))),[1,92])
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]);p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1920x1080 -r 30 -i - -c:v libx264 -preset fast -crf 14 -pix_fmt yuv420p fr3/p{a:04d}.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(a,b):p.stdin.write(f2.frame(n).tobytes())
        p.stdin.close();p.wait()
