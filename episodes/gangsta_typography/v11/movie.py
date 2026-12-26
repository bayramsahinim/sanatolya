"v11: ten moving scenes joined by objects in the picture itself. t is song time"
import sys,os,subprocess;sys.path[:0]=['v11','.']
from e11 import *
def S():return np.zeros((H,W,3),f32)+BLK
_c={}
def once(k,f):
    if k not in _c:_c[k]=f()
    return _c[k]
def spots(F,L,t,op=1.):
    "lamps out of focus: (x,y,r,colour,brightness)"
    for i,(x,y,r,c,g) in enumerate(L):
        d=disc(x,y,r,2+r*.10);F+=(d*(.75+.25*np.clip(np.hypot(wx()-x,wy()-y)/r,0,1)**4)*g*op*(.9+.1*math.sin(t*3+i*2)))[...,None]*c
# ---------------------------------------------------------------- 0 night street: i started This Gangsta
L0=[(120,210,46,RED,.55),(330,120,30,WHT,.32),(560,260,58,RED,.40),(40,520,36,WHT,.22),(760,90,26,RED,.6),(420,420,24,WHT,.25),(250,640,70,RED,.20),(690,470,34,RED,.35),(900,330,22,WHT,.4)]
def s0(t):
    F=S();F+=wall(DRED*.45,300,500,900,.1);p=60*(t-.7);spots(F,[(x+p*r/30,y,r,c,g) for x,y,r,c,g in L0],t)
    shot(F,0,t,1.40,912+10*t,-20-30*t,bg=1.,fl=60,bgl=330,rk=.45,rim=.0,redc=1.,shade=0)
    write(F,'i started',410,215,560,t,.24,1.02,script=True,mode='write',depth=5);write(F,'This',470,500,620,t,.46,1.02,col=RED,depth=12)
    return F
def s0_top(F,t):
    write(F,'Gangsta',800,770,1420,t,1.0,2.02,depth=16,mode='slam')
# ---------------------------------------------------------------- 1 blinds: and This Is The Thanks
def blinds(t):
    y=wy()+7*t;x=wx()+18*t;p=27.;v=(y/p)%1.;sl=np.clip((v-.16)*p*C.z*.8,0,1)*np.clip((.92-v)*p*C.z*.8,0,1);g=.55+.45*v
    m=np.clip(np.abs(((x+140)%520)-260)*-1+262,0,None)*0+np.clip((np.abs(((x+140)%520)-260)-13)*C.z+.5,0,1);m2=np.clip((np.abs((y-560)%760-380)-9)*C.z+.5,0,1)
    li=.30+.85*np.exp(-(((wx()-620)/760)**2+((wy()-330)/520)**2));return (sl*g*m*m2*li)[...,None]*RED*1.15+BLK*1.0
X1,Y1,Z1=912.,-90.,1.40
def s1(t,words=True):
    F=blinds(t);z=1+.03*(t-1.5)
    if words:write(F,'and',330,240,250,t,2.60,3.55,script=True,mode='write',depth=5);write(F,'This Is',560,430,800,t,2.72,3.55,depth=12);write(F,'The',560,690,470,t,3.02,3.55,depth=12)
    if C.z<9 or 1:shot(F,1,t,Z1,X1,Y1,rim=.55,fl=30,i=min(88,frno(1,t)))
    return F
def lensp():return X1+Z1*325,Y1+Z1*386
# ---------------------------------------------------------------- 2 phone rings: Thanks i get? Hello
OX,OY=1480.,800.
def s2(t,words=True):
    F=S();F+=wall(DRED*1.0,960,420,900,.10);r=np.hypot(wx()-960,wy()-420)
    for b in(3.72,4.50,4.62,4.80,4.92):
        if t>b:q=t-b;F+=(np.exp(-((r-150-1500*q)/(16+40*q))**2)*math.exp(-q*3.2)*1.1)[...,None]*RED
    shot(F,2,t,1.40,470,-90-10*(t-3.7),rim=.6,fl=90,fr=110,rk=.3)
    if words:write(F,'i get?',1590,330,440,t,3.99,4.44,script=True,mode='write',depth=5);hello(F,t)
    return F
HX,HW=960.,1420.
def hello(F,t):
    if C.z<20:write(F,'Hello',HX,OY,HW,t,4.48,9,col=WHT,depth=18,size=900)
def ocentre():
    "where the hole of the letter o really is"
    def f():
        w=word('Hello',False,900);m=np.uint8(w['m']<.5);n,l,st,ce=cv2.connectedComponentsWithStats(m);s=HW/(w['w']-60);best=None
        for j in range(1,n):
            if st[j][4]>400 and st[j][0]>w['w']*.70 and st[j][0]+st[j][2]<w['w']-30:best=j if best is None or st[j][4]>st[best][4] else best
        q=(l==best).astype(f32);d=cv2.distanceTransform(np.uint8(q),2,5);y,x=np.unravel_index(d.argmax(),d.shape);return HX+(x-w['w']/2)*s,OY+(y-w['h']/2)*s,d.max()*s,q
    return once('oc',f)
# ---------------------------------------------------------------- 3 white room: let 'em Know it's On for Life
HANDS=[(-.30,-.245),(.24,-.16)]
def s3p(t,words=True):
    "he picks up: a red room, money in both hands"
    F=wall(RED*1.02,1250,420,1000,.30);k=halft(None,1250,430,200,1150);F=F*(1-.35*k[...,None]);q=t-5.0;h=1420*(1+.035*q)+22*bt(t);cx,cy=1370,1110-h*.5+14*math.sin(t*2.2);ang=.012*math.sin(t*5.2)
    if words:write(F,'Know',455,610,820,t,5.38,6.2,depth=16)
    pic(F,'pacP',cx,cy,h,ang)
    if words:write(F,"let 'em",420,300,600,t,5.08,6.2,script=True,mode='write',depth=6)
    return F
