"v6: v4 look (New Rocker + Kaushan, gold light) with real video backgrounds, the singing artist in nearly every shot, and a proper ending"
from film4 import *
import os,film2 as f2, film as f1
from txt5 import word5,rgba,over
_bt=f1.BT;f1.BT=np.concatenate([_bt[_bt<21.6],[21.75,22.37,23.04,23.66,24.32,24.95,25.62,26.24,26.91]]);f2.END=27.95
RCB=(60,120,255);RG=(95,180,255);RGN=(110,235,140)
class Vid(Sky):
    "real footage as the whole world of the shot"
    def __init__(s,n,t0,sp=1.,a=0.,z=700,cover=1.16,fx=.5,fy=.5,keep=.4,gain=1.,sat=1.1,con=1.1,blur=0,flip=False,crop=None,tint=None,g=None):
        s.f=n if '/' in str(n) else f'c/mk/{n}.mp4';s.c=cv2.VideoCapture(s.f);s.fps=s.c.get(5);s.n=int(s.c.get(7));s.k=dict(keep=keep,gain=gain,sat=sat,con=con,blur=blur,flip=flip,crop=crop,tint=tint);s.v0,s.vs,s.va,s.vg=t0,sp,a,g
        s.last=-1;s.pos=-1;x=s.get(a);h,w=x.shape[:2];D=z+1330;sc=max(W*D/FOC/w,H*D/FOC/h)*cover;super().__init__(x,(.5-fx)*w*sc,(.5-fy)*h*sc,z,sc)
    def raw(s,i):
        i=int(np.clip(i,0,s.n-3))
        if i==s.pos and s.buf is not None:return s.buf
        if i!=s.pos+1:
            if not(0<i-s.pos<12):s.c.set(1,i);s.pos=i-1
            while s.pos<i-1:s.c.grab();s.pos+=1
        q,x=s.c.read();s.pos=i;s.buf=x if q else s.buf;return s.buf
    buf=None
    def get(s,t):
        i=int(round((s.v0+(t-s.va)*s.vs)*s.fps))
        if i==s.last:return s.img
        k=s.k;x=s.raw(i).astype(np.float32)/255
        if k['crop']:h,w=x.shape[:2];x0,y0,x1,y1=k['crop'];x=x[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]
        if k['flip']:x=x[:,::-1]
        r=1600/x.shape[1];x=cv2.resize(x,None,fx=r,fy=r,interpolation=cv2.INTER_CUBIC);x=np.clip(x+.4*(x-cv2.GaussianBlur(x,(0,0),2)),0,1)
        l=x.mean(2,keepdims=True);x=l+(x-l)*k['sat'];x=np.clip((x-.45)*k['con']+.45,0,1)
        if k['tint']:x=np.clip(l,0,1)*np.array(k['tint'],np.float32)/255*1.5
        x=GR(np.clip(x,0,1),k['keep'],k['gain'])
        if k['blur']:x=cv2.GaussianBlur(x,(0,0),k['blur'])
        s.last=i;s.img=full(x.astype(np.float32));return s.img
    def draw(s,F_,t,C):
        g=s.vg(t) if s.vg else 1.;s.mip=[s.get(t)*g if g!=1. else s.get(t)];super().draw(F_,t,C)
