from film2 import *
import film2 as f2
from txt5 import T4
P_.update(neu=((10,10,12),(120,120,120),(215,225,235)),amb=((8,12,20),(30,110,190),(150,215,255)),cyan=((20,14,8),(150,120,50),(255,235,190)),grn=((8,14,8),(50,120,50),(180,245,200)))
E_=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
def GR(i,keep,g=1.):
    "one look for all pictures: near-black shadows, warm sepia-gold light"
    l=np.clip(i@np.array([.114,.587,.299],np.float32),0,1)[...,None];l=np.clip(l*g,0,1);ls=l*l*(3-2*l)*.6+l*.4
    c=np.array([.50,.76,1.],np.float32)*(1-ls)+np.array([.80,.93,1.],np.float32)*ls
    return np.clip(ls*c*(1-keep)+np.clip(i*g,0,1)*keep*np.array([.86,.95,1.],np.float32),0,1).astype(np.float32)
@memo
def pic(n,w=2200,con=1.12,sat=1.15,gain=1.,tint=None,blur=0,crop=None,keep=.22):
    "real photo, real colours: only contrast, saturation and a light tint"
    p=n if '/' in n else f'v3/p/{n}.jpg';i=cv2.imread(p).astype(np.float32)/255
    if crop:h,w0=i.shape[:2];x0,y0,x1,y1=crop;i=i[int(y0*h):int(y1*h),int(x0*w0):int(x1*w0)]
    s=w/i.shape[1];i=cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC if s>1 else cv2.INTER_AREA)
    if s>1.15:
        i=np.clip(i+.45*(i-cv2.GaussianBlur(i,(0,0),2.2*s**.5)),0,1)
    l=i.mean(2,keepdims=True);i=l+(i-l)*sat;i=(i-.45)*con+.45
    if tint:i=np.clip(l,0,1)*np.array(tint,np.float32)/255*1.5
    i=GR(np.clip(i,0,1),keep,gain)
    if blur:i=cv2.GaussianBlur(i,(0,0),blur)
    return full(i.astype(np.float32))
def BG(n,z=700,fx=.5,fy=.5,cover=1.18,**k):
    "photo as the whole world of the shot; (fx,fy) = photo point placed at screen centre"
    a=pic(n,**k);h,w=a.shape[:2];D=z+1330;sc=max(W*D/FOC/w,H*D/FOC/h)*cover
    return Sky(a,(.5-fx)*w*sc,(.5-fy)*h*sc,z,sc)