rm=np.random.default_rng(21);MB=[(j%2,rm.uniform(-1,1),rm.uniform(-1,1),rm.uniform(0,.13),rm.uniform(0,6.28),rm.uniform(-3,3)) for j in range(46)]
def burst(F,t):
    "the notes leave his hands and fly past the camera"
    b=once('bill',bill)
    for i,(hd,a,c_,d,p,w) in enumerate(MB):
        q=t-5.50-d*.8
        if q<=0 or q>.44:continue
        u=q/.32;hx=1370+HANDS[hd][0]*1420;hy=400+HANDS[hd][1]*600;z=.35*math.exp(2.6*u);x=mix(hx,960,min(1,u*.8))+a*1050*u**1.6;y=mix(hy,540,min(1,u*.8))+c_*640*u**1.6-90*math.sin(min(1,u)*3.14)
        f=math.cos(t*9+p);sx=z;sy=max(.15,abs(f))*z;an=p+w*q*2;c,n=math.cos(an),math.sin(an);im=b.copy();im[...,:3]*=.62+.38*abs(f);M=A([[c*sx,-n*sy,0],[n*sx,c*sy,0.]]);M[:,2]=A([x,y])-M[:,:2]@A([150,65]);r=roi(M,300,130)
        if r[2]<=r[0] or r[3]<=r[1]:continue
        M[:,2]-=r[:2];r_=cv2.warpAffine(im,M,(r[2]-r[0],r[3]-r[1]));bl=int(z*3*u)|1
        if bl>2:r_=cv2.blur(r_,(bl,bl))
        Q=(slice(r[1],r[3]),slice(r[0],r[2]));F[Q]=F[Q]*(1-r_[...,3:])+r_[...,:3]
def s3w(t,words=True):
    F=full(WHT*1.02);F*=(1-.13*np.clip((wy()-760)/420,0,1)**1.5)[...,None]
    if words:
        write(F,"it's",330,175,330,t,5.94,6.50,col=BLK,script=True,mode='write',depth=0);write(F,'On',560,660,860,t,6.03,6.50,col=RED,depth=14,side=BLK)
        write(F,'for',300,190,360,t,6.42,7.7,col=BLK,script=True,mode='write',depth=0)
        if t>6.74:write(F,'Life',560,610,1080,t,6.56,7.7,col=RED,depth=14,side=BLK,mode='still')
    y=-np.interp(t,[5.9,6.5,6.56,6.9,7.6],[318,300,215,217,232])*1.30;shot(F,3,t,1.30*(1+.02*(t-6)),985,y,rim=0,shade=0,fl=60,rk=.15)
    if words and 6.50<t<=6.74:                                                    # the word itself passes in front of the lens
        u=1-(1-cl((t-6.50)/.24))**2.2;write(F,'Life',mix(2700,560,u),mix(560,610,u),mix(3300,1080,u),t,6.4,9,col=RED,depth=14,side=BLK,mode='still')
    return F
def s3(t,words=True):
    F=s3p(t,words) if t<5.80 else s3w(t,words)
    if 5.50<t<6.1 and words:burst(F,t)
    return F
# ---------------------------------------------------------------- 4 night, city lamps, sun: West Side Ride Tonight
SUN=(1330.,560.,300.)
def lamps4():
    "the lamps that are really in the footage, as circles on the screen"
    def f():
        x=cv2.imread('v11/mg/0187.png');l=x.mean(2);m=np.uint8(l>150);m[:,470:]=0;m[900:]=0;m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8));n,_,st,ce=cv2.connectedComponentsWithStats(m);o=[]
        for j in range(1,n):
            if st[j][4]>60:o.append((X4+S4*ce[j][0],Y4+S4*ce[j][1],S4*math.sqrt(st[j][4]/3.14)))
        return o
    return once('l4',f)
X4,Y4,S4=-10.,-160.,1.32
rq=np.random.default_rng(5);EX=[(x,y,r) for x,y,r in zip(rq.uniform(930,1900,26),rq.uniform(30,1000,26),rq.uniform(7,22,26)) if math.hypot(x-1330,y-560)>360]
def pl():
    def f():
        a=cv2.imread('as/palms.png',-1);return a
    return once('palms',f)
def words4(F,t):
    write(F,'West',1330,410,800,t,7.48,8.06,depth=14);write(F,'Side',1330,690,700,t,7.72,8.06,depth=14)
    write(F,'Ride',1390,560,900,t,8.06,8.42,depth=14,ang=-.05);write(F,'Tonight',1360,430,1020,t,8.42,9.75,depth=14)