class Add(Q):
    "footage on black (smoke, sparks, flames) as light in front of or behind the artist"
    def __init__(s,n,vt,a,x,y,z,sc,sp=1.,col=None,gain=1.,flip=False,lo=.05,**k):
        s.v=Vid.__new__(Vid);v=s.v;v.f=f'c/mk/{n}.mp4';v.c=cv2.VideoCapture(v.f);v.fps=v.c.get(5);v.n=int(v.c.get(7));v.pos=-1;s.t0v,s.a,s.spv,s.col,s.g,s.fl,s.lo=vt,a,sp,col,gain,flip,lo;s.last=-1
        super().__init__(np.zeros((720,1280,4),np.float32),x,y,z,sc,add=True,**k);h,w=720,1280;yy_,xx_=np.mgrid[0:h,0:w].astype(np.float32);s.e=(np.clip(np.minimum(xx_,w-xx_)/200,0,1)*np.clip(np.minimum(yy_,h-yy_)/150,0,1))[...,None]
    def tex(s,t,i):
        n=int(round((s.t0v+(t-s.a)*s.spv)*s.v.fps))
        if n!=s.last:
            x=cv2.resize(s.v.raw(n),(1280,720)).astype(np.float32)/255;x=np.clip(x-s.lo,0,1)/(1-s.lo)
            if s.fl:x=x[:,::-1]
            if s.col:x=x.mean(2,keepdims=True)*np.array(s.col,np.float32)/255
            s.last=n;x=np.dstack([x*s.e*s.g,s.e[...,0]*0]).astype(np.float32);s.m=[x]
            for _ in range(4):s.m.append(cv2.resize(s.m[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
        return s.m[min(i,4)]
class Bills(Add):
    "falling bank notes keyed from black"
    def __init__(s,*a,**k):super().__init__(*a,**k);s.add=False
    def tex(s,t,i):
        n=int(round((s.t0v+(t-s.a)*s.spv)*s.v.fps))
        if n!=s.last:
            x=cv2.resize(s.v.raw(n),(1280,720)).astype(np.float32)/255
            if s.fl:x=x[:,::-1]
            m=cv2.GaussianBlur(np.clip((x.max(2)-.07)*9,0,1),(0,0),1.2);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((15,15)))*s.e[...,0];x=np.clip(x.mean(2,keepdims=True)*np.array(s.col or (150,215,175),np.float32)/255*1.75*s.g,0,1);x=np.dstack([x*m[...,None],m]).astype(np.float32);s.last=n;s.m=[x]
            for _ in range(4):s.m.append(cv2.resize(s.m[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
        return s.m[min(i,4)]
class Lit(Q):
    "artist cut-out under moving light: a sweep that travels over the picture plus a beat pulse"
    def __init__(s,img,*a,light=None,**k):super().__init__(img,*a,**k);s.li=light;s.ck=None
    def tex(s,t,i):
        if not s.li:return s.mip[i]
        q=(i,round(t*60))
        if s.ck!=q:
            m=s.mip[i];h,w=m.shape[:2];g=s.li(t,np.linspace(0,1,w,dtype=np.float32)[None,:],np.linspace(0,1,h,dtype=np.float32)[:,None]);g=np.broadcast_to(g,(h,w)).astype(np.float32);s.b=m.copy();s.b[...,:3]=np.minimum(m[...,:3]*g[...,None],m[...,3:]);s.ck=q
        return s.b
def sweep(a,b,lo=.78,hi=.75,w=.16,dirn=1):
    def f(t,x,y):
        u=(t-a)/(b-a);u=u if dirn>0 else 1-u;return lo+hi*np.exp(-((x+.25*y-(-.2+1.6*u))/w)**2)+.10*f1.beat(t)
    return f
def on(ts,lo=.12):
    "lamp that catches at ts"
    def f(t,x,y):
        q=t-ts;g=lo if q<0 else (1.25 if q>.17 else (1.25 if int(q*30)%2==0 else .3));return np.float32(g if q<0 or q<.17 else 1.0+.3*math.exp(-6*(q-.17)))+0*x
    return f
FC=lambda n,**k:man(n if '/' in n else f'c/k/{n}.jpg',*k.pop('A'),**{**dict(lift=1.0,bw=.40),**k})
def STARE(n,crop,a,b,fx=.5,fy=.5,gain=1.05,keep=.55,cover=1.10):
    "full-frame close-up of the photo itself, used like a film shot"
    return BG(f'c/k/{n}.jpg',crop=crop,gain=gain,keep=keep,cover=cover,fx=fx,fy=fy,sat=.9)
SMK=lambda a,vt=3.,x=0,y=0,z=-200,sc=1.5,g=.35,c=(150,190,235),flip=False:Add("50945",vt,a,x,y,z,sc,sp=1.6,col=c,gain=g,flip=flip,lo=.12)
pump=lambda k=.05,x=0,rz=0:lambda t:{'k':1+k*f1.beat(t),'rz':rz*f1.beat(t),'x':x*f1.beat(t)}
@memo
def ezb(h):return portrait('ezb',h,rimc=RG,lo=(12,9,8),mid=(92,108,128),hi=(205,232,250))
@memo
def pacn(h):return portrait('pac',h,rimc=RG,lo=(12,9,8),mid=(92,108,128),hi=(205,232,250))
P16=lambda h:man('v3/p/pac_16.jpg',h,RG,lift=.95,bw=.35,fade=.08)
def SF(im,l=0,r_=0):
    "soften a side where the source photo ends"
    im=im.copy();w=im.shape[1];x=np.arange(w,dtype=np.float32);a=np.ones(w,np.float32)
    if l:a*=np.clip(x/l,0,1)
    if r_:a*=np.clip((w-1-x)/r_,0,1)
    return (im*(a*a*(3-2*a))[None,:,None]).astype(np.float32)
@memo
def EZ(h):return SF(man('v3/p/ez_15.jpg',h,RG,crop=(.13,.16,.50,.98),side=70,lift=1.0,bw=.35),0,int(h*.17))
class TV(Q):
    "boom box whose screen plays the artist through static"
    def __init__(s,a,h,x,y,z,sc,**k):
        s.v=Vid.__new__(Vid);v=s.v;v.f='c/mk/4143.mp4';v.c=cv2.VideoCapture(v.f);v.fps=v.c.get(5);v.n=int(v.c.get(7));v.pos=-1;s.a=a;s.last=-1;x0=cv2.resize(v.raw(60),(1280,720)).astype(np.float32)/255
        from isn import isnet
        m=np.clip((isnet(np.uint8(x0*255))-.4)*4+.5,0,1);s.M=m.astype(np.float32);p=cv2.imread('v2/ezb_n.png').astype(np.float32)/255;s.P=p[60:900,130:1130]
        super().__init__(np.dstack([x0,s.M]),x,y,z,sc,**k)
    def tex(s,t,i):
        n=int(round((.3+(t-s.a))*s.v.fps))
        if n!=s.last:
            x=cv2.resize(s.v.raw(n),(1280,720)).astype(np.float32)/255;y=GR(np.clip((x-.45)*1.15+.42,0,1),.35,.85)
            # the picture on the tube: photo + scan lines + static, rolling once when it tunes in
            X0,Y0,X1,Y1=402,212,920,634;w,h=X1-X0,Y1-Y0;st=x[Y0:Y1,X0:X1].mean(2);k=.10+.75*math.exp(-9*max(0,t-s.a-.12))+.06*(int(t*30)%5==0);sc_=1+.06*(t-s.a);p=s.P;ph,pw=p.shape[:2];cw=int(pw/sc_);ch=int(cw*h/w);p=cv2.resize(p[:ch,(pw-cw)//2:(pw+cw)//2],(w,h));p=np.roll(p,int(90*math.exp(-8*max(0,t-s.a-.1))),0)
            g=p.mean(2)*(1-k)+st*k;g=np.clip((g-.1)*1.25,0,1)*(.86+.14*np.sin(np.arange(h)*2.1))[:,None];c=np.dstack([g*.72,g*.92,g*1.06]);yy_,xx_=np.mgrid[0:h,0:w];e=np.clip((1-np.abs((xx_-w/2)/(w/2))**7-np.abs((yy_-h/2)/(h/2))**7)*4,0,1)[...,None]
            y[Y0:Y1,X0:X1]=y[Y0:Y1,X0:X1]*(1-e)+c*e;s.last=n;x=np.dstack([y*s.M[...,None],s.M]).astype(np.float32);s.m=[x]
            for _ in range(4):s.m.append(cv2.resize(s.m[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
        return s.m[min(i,4)]
@memo
def panel(k):
    "one third of the closing poster"
    w,h=900,1500
    bgv,ft,art,nm,ay,ax=dict(cube=('4237',4.,lambda:FC('5',A=(1500,RCB),fade=.05),'Ice Cube',150,0),pac=('4183',3.,lambda:P16(1230),'2Pac',300,0),ez=('50989',2.2,lambda:EZ(1500),'Eazy-E',250,-60))[k]
    c=cv2.VideoCapture(f'c/mk/{bgv}.mp4');c.set(1,int(ft*c.get(5)));x=c.read()[1].astype(np.float32)/255;x=x[:int(.8*x.shape[0])] if k=='pac' else x;s=max(h/x.shape[0],w/x.shape[1])*1.001;x=cv2.resize(x,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC);o=(x.shape[1]-w)//2;x=cv2.GaussianBlur(GR(x[:h,o:o+w],.45,.85),(0,0),5);p=full(x.astype(np.float32))
    a=art();H1,W1=a.shape[:2];x0=(w-W1)//2+ax;y0=ay;t=np.zeros((h,w,4),np.float32);X0,Y0=max(0,x0),max(0,y0);X1,Y1=min(w,x0+W1),min(h,y0+H1);t[Y0:Y1,X0:X1]=a[Y0-y0:Y1-y0,X0-x0:X1-x0];p=over(p,t)
    y=np.linspace(0,1,h)[:,None];p=over(p,rgba((4,5,9),np.broadcast_to(np.clip((y-.62)/.3,0,1)*.9,(h,w)).astype(np.float32)))
    _,l,_,_=word5(nm,'script',330,'goldn');s=min(.62*w/(l.shape[1]-160),.62);l=cv2.resize(l,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);hh,ww=l.shape[:2];t=np.zeros((h,w,4),np.float32);yy0=h-hh-70;xx0=(w-ww)//2;t[yy0:yy0+hh,xx0:xx0+ww]=l;p=over(p,t)
    B_=14;p[:B_]=p[-B_:]=(.42,.72,.95,1);p[:,:B_]=p[:,-B_:]=(.42,.72,.95,1);P=60;m=cv2.copyMakeBorder(p,P,P,P,P,cv2.BORDER_CONSTANT);sh=cv2.GaussianBlur(cv2.copyMakeBorder(np.ones((h,w),np.float32),P,P,P,P,cv2.BORDER_CONSTANT),(0,0),20)*.8;return over(rgba((3,3,5),sh),m)
def slam(t0,dy):
    def f(t):
        q=t-t0
        if q<-.12:return dict(o=0)
        e=cl(-q/.12) if q<0 else 0;b=math.exp(-13*max(q,0))*math.cos(34*max(q,0))
        return dict(y=dy*e*e+(18*b if q>0 else 0)*np.sign(dy)*-1,k=1+.05*b*(q>0)+.02*f1.beat(t),rz=2.2*b*(q>0),o=1)
    return f
def dimafter(t1,lo=.40):return lambda t,x,y:np.float32(1-(1-lo)*cl((t-t1)/.18)+.18*f1.beat(t)*(t>t1))+0*x+0*y

def ACT(let,f):
    "the word acts: extra motion on every letter"
    for i,q in enumerate(let.L):
        def an(t,g=q.anim,i=i):
            d=g(t);e=f(t,i)
            for k,v in e.items():d[k]=d[k]*v if k in('k','o') else d.get(k,0)+v
            return d
        q.anim=an
    return let
@memo
def streaks(key,up=620,col=(60,150,255),seed=1):
    "light torn upwards off the artist"
    a=_ST[key]();P=up;h,w=a.shape[:2];s=cv2.resize(a,(w//2,h//2),interpolation=cv2.INTER_AREA);s=cv2.copyMakeBorder(s,P//2,0,0,0,cv2.BORDER_CONSTANT);l=(s[...,:3].mean(2)*s[...,3]);l=np.clip((l-.18)*1.6,0,1);n=np.random.default_rng(seed).random(w//2).astype(np.float32);n=cv2.GaussianBlur(n[None],(0,0),2.2)[0];n=(n-n.min())/np.ptp(n);dc=.955+.040*n;acc=np.zeros(w//2,np.float32);o=np.zeros_like(l)
    for y in range(l.shape[0]-1,-1,-1):acc=np.maximum(acc*dc,l[y]*(.35+.9*n));o[y]=acc
    o=np.clip(o-.02,0,1);o=cv2.resize(cv2.GaussianBlur(o,(0,0),.8),(w,h+P));o=cv2.copyMakeBorder(o,0,P,0,0,cv2.BORDER_CONSTANT);return rgba(col,o*.9)
_ST={}
def ST(key,make,x,y,z,sc,t0,t1,col=(60,150,255),**k):
    _ST[key]=make;return Q(streaks(key,col=col),x,y,z+4,sc,add=True,anim=lambda t:{'o':cl((t-t0)/.08)*cl((t1-t)/.25)*(.75+.35*f1.beat(t)),'y':-40*(t-t0)},**k)
class RawShot:pass
def shots6():
    L=[]
    def S(a,b,ls,c=1,**k):
        d=dict(ke=17.,kx=26.,p0=(-110*c,18,-1470),p1=(110*c,-12,-1230),r0=(-4.5*c,0,-1.5*c),r1=(4.5*c,0,1.5*c),em='gold');d.update(k);L.append((a,b,ls,d))
    # port=(reference time, x px, y px, radius px, plane z, shape): the camera flies into this object and the next scene is already inside it
    # ---------------- ICE CUBE
    S(0,.50,lambda:[Vid('64',.55,3.2,0,cover=1.22,fx=.56,fy=.5,gain=1.35,keep=.5),T4('i started',1010,1700,800,-60,-5,'scr',230,t0=.12,step=.010)],p0=(0,0,-1620),p1=(0,10,-1480),r0=(0,0,-5),r1=(0,0,0),port=(.1,905,520,250,700,'c'))
    S(.50,.98,lambda:[STARE('4',(.0,.02,1,.40),0,0,fx=.46,fy=.52),SMK(.5,x=500,g=.25),T4('This',1080,1800,800,-60,-4,'hit',380,t0=.54,step=.02)],c=-1,p0=(-40,0,-1500),p1=(60,0,-1360),**XL)
    S(.98,1.86,lambda:[BG('low_10',gain=1.0,keep=.55,blur=1.0,fx=.42,cover=1.2),Scr(shade('l',.35)),
        Lit(FC('11',A=(1500,RCB)),480,330,0,.98,t1=1.31,anim=pump(.04)),Lit(FC('3',A=(1640,RCB)),500,420,0,.98,t0=1.31,t1=1.63,anim=pump(.04)),Lit(FC('9',A=(1560,RCB)),500,390,0,.98,t0=1.63,anim=pump(.04)),
        SMK(.98,x=300,y=250),*LK('','Gangsta','l',0,1.0,yc=560,w=960)],c=-1,imp=1.31,strobe=(1.31,),port=(1.5,835,740,66,700,'c'),**WL)
    S(1.86,2.62,lambda:[Vid('50989',12.4,1.6,1.86,cover=1.2,gain=1.1,keep=.2),ST('c5',lambda:FC('5',A=(1560,RCB)),-430,60,0,1.,2.24,2.62,col=(50,110,255)),Lit(SF(FC('5',A=(1560,RCB)),330),-430,360,0,1.,light=sweep(1.86,2.62),anim=lambda t:{'z':900*(t<2.24),'x':330*(t<2.24),'y':-120*(t<2.24),'k':1+.05*f1.beat(t)}),Lit(FC('8',A=(1180,RCB)),520,170,-60,1.,t0=2.24,anim=pump(.05)),SMK(1.86,x=-200,y=200)],imp=2.24,**ZX)
    S(2.62,3.6,lambda:[Vid('4632',3.,1.,2.62,cover=1.15,crop=(.10,.0,.68,.42),gain=1.0,keep=.12,con=1.3,blur=4),Scr(shade('l',.3)),
        ST('c12',lambda:FC('12',A=(1560,RCB)),520,60,0,1.,2.95,3.6,col=(50,110,255)),Lit(FC('12',A=(1560,RCB)),520,360,0,1.,t1=2.95,anim=pump(.05)),Lit(FC('15',A=(1500,RCB)),520,372,0,1.,t0=2.95,t1=3.28,anim=pump(.05)),Lit(FC('9',A=(1560,RCB)),530,380,0,1.,t0=3.28,anim=pump(.05)),
        SMK(2.62,x=300,y=260),*LK('and','This Is The','l',2.66,2.78,yc=580,w=1040)],c=-1,imp=2.95,strobe=(2.95,),**{**ZI,**XR})
    S(3.6,4.03,lambda:[STARE('10',(.0,.17,1,.56),0,0,gain=1.35),Scr(shade('b',.35)),T4('Thanks',860,1800,880,-60,-4,'hit',300,t0=3.71,step=.016)],p0=(0,0,-1560),p1=(0,0,-1380),r0=(0,0,-2),r1=(0,0,2),**{**WR,**ZX})
    S(4.03,4.5,lambda:[STARE('2',(.0,.06,1,.45),0,0,gain=1.2),Scr(shade('b',.35)),T4('i get?',1230,1850,880,-60,-6,'scr',270,t0=4.05,step=.014)],p0=(0,0,-1600),p1=(0,0,-1400),r0=(0,0,2),r1=(0,0,0),**{**ZI,**ZX})
    # ---------------- 2PAC
    S(4.5,5.04,lambda:[Vid('44704',1.,1.4,4.5,cover=1.2,gain=.95,keep=.35),ST('pn',lambda:pacn(1950),470,250,60,1.,4.5,5.04),Lit(pacn(1950),470,560,60,1.,anim=pump(.03)),Q(obj('hello_c',760,RG,gain=1.45),-480,330,-140,1.,anim=lambda t:{'rz':6*math.sin((t-4.5)*60)*math.exp(-4*max(0,t-4.55))}),*LK('','Hello','l',0,4.52,yc=300,w=820,h=280)],port=(4.75,380,1035,115,-140,'c'))
    S(5.04,5.98,lambda:[Vid('4183',.5,1.,5.04,crop=(0,0,1,.80),cover=1.5,fy=.42,gain=1.05,keep=.45,blur=1.5),Scr(shade('l',.35)),Lit(P16(1480),470,290,0,1.,light=sweep(5.1,5.95,lo=.85,hi=.45)),SMK(5.04,x=200,y=300,g=.22),*LK("let 'em",'Know','l',5.12,5.40,yc=600,w=860,h=330)],c=-1,**XR)
    S(5.98,6.44,lambda:[BG('c_bulb2_31',cover=1.12,gain=1.15,keep=.4),Lit(pacn(1950),-470,560,40,1.,light=on(5.88)),*LK("it's",'On','r',5.99,6.05,yc=560,w=780,h=430,step=.012)],imp=6.05,strobe=(6.05,),port=(6.15,820,420,70,700,'c'),**WR)
    S(6.44,7.3,lambda:[Vid('682',2.,1.,6.44,cover=1.5,gain=.85,keep=.5,blur=3),Q(ray('gold'),0,0,500,1.4,add=True,op=.7),ST('p16',lambda:P16(1420),0,-170,40,1.,6.5,7.3),Lit(P16(1420),0,150,40,1.,light=sweep(6.5,7.3,lo=.9,hi=.4,dirn=-1),anim=pump(.03)),SMK(6.44,x=-300,y=300,g=.30),SMK(6.44,x=500,y=350,g=.25,flip=True),T4('for',230,560,640,-60,-6,'scr',240,t0=6.47),T4('Life',560,1400,935,-60,-4,'hit',300,t0=6.62,step=.03)],c=-1,**XD)
    S(7.3,8.1,lambda:[Vid('1191',4.,1.,7.3,cover=1.35,fx=.62,fy=.42,gain=1.2,keep=.6),Scr(shade('b',.35)),Lit(pacn(1950),500,580,20,1.,light=sweep(7.3,8.1,lo=.72,hi=.6)),*LK('','West Side','l',0,7.44,yc=700,w=1060,step=.018)],p0=(-150,40,-1560),p1=(20,-20,-1400),**{**WU,**ZX})
    S(8.1,8.42,lambda:[Vid('50988',9.,2.2,8.1,cover=1.15,gain=1.25,keep=.4),*LK('','Ride','l',0,8.1,yc=520,w=900,h=430,step=.01)],p0=(0,0,-1600),p1=(0,20,-1400),port=(8.2,1540,845,190,700,'c'),**ZI)
    S(8.42,9.5,lambda:[Vid('4183',2.,1.,8.42,crop=(0,0,1,.80),cover=1.2,fy=.5,gain=1.25,keep=.55),Scr(shade('l',.35)),Lit(P16(1240),470,190,0,1.,light=sweep(8.5,9.5,lo=.88,hi=.45),anim=pump(.02)),SMK(8.42,x=100,y=380,g=.2),*LK('','Tonight','l',0,8.46,yc=540,w=960,step=.024)],c=-1,**XL)
    # ---------------- EAZY-E
    S(9.5,10.56,lambda:[Q(pic('c_spk_1',gain=.62,blur=1.5),0,0,500,1.55,anim=pump(.10)),ST('ez',lambda:ezb(1850),470,130,0,1.,10.,10.56),Lit(ezb(1850),470,440,0,1.,light=sweep(9.5,10.56,lo=.85,hi=.45),anim=pump(.03)),SMK(9.5,x=-300,y=300,g=.25),*LK('oh','Yeah','l',9.90,10.0,yc=600,w=860,step=.03)],port=(10.2,320,340,230,500,'c'),**WL)
    S(10.56,12.12,lambda:[Vid('50989',0.6,1.5,10.56,cover=1.15,gain=1.2,keep=.2),Scr(shade('l',.35)),Lit(EZ(1420),440,330,0,1.,light=sweep(10.7,12.,lo=.85,hi=.55),anim=pump(.03)),*LK("let's take",'A Trip','l',10.64,11.25,yc=590,w=900,h=330,step=.025)],c=-1,strobe=(11.25,),p0=(-60,40,-1600),p1=(60,-20,-1240),r0=(0,-3,-3),r1=(0,3,3),**XU)
    S(12.12,13.06,lambda:[Vid('50163',2.,1.2,12.12,cover=1.25,fy=.45,fx=.42,gain=1.35,keep=.6),Lit(ezb(1330),480,150,0,1.,anim=lambda t:{'rz':-3-5*cl((t-12.3)/.5),'y':30*cl((t-12.3)/.5)}),SMK(12.12,x=0,y=420,g=.3),LK('just','Sit Back','l',12.16,12.32,yc=640,w=960)[1],ACT(LK('','Sit Back','l',12.16,12.32,yc=640,w=960)[0],lambda t,i:{'rx':-38*cl((t-12.5)/.35),'y':18*cl((t-12.5)/.35)})],p0=(-60,60,-1540),p1=(40,-20,-1380),r0=(0,-3,1),r1=(0,2,-1),port=(12.6,1060,480,50,700,'c'),**WD)
    S(13.06,14.36,lambda:[Vid('49',2.2,1.1,13.06,cover=1.34,fx=.52,fy=.42,gain=.80,keep=.10,con=1.25),Lit(EZ(1420),-500,310,0,1.,light=on(13.10,.45),anim=pump(.03)),SMK(13.06,x=300,y=250,g=.3),*LK('','Light','r',0,13.1,yc=760,w=820,h=370,step=.05)],c=-1,imp=13.10,p0=(60,-10,-1500),p1=(-50,-10,-1260),**XR)
    S(14.36,15.28,lambda:[Vid('50988',5.2,2.,14.36,cover=1.2,gain=1.25,keep=.45,flip=True),Scr(shade('b',.25)),Lit(ezb(1700),500,430,0,1.,anim=lambda t:{'x':(-260*(1-math.exp(-6*(t-14.70)))*math.cos(5*(t-14.70)) if t>14.70 else 0)*.5,'rz':(-15*(1-math.exp(-8*(t-14.70)))*math.cos(8*(t-14.70)) if t>14.70 else 0)}),LK("don't",'Slip','l',14.38,14.70,yc=600,w=840,h=400,step=.03)[1],ACT(LK('','Slip','l',0,14.70,yc=600,w=840,h=400,step=.03)[0],lambda t,i:{'x':(55+70*i)*cl((t-14.92)/.3)**2,'rz':[14,-18,22,30][i%4]*cl((t-14.92)/.25)**1.5,'y':[10,40,20,60][i%4]*cl((t-14.92)/.3)**2})],r0=(-4,0,-2),r1=(4,0,9),imp=14.7,strobe=(14.70,),**{**WR,**dict(ext=(0,0,800,0,0,50))})
    S(15.28,16.32,lambda:[Vid('5037',3.,1.6,15.28,cover=1.15,fx=.45,gain=1.35,keep=.5),Scr(shade('l',.35)),TV(15.28,0,480,30,-60,.86,anim=pump(.05,rz=1.5)),SMK(15.28,x=300,y=420,g=.22),*LK('funky','Dope Track','l',15.3,15.62,yc=580,w=740,h=270,step=.018)],c=-1,r0=(5,0,-7),r1=(-2,0,1),p1=(-40,0,-1380),ent=(0,0,800,0,0,-50),port=(16.0,1500,655,235,-60,'tv'))
    jz=lambda t:[0,420,900][min(2,int(max(0,t-16.36)/.19))]
    S(16.32,16.96,lambda:[Vid('4237',3.,3.,16.32,cover=1.25,gain=.95,keep=.55,blur=1),Lit(EZ(1500),440,330,-420,1.,anim=lambda t:{'z':jz(t)+80*math.exp(-(max(0,t-16.36)%.19)*30),'y':-60*abs(math.sin(cl((t-16.36)/.57)*math.pi*3))}),ACT(LK('','Jump Back','l',0,16.33,yc=600,w=1000,step=.012)[0],lambda t,i:{'z':.45*jz(t)-190,'y':-40*abs(math.sin(cl((t-16.36)/.57)*math.pi*3))})],imp=16.36,crt=16.32,**XR)
    S(16.96,17.88,lambda:[Vid('52304',4.,1.2,16.96,cover=1.3,gain=.55,keep=.45,blur=2),Scr(shade('l',.45)),ST('ez2',lambda:ezb(2150),430,320,0,1.,17.0,17.88),Lit(ezb(2150),430,640,0,1.,light=sweep(17.,17.9,lo=.80,hi=.35),anim=pump(.03)),Add('3463',2.,16.96,-300,0,120,1.7,gain=.8),*LK('','Strapped','l',0,16.98,yc=560,w=1000,step=.022)],c=-1,**{**WR,**XD})
    S(17.88,19.05,lambda:[Vid('44687',3.,1.2,17.88,cover=1.3,gain=.8,keep=.35,blur=5),Lit(EZ(1420),610,270,60,1.),Q(sackf(760,RG),190,330,-80,.86,anim=lambda t:{'k':.8+.32*back((t-18.2)/.3) if t>18.2 else .8,'rz':4*math.sin(t*4)}),Bills('18305',9.1,18.2,200,-120,-40,.62,t0=18.2),*LK('fat','Sack','l',17.92,18.22,yc=560,w=700,h=330,step=.04)],**{**WU,**XL})
    S(19.05,20.5,lambda:[Vid('4237',9.,1.,19.05,cover=1.4,fy=.55,gain=.85,keep=.5,blur=4),Lit(ezb(1500),600,250,220,1.,anim=pump(.02)),Q(obj('lac_c',800,RG,gain=1.1,keep=.5),-60,330,0,1.,anim=lambda t:{'y':-70*abs(math.sin((t-19.12)*math.pi/.65))**.8,'rz':-4*math.sin((t-19.12)*2*math.pi/1.3)}),SMK(19.05,x=-200,y=460,g=.3),*LK('',"'78 'Lac",'l',0,19.12,yc=260,w=1000,h=280,step=.045)],c=-1,p0=(150,40,-1560),p1=(-90,10,-1380),r0=(5,0,-3),r1=(-3,0,2),port=(19.6,262,765,72,0,'c'),**WL)
    S(20.5,21.08,lambda:[Lit(pic('v2/lr0.png',con=1.25,gain=1.7,crop=(0,.33,1,1)),-20,30,300,1.36,light=sweep(20.45,20.95,lo=.8,hi=1.9,w=.10)),*LK('','Clean','c',0,20.54,yc=780,w=1000,h=380,step=.022)],**XU)
    S(21.08,21.98,lambda:[BG('low_32',cover=1.25,fx=.50,fy=.55,gain=.85,blur=1.5,keep=.4),Lit(EZ(1500),-530,340,0,1.,light=sweep(21.1,21.98,lo=.88,hi=.45),anim=lambda t:{'rz':7*cl((t-21.5)/.3)}),LK('gangsta','Lean','r',21.1,21.55,yc=600,w=840,h=380,step=.03)[1],ACT(LK('','Lean','r',21.1,21.5,yc=600,w=840,h=380,step=.03)[0],lambda t,i:{'rz':17*cl((t-21.62)/.22),'x':30*cl((t-21.62)/.22)})],r0=(-4,0,0),r1=(4,0,-9),**{**WD,**ZX})
    S(21.98,23.04,lambda:[Vid('18262',2.,1.,21.98,cover=1.15,gain=.5,keep=.25,tint=(80,190,125),blur=4),Bills('18305',9.0,22.0,-150,-40,150,1.05,sp=.9,gain=.8),Bills('18305',12.6,22.4,250,-60,190,1.0,sp=1.,flip=True,t0=22.4,gain=.8),Lit(ezb(1850),500,440,0,1.,light=sweep(22.,23.1,lo=.88,hi=.45),anim=pump(.03)),*LK('i got','Green','l',21.98,22.04,yc=600,w=960,h=400,step=.03),],**{**ZI,**ZX})
    # ---------------- CLOSING: one panel per artist on the beat, the title, engine off
    S(23.04,26.24,lambda:[Vid('4240',1.,1.3,23.04,cover=1.25,gain=.62,keep=.45,blur=7),
        Lit(panel('cube'),-560,0,0,.60,(0,9,0),light=dimafter(24.92),anim=slam(23.04,-1300)),Lit(panel('pac'),0,0,40,.60,light=dimafter(24.92),anim=slam(23.66,1300)),Lit(panel('ez'),560,0,0,.60,(0,-9,0),light=dimafter(24.92),anim=slam(24.32,-1300)),
        Add('682',5.,24.95,0,0,-120,1.5,gain=.55,t0=24.95),SMK(23.04,x=0,y=420,g=.22),T4('Gangsta',230,1690,520,-160,-4,'hit',430,t0=24.95,step=.03,fly=1500)],p0=(0,0,-1400),p1=(0,-10,-1500),r0=(-2,0,-1),r1=(2,0,1),imp=24.95,strobe=(24.95,),kx=9.,ext=(0,0,1100,0,0,14),ent=(0,0,-600,0,0,-10))
    lights=lambda t:1. if t<26.92 else (0. if t>27.02 else (.0 if int((t-26.92)*30)%2 else .6))
    S(26.24,28.2,lambda:[Vid('64',3.2,-3.4,26.24,cover=1.18,fx=.56,fy=.5,gain=1.35,keep=.5,g=lights),SMK(26.24,vt=8.,x=0,y=260,g=.10)],p0=(0,0,-1180),p1=(0,0,-1560),r0=(0,0,2),r1=(0,0,0),ke=9.,ent=(0,0,700,0,0,-14))
    return L
f2.SH[:]=shots6();SH=f2.SH;_L={}
PD=.27;pd=lambda i:.20 if i in(0,9) else min(PD,.55*(SH[i][1]-SH[i][0]));NOP=len(sys.argv)>1 and os.environ.get('NOP')
def shot(i):
    if i not in _L:
        for k in [k for k in _L if k<i-1]:del _L[k]
        a,b,ls,k=SH[i];k=dict(k);em=k.pop('em');X={q:k.pop(q,None) for q in('melt','imp','neg','port','strobe','crt')}
        if X['port']:k['ext']=(0,)*6
        s=Shot(a,b,ls(),**k);s.em=Embers(em,seed=i+1);s.X=X
        if X['port']:
            tr,px,py,r,z,sh=X['port'];C=s.cam(tr,f1.beat(tr));v=C[1]@np.array([px-W/2,py-H/2,FOC]);k_=(z-C[0][2])/v[2];P=C[0]+v*k_;R=r*k_/1.;s.P=P;s.R=R;s.sh=sh
            g=s.cam;pw=pd(i)
            def cam(t,*a,g=g,P=P,d1=R*FOC/1250,b=b):
                C=g(t,*a);u=cl((t-(b-pw))/pw)
                if u<=0:return C
                e=u*u*(3-2*u)*.35+u**1.6*.65;q=(P-C[0])@C[1];k_=(d1/q[2])**e;q=q*k_*np.array([1-e**.7,1-e**.7,1]);return (P-C[1]@q,)+tuple(C[1:])
            s.cam=cam
        _L[i]=s
    return _L[i]
def raw(i,t):
    s=shot(i);C=s.cam(t,f1.beat(t));F_=np.zeros((H,W,3),np.float32)
    for l in s.ls:l.draw(F_,t,C)
    s.em.draw(F_,t,C,s.cam(t-.02,f1.beat(t-.02)));return F_
_N={}
def portal(F_,i,t):
    s=shot(i);C=s.cam(t,f1.beat(t));q=(s.P-C[0])@C[1]
    if q[2]<20:return F_
    c=q[:2]/q[2]*FOC+[W/2,H/2];r=s.R*FOC/q[2];b=SH[i][1];PW=pd(i);u=cl((t-(b-PW))/(PW*.45));asp=1.23 if s.sh=='tv' else 1.;k=min(1.,r/asp/540*1.02);k=max(k,.03)
    if i not in _N:_N.clear();_N[i]=raw(i+1,SH[i+1][0]+1e-4)
    o=c*(1-k)+np.array([W/2,H/2])*k if k<1 else np.array([W/2,H/2]);o=c if k<.35 else c+(o-c)*cl((k-.35)/.5)
    N=cv2.warpAffine(_N[i],np.float32([[k,0,o[0]-W/2*k],[0,k,o[1]-H/2*k]]),(W,H),flags=cv2.INTER_AREA if k<.6 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    x=(xx-c[0])/r;y=(yy-c[1])/r*asp;d=np.sqrt(x*x+y*y) if s.sh=='c' else (np.abs(x)**5+np.abs(y)**5)**.2
    m=np.clip((1-d)*r/max(3.,r*.05),0,1)*u;ring=np.exp(-((d-1)*r/max(5,r*.035))**2)*u*(1-cl((r-700)/500))
    return F_*(1-m[...,None])+N*m[...,None]+ring[...,None]*np.array([.35,.72,1.],np.float32)*.8
def crtfx(F_,k):
    y=np.arange(H)[:,None,None];g=(1-.38*k*(np.sin(y*math.pi/2.5)>0))*(1+.18*k);x=np.stack([(np.arange(W)//2%3==c).astype(np.float32) for c in(2,1,0)],1)[None];F_=F_*g*(1-k*.3+k*.6*x);return np.dstack([np.roll(F_[...,0],int(-9*k),1),F_[...,1],np.roll(F_[...,2],int(9*k),1)])
def frame(n):
    t=n/FPS
    if t>=f2.END:return np.zeros((H,W,3),np.uint8)
    i=f2.idx(t);s=shot(i);b=SH[i][1]
    def pj(q):
        C=s.cam(q);p=(np.array([[0,0,0],[500,250,0],[-500,-250,0]])-C[0])@C[1];return p[:,:2]/np.maximum(p[:,2:],200)*FOC
    P_t=s.X['port'] and b-t<pd(i)
    A,B=pj(t),pj(min(t+.7/FPS,b));d=B-A;sp=np.linalg.norm(d,axis=1).max();M=1 if sp<7 else 4 if sp<24 else 6 if sp<70 else 9
    if P_t:M=min(M,5)
    F_=sum(raw(i,min(t+.7*j/M/FPS,b-1e-4)) for j in range(M))/M
    if M>1 and not P_t:v=d.mean(0);F_=dirblur(F_,min(120,np.hypot(*v)/M*1.7),math.degrees(math.atan2(v[1],v[0])))
    if P_t and not NOP:F_=portal(F_,i,t)
    hit=0.;ds=t-s.a;prev=i and shot_port(i-1)
    if ds<.13 and i and not prev:F_=F_*(1+.3*math.exp(-ds*26))+math.exp(-ds*24)*.14*np.array(P_[SH[i][3]['em']][2],np.float32)/255;hit=max(hit,1-ds/.13)
    if s.X['imp']:
        q=t-s.X['imp']
        if 0<=q<.3:hit=max(hit,1-q/.3)
    if s.X['crt'] and t-s.X['crt']<.42:F_=crtfx(F_,1-(t-s.X['crt'])/.42)
    for q in s.X['strobe'] or():
        if 0<=t-q+1e-6<2.5/FPS:l=np.clip((F_.mean(2,keepdims=True)-.10)*2.1,0,1);l=1-l*l*(3-2*l);F_=((1-l)*np.array([.52,.80,.96],np.float32)+l*np.array([.03,.05,.12],np.float32)).astype(np.float32)
    hit=max(hit,.35*f1.beat(t));F_=np.clip((F_-.010)*1.10,0,None)
    if f2.END-t<.12:F_=F_*cl((f2.END-t)/.12)
    return post(F_.astype(np.float32),n,t,hit)
def shot_port(i):return SH[i][3].get('port')
f2.frame=frame
N6=int(round(27.95*FPS))
if __name__=='__main__':
    if sys.argv[1]=='still':
        for t in map(float,sys.argv[2:]):cv2.imwrite(f'fr6/{t:05.2f}.jpg',f2.frame(int(round(t*FPS))),[1,92])
    else:
        for i in map(int,sys.argv[2:]):
            a=int(round(SH[i][0]*FPS));b=min(N6,int(round(SH[i][1]*FPS)));p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1920x1080 -r 30 -i - -c:v libx264 -preset fast -crf 12 -pix_fmt yuv420p fr6/s{i:02d}.mp4'.split(),stdin=subprocess.PIPE)
            for n in range(a,b):p.stdin.write(f2.frame(n).tobytes())
            p.stdin.close();p.wait();print(i,b-a,flush=True)