@memo
def obj(n,h,rc=None,*,keep=.42,poly=None,crop=None,con=1.12,sat=1.15,gain=1.,thr=.45,big=True):
    "object cut-out of the same photo, keeps its colours"
    a=pic(n,w=1500,con=con,sat=sat,gain=gain,crop=crop,keep=keep);im=a[...,:3];f=f'v3/p/{n}_{0 if crop is None else abs(hash(crop))%997}_m.png'.replace('/v3/p/','/')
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
def man(src,h,rc,crop=None,lift=1.,bw=False,fade=.12,thr=.4,cut=None,side=0):
    "artist cut-out in the photo's own colours, with rim light of the scene"
    i=cv2.imread(src)
    if crop:h0,w0=i.shape[:2];i=i[int(crop[1]*h0):int(crop[3]*h0),int(crop[0]*w0):int(crop[2]*w0)]
    if i.shape[0]<1200:
        s=1200/i.shape[0];i=cv2.resize(cv2.bilateralFilter(i,5,14,3),None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
    from isn import isnet
    m=np.clip((isnet(i)-thr)*3.5+.5,0,1).astype(np.float32);c,l,st,_=cv2.connectedComponentsWithStats(np.uint8(m>.5));m*=cv2.dilate(np.uint8(l==1+st[1:,4].argmax()),E_(7))
    im=i.astype(np.float32)/255;v=im.mean(2)[m>.8];a,b=np.percentile(v,[1,99]);im=np.clip((im-a)/(b-a),0,1)**(1/lift)
    l=im.mean(2,keepdims=True);im=np.clip(l+(im-l)*(1-float(bw))*1.05,0,1);im=np.clip(im+.35*(im-cv2.GaussianBlur(im,(0,0),2)),0,1)
    im=im*np.array([.86,.95,1.],np.float32)
    if side:
        e=np.clip((m.shape[1]-np.arange(m.shape[1]))/side,0,1)[None];v=np.clip((np.arange(m.shape[0])/m.shape[0]-.40)/.08,0,1)[:,None];m=m*(1-(1-e)*v).astype(np.float32)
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

RC=(95,180,255)
@memo
def sackf(h,rc):
    a=cv2.resize(cv2.imread('v3/p/sackfat.png',-1),(h,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255;m=a[...,3];im=GR(np.clip((a[...,:3]-.45)*1.15+.5,0,1),.42,.80);im=rim(im,m,np.array(rc)/255,s=9,k=1.)
    P=70;im=cv2.copyMakeBorder(im,P,P,P,P,cv2.BORDER_REPLICATE);m=cv2.copyMakeBorder(m,P,P,P,P,cv2.BORDER_CONSTANT);sh=cv2.GaussianBlur(cv2.warpAffine(m,np.float32([[1,0,18],[0,1,24]]),(m.shape[1],m.shape[0])),(0,0),18)*.6
    return over(rgba((4,4,6),sh),rgba(im.astype(np.float32),m))
                                   # one rim light for everything
BM=(70,150,255)
def LK(a,b,side,ta,tb,yc=560,w=None,h=330,step=.02,sb=None):
    "fixed lock-up: gold script on the shoulder of one bone-white blackletter word"
    w=w or 1000;x0,x1={'l':(235,235+w),'r':(1750-w,1750),'c':(960-w/2,960+w/2)}[side]
    f=ImageFont.truetype(F['rock'],430);q=f.getbbox(b);s=min(w/(q[2]-q[0]),h/(q[3]-q[1]));ww=(q[2]-q[0])*s
    if side=='l':x1=x0+ww
    elif side=='r':x0=x1-ww
    L=[T4(b,x0,x1,yc,-20,-4,'hit',h,t0=tb,step=step)]
    if a:
        g=ImageFont.truetype(F['script'],430).getbbox(a);sw=235/430*(g[2]-g[0]) if not sb else sb;sw=min(sw,1000);yy=yc-(q[3]-q[1])*s/2-70
        L.append(T4(a,x0-10,x0-10+sw,max(170,yy-14),-60,-6,'scr',300,t0=ta,step=.014))
    return L
def shots4():
    L=[]
    def S(a,b,ls,em='gold',c=1,**k):
        d=dict(ke=16.,kx=24.,p0=(-110*c,18,-1470),p1=(110*c,-12,-1260),r0=(-4.5*c,0,-1.5*c),r1=(4.5*c,0,1.5*c),em='gold');d.update(k);L.append((a,b,ls,d))
    MAN=dict(lift=.85,bw=.45)
    # ICE CUBE
    S(0,.98,lambda:[BG('start_c',fx=.62,fy=.52,cover=1.25,gain=1.0,keep=.4),Scr(shade('r',.6)),*LK('i started','This','r',.26,.48,yc=640,w=800)],**{**ZI,**XL},r0=(-6,0,-10),r1=(3,0,3))
    S(.98,1.86,lambda:[BG('low_10',gain=.95,keep=.5,blur=1.5,fx=.42,cover=1.2),Scr(shade('l',.45)),Q(man('v2/kb11.png',1500,RC,**MAN),480,330,0,.98),*LK('','Gangsta','l',0,1.02,yc=560,w=1080)],c=-1,**{**WL,**XU})
    S(1.86,3.6,lambda:[BG('studio_c',gain=.8,blur=3),Scr(shade('l',.45)),Q(man('v3/p/cube_44.jpg',1010,RC,crop=(0,0,1,.56),lift=.60,bw=.6,fade=.30),470,60,0,1.),*LK('and','This Is The','l',2.62,2.74,yc=580,w=1060)],**{**WD,**ZX})
    S(3.6,4.5,lambda:[BG('v2/kb10.png',gain=.30,blur=18,cover=1.5),Q(man('v2/kb10.png',1420,RC,**MAN),480,300,0,1.),*LK('','Thanks','l',0,3.72,yc=420,w=1000,step=.016),T4('i get?',430,1000,720,-60,-6,'scr',280,t0=4.03,step=.018)],c=-1,**{**ZI,**XL})
    S(4.5,5.04,lambda:[BG('hello_c',cover=1.5,fy=.3,gain=.35,blur=18),Q(obj('hello_c',900,RC,gain=1.35),-400,60,0,1.,anim=lambda t:{'rz':5*math.sin((t-4.5)*60)*math.exp(-4*max(0,t-4.55))}),*LK('','Hello','r',0,4.52,yc=560,w=800)],**{**WL,**ZX})
    # 2PAC
    S(5.04,5.98,lambda:[BG('know_3',gain=.26,blur=16,cover=1.4),Q(face('pac',1450,RC),560,330,120,1.),Q(obj('know_3',620,RC,gain=.95,crop=None),-520,300,-60,1.,(0,0,0),anim=lambda t:{'k':1+.10*abs(math.sin(t*16)),'rz':-6+3*math.sin(t*22)}),*LK("let 'em",'Know','l',5.12,5.40,yc=400,w=820,h=300)],c=-1,**{**ZI,**XR})
    S(5.98,6.44,lambda:[BG('c_bulb2_31',cover=1.12,gain=1.05,keep=.35),Scr(shade('b',.5)),*LK("it's",'On','r',5.99,6.05,yc=600,w=800,h=420,step=.012)],**{**WR,**ZX})
    S(6.44,7.3,lambda:[BG('life_18',gain=.55,cover=1.12,blur=1.5),*LK('for','Life','c',6.47,6.62,yc=600,w=900,h=430,step=.03)],c=-1,**{**ZI,**XD})
    S(7.3,8.1,lambda:[BG('c_palm2_0',cover=1.12,fy=.42,gain=.80,keep=.35),Scr(shade('b',.5)),*LK('','West Side','c',0,7.50,yc=760,w=1180,step=.018)],p0=(-220,40,-1560),p1=(200,-30,-1250),**{**WU,**ZX})
    S(8.1,8.42,lambda:[BG('fwy_7',cover=1.1,gain=1.2,keep=.4,blur=1.5),*LK('','Ride','c',0,8.1,w=900,h=430,step=.01)],p0=(0,0,-1600),p1=(0,40,-1000),**{**ZI,**ZX})
    S(8.42,9.5,lambda:[BG('v3/p/night_4.jpg',crop=(.12,.0,1,.72),cover=1.12,gain=.85,blur=2.5),Q(man('v3/p/pac_16.jpg',1060,RC,lift=.72,bw=.45,fade=.08),520,60,0,1.),Scr(shade('l',.35)),*LK('','Tonight','l',0,8.44,yc=540,w=960,step=.024)],c=-1,**{**ZI,**XL})
    # EAZY-E
    S(9.5,10.56,lambda:[BG('c_spk_1',cover=1.15,gain=.45,blur=3),Q(face('ezb',1750,RC),470,400,0,1.),*LK('oh','Yeah','l',9.90,10.0,yc=600,w=820,step=.03)],**{**WL,**ZX})
    S(10.56,12.12,lambda:[BG('trip_c',cover=1.12,fx=.42,fy=.58,gain=1.5,keep=.08),Scr(shade('t',.3)),*LK("let's take",'A Trip','c',10.62,11.25,yc=520,w=1000,h=300,step=.025)],p0=(-60,60,-1540),p1=(60,-40,-900),r0=(0,-4,-3),r1=(0,3,3),**{**ZI,**XU})
    S(12.12,13.06,lambda:[BG('sit_12',gain=.42,blur=12,cover=1.3),Q(obj('sit_12',820,RC),470,210,0,1.,anim=bob(8,4,r=3)),*LK('just','Sit Back','l',12.16,12.32,yc=570,w=1000)],c=-1,**{**WD,**XL})
    S(13.06,14.36,lambda:[BG('light_19',cover=1.12,fx=.62,gain=.85,keep=.45),Scr(shade('r',.55)),*LK('','Light','r',0,13.1,yc=600,w=840,h=400,step=.035)],p0=(-60,-20,-1500),p1=(40,-20,-1150),**{**WL,**XR})
    S(14.36,15.28,lambda:[BG('strap_1',gain=.16,blur=30,cover=1.8),Q(obj('c_ban2_12',620,RC,keep=.55),470,140,0,1.,anim=lambda t:{'rz':(-38*max(0,1-math.exp(-7*(t-14.72)))*math.cos(9*(t-14.72)) if t>14.72 else 0),'x':150*cl((t-14.72)/.3)}),*LK("don't",'Slip','l',14.38,14.70,yc=600,w=820,h=400,step=.03)],**{**WR,**dict(ext=(0,0,800,0,0,50))})
    S(15.28,16.32,lambda:[BG('funky_35',cover=1.15,gain=.62,blur=2.5,keep=.3),*LK('funky','Dope Track','c',15.3,15.62,yc=600,w=1380,h=330,step=.018)],c=-1,r0=(5,0,-9),r1=(-4,0,6),ent=(0,0,800,0,0,-50),ext=(0,0,1050,0,0,24))
    S(16.32,16.96,lambda:[BG('jump_8',gain=.22,blur=16,cover=1.5),Q(obj('jump_8',900,RC,big=True),480,40,0,1.,anim=lambda t:{'y':-260*math.sin(cl((t-16.3)/.66)*math.pi),'rz':-150*cl((t-16.3)/.66)+60,'k':1.}),*LK('','Jump Back','l',0,16.33,yc=560,w=1060,step=.022)],imp=16.33,**{**ZO,**XR})
    S(16.96,17.88,lambda:[BG('strap_1',gain=.34,blur=16,cover=1.6),Q(obj('strap_1',980,RC),560,20,0,1.,anim=bob(10,6,t0=17.0,r=5)),*LK('','Strapped','l',0,16.98,yc=560,w=1100,step=.022)],c=-1,**{**WR,**XD})
    S(17.88,19.05,lambda:[BG('sack_17' if os.path.exists('v3/p/sack_17.jpg') else 'sack_c',gain=.26,blur=6,cover=1.4),Q(sackf(800,RC),520,80,0,1.,anim=lambda t:{'k':.8+.32*back((t-18.2)/.3) if t>18.2 else .8,'rz':4*math.sin(t*4)}),*LK('fat','Sack','l',17.92,18.22,yc=600,w=860,h=370,step=.04)],**{**WU,**XL})
    S(19.05,20.5,lambda:[BG('v3/p/night_17.jpg',gain=.40,blur=16,cover=1.3),Q(obj('lac_c',820,RC,keep=.5),0,300,0,1.),Scr(shade('t',.4)),*LK('',"'78 'Lac",'c',0,19.12,yc=300,w=1100,h=300,step=.045)],c=-1,p0=(160,60,-1560),p1=(-140,20,-1230),r0=(5,0,-3),r1=(-5,0,5),**{**WL,**ZX})
    S(20.5,21.08,lambda:[BG('v2/lr0.png',cover=1.12,fy=.55,con=1.25,gain=1.35,crop=(0,.33,1,1)),*LK('','Clean','c',0,20.52,yc=680,w=1000,h=400,step=.022)],**{**ZI,**XU})
    S(21.08,21.98,lambda:[BG('low_32',cover=1.25,fx=.50,fy=.55,gain=.60,blur=2,keep=.3),Q(man('v3/p/ez_15.jpg',1500,RC,crop=(.13,.16,.50,.98),side=70,**MAN),-560,330,0,1.),*LK('gangsta','Lean','r',21.1,21.55,yc=600,w=820,h=380,step=.03)],r0=(-4,0,0),r1=(4,0,-7),**{**WD,**ZX})
    S(21.98,22.6,lambda:[BG('usd_19',cover=1.0,gain=.50,blur=10,keep=.45,tint=(60,170,110)),*LK('i got','Green','c',21.98,22.04,yc=600,w=1050,h=400,step=.012)],**{**ZI,**ZX})
    return L
f2.SH[:]=shots4();SH=f2.SH
if __name__=='__main__':
    if sys.argv[1]=='still':
        for t in map(float,sys.argv[2:]):cv2.imwrite(f'fr4/{t:05.2f}.jpg',f2.frame(int(round(t*FPS))),[1,92])
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]);p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1920x1080 -r 30 -i - -c:v libx264 -preset fast -crf 14 -pix_fmt yuv420p fr4/p{a:04d}.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(a,b):p.stdin.write(f2.frame(n).tobytes())
        p.stdin.close();p.wait()