def s4(t,words=True,lit=1.):
    F=S();go=ss(7.95,8.35,t)*(t-8.05)*620;dn=ss(8.30,9.2,t)*420;sx,sy,sr=SUN;sy+=dn
    sky=np.exp(-(((wx()-sx)/900)**2+((wy()-sy)/560)**2))[...,None]*DRED*.95*lit;F+=sky
    d=disc(sx,sy,sr,2.5);g=np.clip((wy()-(sy-sr))/(2*sr),0,1);sun=(1.05-.35*g)[...,None]*RED*1.12;F[:]=F*(1-d[...,None])+sun*d[...,None]
    F+=(np.exp(-np.clip(np.hypot(wx()-sx,wy()-sy)-sr,0,None)/110)*(1-d)*.55*lit)[...,None]*RED
    import mix10,west10 as Wt
    lay_=[(x,h,1000,k,p,2600.) for x,h,k,p in((-60,560,1,.55),(250,640,3,.8),(760,820,0,1.),(1500,700,2,.8),(1980,900,1,1.))];Fq=F
    if C.z==1:Wt.palms(Fq,lay_,go,1.,t)
    bk=np.clip((wy()-985)/20,0,1);F*=(1-bk*.93)[...,None]
    for x,y,r in EX:
        if y<960 or 1:F+=(disc(930+(x-930-go*(.25+r/40))%1000,y,r,2.5)*lit*.75)[...,None]*(WHT if int(r*7)%3 else RED*1.2)
    if words:words4(F,t)
    shot(F,4,t,S4,X4,Y4,bg=1.,fl=40,fr=230,rk=.35,rim=.25,shade=0,gain=1.15);return F
# ---------------------------------------------------------------- 5 car: oh Yeah let's take A Trip just Sit Back
def s5p(t,words=True):
    F=wall(RED*.95,1500,430,1050,.22);m=halft(None,1500,430,250,1150);F=F*(1-.5*m[...,None]*np.clip((wx()-1050)/400,0,1)[...,None])
    x=photo('ezB');q=t-9.6;h=1640*(1+.05*q)+14*bt(t);s=h/x.shape[0];r=warp(x,mat(560,h/2-40-40*q,s,s,0,x.shape[1],x.shape[0]))
    if r:r,Q=r;u=(gx_[Q]-C.x)/C.z;k=np.clip((1130-u)/230,0,1)**1.2;F[Q]=F[Q]*(1-k[...,None])+r[...,:3]*k[...,None]
    if words:
        write(F,'oh',1250,190,220,t,9.86,10.52,script=True,mode='write',depth=5);write(F,'Yeah',1470,430,800,t,10.0,10.56,depth=16)
        write(F,"let's take",1460,330,760,t,10.60,11.4,script=True,mode='write',depth=6)
    return F
WIN=(75.,560.)
def s5(t,words=True):
    F=wall(RED*.95,1500,430,1050,.22);m=halft(None,1500,430,250,1150);lay(F,DRED*.9,(1-m)*0+m*.0);F=F*(1-.55*m[...,None]*np.clip((wx()-1000)/500,0,1)[...,None])
    v=np.interp(t,[10.8,12.95],[262,232]);s=1.72;z=1+.0*t
    shot(F,5,t,s,-120,-s*v,bg=1.,fl=0,fr=170,rk=.3,rim=0,shade=0)
    if words:
        u=t-11.23;write(F,'A Trip',1450,520,860,t,11.23,12.06,depth=14,ang=-.10*math.exp(-max(0,u)*2.2)*math.cos(u*9))
        write(F,'just',1240,250,300,t,12.12,13,script=True,mode='write',depth=5);write(F,'Sit Back',1430,480,860,t,12.30,13,depth=14)
    return F
# ---------------------------------------------------------------- 6 light: Light don't Slip
def s6(t,words=True):
    on=(cl((t-13.08)/.05)*(1-.35*math.exp(-max(0,t-13.12)*14)*abs(math.sin(t*70)))) if t>13.08 else 0.;F=wall(DRED*.55,1250,480,900,.25)*(1-on)+wall(RED,1130,430,900,.30)*on
    d=disc(1180,430,mix(8,330,eo(13.06,13.30,t)),2.5)*on
    F[:]=F*(1-d[...,None])+d[...,None]*WHT*1.08;F+=(np.exp(-np.clip(np.hypot(wx()-1180,wy()-430)-330,0,None)/90)*(1-d)*on*.45)[...,None]*A([.45,.40,1.],f32)
    if words:write(F,'Light',1370,800,920,t,13.08,14.10,depth=12,col=BLK,side=DRED*.6)
    shot(F,6,t,1.40,-10,-120,rim=.25+.6*on,gain=.35+.65*on,rk=.3,fr=20,shade=.2)
    if words:write(F,"don't",1240,300,440,t,14.32,16,script=True,mode='write',depth=5,col=BLK if on else WHT);write(F,'Slip',1370,620,820,t,14.62,16,depth=12,col=BLK,side=DRED*.6)
    return F
# ---------------------------------------------------------------- 7 record: funky Dope Track Jump Back Strapped
def vinyl():
    import mix10 as M9
    n=1300;g=cv2.resize(M9.grooves(),(n,n),interpolation=3)[...,None]*A([1,1,1.],f32);y,x=np.mgrid[0:n,0:n].astype(f32);x=(x-n/2)/(n/2)*1.06;y=(y-n/2)/(n/2)*1.06;r=np.hypot(x,y);th=np.arctan2(y,x)
    sh=np.exp(-(np.sin(th-.95)/.16)**2)+.35*np.exp(-(np.sin(th-.95)/.45)**2);sr=np.exp(-(np.sin(th+.55)/.13)**2)
    c=(.05+.60*sh)[...,None]*g*WHT+(1.1*sr)[...,None]*g*RED+.03;a=np.clip((1-r)*n/2/1.5,0,1);lb=M9.once('label',M9.label).get(0);k=int(2*420/M9.N_*n);lb=cv2.resize(lb,(k,k),interpolation=3);return np.dstack([c*a[...,None],a]).astype(f32),lb.astype(f32)
def record(F,cx,cy,R,t,op=1.):
    v,l=once('vin',vinyl);n=v.shape[0];s=R*1.06/(n/2);r,q=warp(v,mat(cx,cy,s,s,.02*math.sin(t*9),n,n));F[q]=F[q]*(1-r[...,3:]*op)+r[...,:3]*op
    r,q=warp(l,mat(cx,cy,s,s,t*3.5,l.shape[1],l.shape[0]));F[q]=F[q]*(1-r[...,3:]*op)+r[...,:3]*op*1.25
def z7(t):return (1.0+.16*ss(15.1,16.25,t)-(.30*spring(t-16.33,2.2,6.5) if t>16.33 else 0))
def s7(t,words=True):
    z=z7(t);cz=(C.z,C.x,C.y);C.x=C.x+C.z*960*(1-z);C.y=C.y+C.z*620*(1-z);C.z*=z
    F=S();F+=wall(DRED*.9,1000,560,1000,.15);record(F,960,560,600*(1+.02*bt(t)),t)
    if words:write(F,'Jump',350,430,640,t,16.33,16.96,depth=14);write(F,'Back',1570,430,640,t,16.60,16.96,depth=14)
    x0,y0,s=505,-130,1.24;j=t-16.33
    if 0<j<.75:
        for d,g in((.10,.55),(.24,.32),(.42,.18)):
            k=1+d*(1-math.exp(-j*7))*1.6;sv=(C.z,C.x,C.y);C.x+=C.z*960*(1-k);C.y+=C.z*560*(1-k);C.z*=k;shot(F,7,t,s,x0,y0,ghost=RED*g*math.exp(-j*4.5)*1.4,shade=0);C.z,C.x,C.y=sv
    shot(F,7,t,s,x0,y0,rim=.5,fl=25,fr=25,rk=.3)
    if words:write(F,'funky',390,280,440,t,15.26,16.28,script=True,mode='write',depth=6);write(F,'Dope',385,500,470,t,15.58,16.28,depth=14);write(F,'Track',960,800,860,t,15.92,16.28,depth=16)
    C.z,C.x,C.y=cz;return F
TAPE=[(-.07,118,0),(.075,600,1),(-.05,880,0)]
def tapes(F,t):
    "straps with the word on them; they widen until everything is red"
    w=word('Strapped')
    for i,(a,y,k) in enumerate(TAPE):
        u=eo(16.96+.07*i,17.22+.07*i,t);
        if u<=0:continue
        hh=88+900*ei(17.16,17.46,t);c,s=math.cos(a),math.sin(a);X=(gx_-960)*c+(gy_-y)*s;Y=-(gx_-960)*s+(gy_-y)*c;edge=(X+1100 if k==0 else 1100-X);m=np.clip((hh-np.abs(Y))+.5,0,1)*np.clip(2200*u-edge,0,1)
        sh=G(cv2.resize(m,(W//4,H//4)),4);F*=(1-.45*cv2.resize(sh,(W,H)))[...,None];col=RED*(1.0-.12*np.clip(Y/88,-1,1)*(hh<120))[...,None];F[:]=F*(1-m[...,None])+m[...,None]*(col if i!=1 else col)
        ln=np.clip(3-np.abs(np.abs(Y)-72),0,1)*m*(1-ss(17.16,17.3,t));F[:]=F*(1-ln[...,None])+ln[...,None]*WHT
        wid=520;sc=wid/(w['w']-60)
        for j in range(-2,4):
            xx=(j*620+(t-16.9)*(260 if k==0 else -260))-300;cx,cy=960+xx*c,y+xx*s
            if abs(xx)<1500:stamp(F,w['c'],mat(cx,cy,sc,sc,a,w['w'],w['h']),WHT,(1-ss(17.2,17.34,t)),cut=m)
# ---------------------------------------------------------------- 8 fat Sack '78 'Lac Clean gangsta
def lac():
    x=np.load('v10/cut.npz')['lac'].astype(f32);l=x[...,:3]@A([.18,.50,.32],f32);o=x.copy();o[...,:3]=l[...,None]*A([1,1,1.],f32)*1.25;h,w=l.shape;o[int(.665*h):int(.81*h),int(.455*w):int(.60*w),:3]*=.42;return o
X8,Y8,Z8=-30.,-20.,1.46
rb=np.random.default_rng(8);BL=[(rb.uniform(700,1950),rb.uniform(0,1),rb.uniform(.7,1.5),rb.uniform(0,6.28),rb.uniform(-1,1)) for _ in range(34)]
def bill():
    w,h=300,130;o=np.zeros((h,w,4),f32);o[...,3]=1;c=np.ones((h,w),f32)*.96;y,x=np.mgrid[0:h,0:w];c-=.05*(np.sin(x*.9+np.sin(y*.3)*3)>.4);e=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y));c=np.where((e>7)&(e<11),.30,c);r=np.hypot((x-150)/42,(y-65)/50);c=np.where((r<1)&(r>.9),.25,c);c=np.where(r<=.9,.62+.12*np.sin(x*1.3)*np.sin(y*1.3),c)
    for q in(45,255):r=np.hypot(x-q,y-65);c=np.where((r<24)&(r>19),.3,c)
    im=Image.fromarray(np.uint8(np.clip(c,0,1)*255));d=ImageDraw.Draw(im);f=ImageFont.truetype(ROCK,34)
    for q in(45,255):d.text((q,65),'$',font=f,fill=60,anchor='mm')
    c=A(im).astype(f32)/255;o[...,:3]=c[...,None];return o
def bills(F,t,t0,col,near=False,n=34,vy=900):
    "banknotes falling and turning"
    b=once('bill',bill)
    for i,(x,q,s,p,w) in enumerate(BL[:n]):
        if (s>1.15)!=near:continue
        y=-200-q*900+vy*(t-t0)*(.7+.45*s)
        if not -160<y<1250:continue
        f=math.cos(t*(4+2*w)+p);x_=x+70*math.sin(t*2.4+p);im=b*A([col[0],col[1],col[2],1.],f32);im[...,:3]*=.55+.45*abs(f)
        sx=s*C.z;sy=max(.08,abs(f))*sx;a=w*1.2+.5*math.sin(t*2+p);c,n_=math.cos(a),math.sin(a);M=A([[c*sx,-n_*sy,0],[n_*sx,c*sy,0.]]);M[:,2]=A([C.z*x_+C.x,C.z*y+C.y])-M[:,:2]@A([150,65]);r=roi(M,300,130)
        if r[2]<=r[0] or r[3]<=r[1]:continue
        M[:,2]-=r[:2];r_=cv2.warpAffine(im,M,(r[2]-r[0],r[3]-r[1]));Q=(slice(r[1],r[3]),slice(r[0],r[2]));F[Q]=F[Q]*(1-r_[...,3:])+r_[...,:3]
def s8(t,words=True):
    cz=(C.z,C.x,C.y);h=t-17.2;F=full(RED);m=halft(None,1400,300,200,1300);F=F*(1-.42*m[...,None]);
    if words:
        if t<19.3:bills(F,t,17.95,WHT)
        write(F,'fat',1190,250,400,t,17.88,18.98,script=True,mode='write',depth=5);write(F,'Sack',1385,540,850,t,18.18,18.98,depth=16)
    w=ss(18.80,19.16,t)                                                            # his own hand sweeps the night in, with the car
    if w>0:
        N=S();N+=wall(DRED*1.1,1400,620,800,.12);hz=np.exp(-((wy()-800)/40)**2)[...,None]*RED*.35;N+=hz;ground=np.clip((wy()-840)/6,0,1);N*=(1-.5*ground)[...,None]
        cw=once('lac',lac);cx=1450+900*(1-eo(18.92,19.5,t));s=1330/cw.shape[1];hh=cw.shape[0]*s;CY=905-.36*hh;q_=np.exp(-(((wx()-cx)/560)**2+((wy()-912)/26)**2));N*=(1-.9*q_)[...,None];r=warp(cw,mat(cx,CY+5*math.sin(t*9)*math.exp(-max(0,t-19.5)*2),s,s,-.02*math.exp(-max(0,t-19.4)*4)*math.cos((t-19.4)*14),cw.shape[1],cw.shape[0]))
        if r:r,q=r;N[q]=N[q]*(1-r[...,3:])+r[...,:3]
        for u_,v_,g_ in((-.255,-.04,1.),(.26,.085,.8)):
            hx,hy=cx+u_*1330,CY+v_*hh;dd=np.hypot(wx()-hx,wy()-hy);N+=((np.exp(-(dd/60)**1.2)*.8+np.exp(-((wy()-hy)/9)**2-((wx()-hx)/330)**2)*.45)*g_*(1+.4*bt(t))*ss(18.9,19.3,t))[...,None]*A([1.,.93,.95],f32)
        if words:write(N,"'78",1190,190,400,t,19.10,20.44,depth=14,col=RED);write(N,"'Lac",1620,190,460,t,19.62,20.44,depth=14)
        cl_=ss(20.44,20.86,t)                                                      # one wipe leaves everything clean
        if cl_>0:
            e=(wx()+.35*wy())-mix(500,2500,cl_);k=np.clip(-e/3+.5,0,1);CL=full(WHT*1.02);r=warp(cw,mat(1450,CY,s,s,0,cw.shape[1],cw.shape[0]))
            if r:r,q=r;f=1-ss(20.80,21.0,t);CL[q]=CL[q]*(1-r[...,3:]*f)+np.clip(r[...,:3]*1.35,0,1.05)*f
            if words:write(CL,'Clean',1420,190,820,t,20.44,21.0,col=RED,side=BLK,depth=14,mode='cut')
            N=N*(1-k[...,None])+CL*k[...,None];N+=(np.exp(-(e/26)**2)*(1-cl_))[...,None]*WHT
        e=wx()-mix(1980,-120,w)+140*np.sin(wy()/330.);k=np.clip(e/40+.5,0,1)[...,None];F=F*(1-k)+N*k if w<1 else N
    up=1-eo(17.36,17.60,t)
    shot(F,8,max(t,17.36),Z8,X8,Y8+900*up,rim=.4*(1-ss(20.5,20.9,t)),fr=60,rk=.3,shade=.3*(1-ss(20.4,20.8,t)))
    if words and t<19.3:bills(F,t,18.40,WHT,True,n=22)
    return F
# ---------------------------------------------------------------- 9 gangsta Lean i got Green
Z9=1.30;X9=960-Z9*430;Y9=-60.
def lean(t):return -.135*spring(t-21.52,1.7,5.) if t>21.52 else 0.
def s9(t,words=True):
    F=full(WHT*1.02);g=spring(t-22.02,2,7);
    if words:
        write(F,'gangsta',420,240,600,t,21.10,21.50,col=BLK,script=True,mode='write',depth=0);write(F,'i got',400,240,420,t,21.94,23.2,col=BLK,script=True,mode='write',depth=0)
    if t>21.95:bills(F,t,21.98,A([.50,.80,.46],f32),False,vy=1100)
    shot(F,9,t,Z9,X9,Y9,rim=0,fl=40,fr=40,rk=.25,shade=.22)
    if t>21.95:bills(F,t,21.98,A([.50,.80,.46],f32),True,n=16,vy=1100)
    if words:write(F,'Lean',960,735,980,t,21.52,21.92,col=RED,side=BLK,depth=16);write(F,'Green',960+320*ss(E0,23.0,t)*0,800,1180,t,22.02,22.50,col=GRN,side=BLK,depth=16)
    a=lean(t)
    if abs(a)>.002:c,s=math.cos(a)*1.0,math.sin(a);z=1+abs(a)*.62;M=f32([[c*z,-s*z,0],[s*z,c*z,0]]);M[:,2]=A([960,700])-M[:,:2]@A([960,700]);F=cv2.warpAffine(F,M,(W,H),borderMode=cv2.BORDER_REPLICATE)
    return F
# ---------------------------------------------------------------- ending: three panels -> the word -> the record -> the first lamp
def panel(kind,t):
    "one tall picture 720 wide, drawn in the middle of the screen (x 600..1320)"
    sv=(C.z,C.x,C.y);look();b=1+.05*bt(t,7.);C.z=b;C.x=960*(1-b);C.y=620*(1-b);q=t-kind[2];sl=22*q
    k,bg=kind[0],kind[1];F=full({'r':RED,'k':BLK*1.5,'w':WHT*1.0}[bg])
    if bg=='r':F*=(1-.40*halft(None,960,250,100,900))[...,None]
    if bg=='k':F+=wall(DRED*.9,960,420,620,.05)
    if isinstance(k,int):
        s,x0,y0,t0=kind[3];shot(F,k,t0+(t-kind[2])*.7,s,x0,y0-sl*.4,rim=0 if bg=='w' else .45,rk=.25,shade=.2)
    else:h,cx,cy=kind[3];pic(F,k,cx,cy-sl*.5,h*(1+.02*q))
    C.z,C.x,C.y=sv;return F
E0=22.48;K=[23.04,23.66,24.32,24.95,25.62,26.24,26.885]
def g9(t):F=s9(t);return F
PL=[ # what each third shows, from when: left Cube, middle Pac, right Eazy
 [(1,'r',23.04,(1.36,960-1.36*350,-110,1.75)),('cubeA','k',24.95,(1230,1000,575)),('cubeB','w',25.62,(1010,1075,600))],
 [(3,'w',23.04,(1.22,960-1.22*360,-1.22*262,6.62)),('pacA','r',24.32,(1230,960,520)),('pacB','k',25.62,(1060,945,580))],
 [('g','w',0,None),('ezA','k',23.66,(1130,960,600)),('ezC','r',25.62,(1020,1000,600))]]
def tri(t):
    "the three of them, each in his own picture"
    F=wall(DRED*1.2,480,500,700,.25);F+=(halft(None,480,500,100,900)*.25)[...,None]*RED;u=ss(E0,23.02,t);ed=[0,640,1280,1920]
    for i in range(3):
        ks=[k for k in PL[i] if t>=k[2]-(.30 if k is PL[i][0] else .06)]
        if not ks:continue
        k=ks[-1];q=t-k[2];x0,x1=ed[i],ed[i+1]
        def content(k):
            if k[0]=='g':return s9(min(t,23.35))
            return panel(k,t)
        P=content(k)
        if k[0]=='g':
            x0=int(round(mix(0,1280,u)));cx=960;src=P;sx=int(cx-(x1-x0)/2);F[:,x0:x1]=src[:,sx:sx+x1-x0];continue
        c=P[:,640:1280]
        if len(ks)==1:                                                            # enters whole: from above, or from below
            e=1-ss(k[2]-.30,k[2]+.03,t)**.8;d=int(1080*e)*(-1 if i==1 else 1);c=np.roll(c,d,0) if 0 else c;o=F[:,x0:x1]
            if d<0:o[:H+d]=c[-d:]
            elif d>0:o[d:]=c[:H-d]
            else:o[:]=c
        else:                                                                     # turns over like a shutter, on the beat
            e=ss(k[2]-.06,k[2]+.16,t);old=content(ks[-2])[:,640:1280];n=6;h=H//n
            for j in range(n):
                a=cl(e*1.35-.06*j)*math.pi;z=abs(math.cos(a));s_=(old if a<math.pi/2 else c)[j*h:(j+1)*h];hh=max(1,int(round(h*z)));y=j*h+(h-hh)//2;F[j*h:(j+1)*h,x0:x1]=BLK;F[y:y+hh,x0:x1]=cv2.resize(s_,(640,hh),interpolation=3 if hh<h else 1)*(.35+.65*z)
    for x in(640,1280):
        k=np.clip(6-np.abs(gx_-x),0,1)*ss(22.9,23.04,t);F[:]=F*(1-k[...,None])+k[...,None]*BLK
    return F
def gmask():
    w=word('Gangsta',False,900);return w
def end(t):
    "the pictures were inside the letters all along; then the record, then one lamp"
    if t<26.20:return tri(t)
    P=tri(min(t,26.9));u=ss(26.20,26.86,t);zz=math.exp(math.log(30.)*(1-u));w=gmask();wid=1560.;s=wid/(w['w']-60)
    hit=t-26.885;p=1+.10*math.exp(-max(0,hit)*8)*(hit>0)-.03*cl(max(0,hit));ax,ay=gp();look(1.)
    bg=S();q=ss(26.3,26.9,t)
    bg+=wall(DRED*1.0,960,540,900,.12)*q;record(bg,960,540,500*(.82+.18*q)*p,t,q)
    M=mat(960,560,s*p,s*p,0,w['w'],w['h']);Z=A([[zz,0,(960-ax)*u*0+ (1-zz)*ax],[0,zz,(1-zz)*ay]]);M3=Z@np.vstack([M,[0,0,1]])
    m=np.zeros((H,W),f32);r=warp(w['m'],M3)
    if r:m[r[1]]=r[0]
    m=np.maximum(m,1-ss(26.20,26.32,t))
    sd=np.zeros((H,W),f32);M4=M3.copy();M4[:,2]+=[8*zz**.3,16*zz**.3];r=warp(w['m'],M4)
    if r:sd[r[1]]=r[0]
    F=bg*(1-.85*np.maximum(sd,G(m,14)*.8)[...,None])
    c=P if hit<0 else P*(1-ss(0,.12,hit))+full(WHT)*ss(0,.12,hit)
    F=F*(1-m[...,None])+c*m[...,None]
    if hit>0:rr=np.hypot(gx_-960,gy_-540);F+=(np.exp(-((rr-1900*hit)/70)**2)*math.exp(-hit*5)*.9)[...,None]*RED
    e=ei(27.32,27.86,t)                                                            # closes to the lamp the film began with
    if e>0:
        lx,ly=mix(960,LMP[0],e),mix(540,LMP[1],e);R=mix(1150,LMP[2],1-(1-e)**1.0);look();d=disc(lx,ly,R,2+R*.02);F=F*d[...,None]+BLK*(1-d[...,None]);w_=ss(27.62,27.84,t);F=F*(1-(w_*d)[...,None])+(w_*d)[...,None]*WHT;F+=(np.exp(-np.clip(np.hypot(gx_-lx,gy_-ly)-R,0,None)/40)*(1-d)*w_*.5)[...,None]*WHT
    return F
def gp():
    "the thickest place of the letters near the middle"
    def f():
        w=gmask();d=cv2.distanceTransform(np.uint8(w['m']>.5),2,5);y,x=np.mgrid[0:w['h'],0:w['w']];d=d-np.abs(x-w['w']*.5)*.02;j,i=np.unravel_index(d.argmax(),d.shape);s=1560./(w['w']-60);return 960+(i-w['w']/2)*s,560+(j-w['h']/2)*s
    return once('gp',f)
LMP=(330.,120.,30.)
# ---------------------------------------------------------------- joints
def slats(FA,FB,u):
    "the night folds up like the blinds it turns into"
    F=np.zeros((H,W,3),f32)+BLK;n=12;h=H//n
    for j in range(n):
        a=cl(u*1.5-.5*j/(n-1));a=a*a*(3-2*a)*math.pi;z=abs(math.cos(a));s=(FA if a<math.pi/2 else FB)[j*h:(j+1)*h];hh=int(round(h*z))
        if hh<1:continue
        y=j*h+(h-hh)//2;F[y:y+hh]=cv2.resize(s,(W,hh),interpolation=3 if hh<h else 1)*(.4+.6*z)+RED*.25*(1-z)
    return F
def nest(outer,inner,t,a,b,px,py,rx,ry,Zm):
    "fly into a hole of the outer picture; the next picture was inside it from the start"
    u=cl((t-a)/(b-a));u=u*u*(3-2*u);u=u**1.25;z=math.exp(math.log(Zm)*u);cx,cy=mix(px,960,u),mix(py,540,u)
    look(z,px,py,cx,cy);F=outer(t);d=np.hypot((gx_-cx)/(rx*z),(gy_-cy)/(ry*z)) if ry else None;look(z/Zm,960,540,cx,cy);I=inner(t);look();return F,I,d,u,z,cx,cy
def film(t):
    look()
    if t<1.36:F=s0(t);s0_top(F,t);return F
    if t<1.78:F=slats(s0(t),s1(t),cl((t-1.36)/.42));s0_top(F,t);return F
    if t<3.36:F=s1(t);s0_top(F,t);return F
    if t<3.86:
        px,py=lensp();F,I,d,u,z,cx,cy=nest(s1,s2,t,3.36,3.86,px,py,92,58,17.);m=np.clip((1-d)*8/1,0,1)*ss(.12,.5,u);I=I*(.35+.65*u);F=F*(1-m[...,None])+I*m[...,None]
        write(F,'Thanks',960,800,1360,t,3.68,4.36,depth=16);return F
    if t<4.80:F=s2(t);write(F,'Thanks',960,800,1360,t,3.68,4.36,depth=16);return F
    if t<5.20:
        ox,oy,r,q=ocentre();Zm=1150/r;F,I,_,u,z,cx,cy=nest(s2,s3,t,4.80,5.20,ox,oy,1,0,Zm);w=word('Hello',False,900);s=HW/(w['w']-60);look(z,ox,oy,cx,cy);m=np.zeros((H,W),f32);r_=warp(q,mat(HX,OY,s,s,0,w['w'],w['h']));look()
        if r_:m[r_[1]]=r_[0]
        m*=ss(.0,.10,u);F=F*(1-m[...,None])+I*m[...,None];return F
    if t<7.08:return s3(t)
    if t<7.60:
        u=(t-7.08)/.52;A_=s3(t);B=s4(t,words=False,lit=ss(.55,1,u));L=[(x,y,r) for x,y,r in lamps4()]+[(x,y,r) for x,y,r in EX];m=np.zeros((H,W),f32);sx,sy,sr=SUN
        L=[(sx,sy,sr,0)]+[(x,y,r,.03+.12*((i*7)%5)/5) for i,(x,y,r) in enumerate(L)]
        for x,y,r,dl in L:
            e=ss(dl,.80+dl,u);R=math.exp(mix(math.log(1700 if r>100 else 520),math.log(r),e));X=mix(960 if r>100 else x,x,e);Y=mix(540 if r>100 else y,y,e);m=np.maximum(m,disc(X,Y,R,2.5))
        ds=disc(mix(960,sx,ss(0,.8,u)),mix(540,sy,ss(0,.8,u)),math.exp(mix(math.log(1700),math.log(sr),ss(0,.8,u))),2.5);w=ss(.42,.86,u);fade=1-ss(.80,1.,u)
        In=A_*(1-w)+(ds[...,None]*RED*1.05+(1-ds[...,None])*WHT)*w;m=m*fade;F=B*(1-m[...,None])+In*m[...,None];words4(F,t);return F
    if t<9.44:return s4(t)
    if t<9.84:F=slide(s4,s5p,t,9.44,9.84);return F
    if t<10.86:return s5p(t)
    if t<11.30:
        px,py=WIN;F,I,d,u,z,cx,cy=nest(s5p,s5,t,10.86,11.30,px,py,80,150,17.);m=np.clip((1-d)*7,0,1)*ss(.08,.45,u);I=I*(.3+.7*u);return F*(1-m[...,None])+I*m[...,None]
    if t<12.52:return s5(t)
    if t<12.96:return roll(s5(t),s6(t),ss(12.52,12.96,t))
    if t<14.64:return s6(t)
    if t<15.06:return slip(s6(t),s7(t),t)
    if t<17.40:F=s7(t);tapes(F,t);return F
    if t<20.90:return s8(t)
    if t<21.26:
        # both pictures share his glasses: the camera simply pulls back
        u=ss(20.90,21.26,t);z=math.exp(math.log(R89)*u);gx,gy=mix(X8+Z8*355,X9+Z9*485,u),mix(Y8+Z8*335,Y9+Z9*300,u);look(z,X8+Z8*355,Y8+Z8*335,gx,gy);A_=s8(t);look(z/R89,X9+Z9*485,Y9+Z9*300,gx,gy);B=s9(t);look();w=ss(20.98,21.16,t);return A_*(1-w)+B*w
    if t<E0:return s9(t)
    return end(t)
R89=Z9*230/(Z8*365)
def slide(fa,fb,t,a,b,k=9):
    "a whip of the camera along the street"
    X=np.concatenate([fa(t),fb(t)],1);o=0;e=lambda q:ss(a,b,q)
    for j in range(k):
        x=e(t+j/k/FPS*.6)*W;i=int(x);f=x-i;i=min(i,W);o=o+(X[:,i:i+W]*(1-f)+(X[:,min(i+1,W):min(i+1,W)+W])*f)
    F=o/k;v=(e(t+.02)-e(t-.02))/.04*W/FPS*.5
    if v>12:F=cv2.blur(F,(int(v)|1,1))
    return F
def roll(FA,FB,u):
    "sit back: the picture leans away and the next one comes down over it"
    o=np.zeros((H,W,3),f32)+BLK;f=1500.;a=u*math.pi/2;h=H/2
    def pt(x,y,z):zz=f+z;return (960+x*f/zz,540+y*f/zz)
    def face(a):                                                                  # cube face turned by a, middle of the cube h behind the screen
        P=[]
        for x,y in((-960,-h),(960,-h),(960,h),(-960,h)):Y=y*math.cos(a)+h*math.sin(a);Z_=h-h*math.cos(a)+y*math.sin(a);P.append(pt(x,Y,Z_))
        return f32(P)
    src=f32([[0,0],[W,0],[W,H],[0,H]])
    for im,an in((FA,a),(FB,a-math.pi/2)):
        c=math.cos(an)
        if c<=.02:continue
        M=cv2.getPerspectiveTransform(src,face(an));r=cv2.warpPerspective(im,M,(W,H));m=cv2.warpPerspective(np.ones((H,W),f32),M,(W,H))[...,None];o=o*(1-m)+r*(.35+.65*c)
    return o
def slip(FA,FB,t,k=14):
    "loses its footing: the picture turns and falls, the next one hangs on to it"
    T=np.concatenate([FB,FA],0);o=0
    for j in range(k):
        q=t+j/k/FPS*.7;u=cl((q-14.64)/.42);e=u**2.2*(1+.0)if u<1 else 1;e=u*u*(3-2*u)*(1-(1-u)*.35);a=math.radians(17)*math.sin(math.pi*u)**1.2;z=1+.32*math.sin(math.pi*u);y=1620-1080*e;c,s=math.cos(a)*z,math.sin(a)*z;M=f32([[c,-s,0],[s,c,0]]);M[:,2]=A([960,540])-M[:,:2]@A([960,y]);o=o+cv2.warpAffine(T,M,(W,H),borderMode=cv2.BORDER_REFLECT)
    return o/k
def frame(n):
    t=n/FPS;m=1
    for a,b,k in((3.40,3.90,8),(4.80,5.22,8),(5.56,6.08,4),(6.5,6.76,8),(10.86,11.32,8),(20.9,21.28,6),(16.32,16.46,3),(26.2,26.88,6),(17.1,17.42,2),(22.48,23.05,8)):
        if a<=t<b:m=k
    F=sum(film(t+j/m/FPS*.55) for j in range(m))/m;return post(F,n)
N=int(27.92*FPS)
if __name__=='__main__':
    if sys.argv[1]=='s':
        for a in map(float,sys.argv[2:]):cv2.imwrite(f'v11/st/{a:05.2f}.jpg',frame(int(round(a*FPS))),[1,92])
    else:
        a,b=int(sys.argv[2]),min(N,int(sys.argv[3]));p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -crf 13 -pix_fmt yuv420p v11/p{a:04d}.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(a,b):p.stdin.write(frame(n).tobytes())
        p.stdin.close();p.wait()
