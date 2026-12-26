"v12: everything happens in one white room and every word that is sung is written. t is song time"
import sys,os,subprocess;sys.path[:0]=['v11','.']
from e11 import *
_c={}
def once(k,f):
    if k not in _c:_c[k]=f()
    return _c[k]
def room(g=1.):
    F=full(WHT*1.02*g);F*=(1-.13*np.clip((wy()-760)/420,0,1)**1.5)[...,None];return F
def red(F,txt,cx,cy,wid,t,t0,t1,**k):return write(F,txt,cx,cy,wid,t,t0,t1,**{**dict(col=RED,side=BLK,depth=14),**k})
def blk(F,txt,cx,cy,wid,t,t0,t1,**k):return write(F,txt,cx,cy,wid,t,t0,t1,**{**dict(col=BLK,side=RED,depth=9),**k})
def line(F,parts,cx,cy,wid,t,t1,col=BLK,ang=0.):
    "handwriting: every word is written at the moment it is sung"
    if t<parts[0][1]-.03 or t>t1+.12:return
    txt=' '.join(p[0] for p in parts);w=word(txt,True);f=ImageFont.truetype(KAU,520);T=f.getlength(txt);x=[f.getlength(' '.join(p[0] for p in parts[:i])+(' ' if i else ''))/T for i in range(len(parts))]+[1.03];rv=0
    for i,(q,a) in enumerate(parts):rv=max(rv,x[i]+(x[i+1]-x[i])*ss(a-.04,a+.13,t)) if t>=a-.04 else rv
    k=np.clip((rv*(w['w']-60)+30-np.arange(w['w'],dtype=f32))/26+.5,0,1)[None];s=wid/(w['w']-60);stamp(F,w['m']*k,mat(cx,cy,s,s,ang,w['w'],w['h']),col,1-ss(t1,t1+.12,t))
OX,OY=1480.,800.;HX,HW=960.,1420.
HANDS=[(-.30,-.245),(.24,-.16)]
def ocentre():
    "where the hole of the letter o really is"
    def f():
        w=word('Hello',False,900);m=np.uint8(w['m']<.5);n,l,st,ce=cv2.connectedComponentsWithStats(m);s=HW/(w['w']-60);best=None
        for j in range(1,n):
            if st[j][4]>400 and st[j][0]>w['w']*.70 and st[j][0]+st[j][2]<w['w']-30:best=j if best is None or st[j][4]>st[best][4] else best
        q=(l==best).astype(f32);d=cv2.distanceTransform(np.uint8(q),2,5);y,x=np.unravel_index(d.argmax(),d.shape);return HX+(x-w['w']/2)*s,OY+(y-w['h']/2)*s,d.max()*s,q
    return once('oc',f)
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
rm=np.random.default_rng(21);MB=[(j%2,rm.uniform(-1,1),rm.uniform(-1,1),rm.uniform(0,.13),rm.uniform(0,6.28),rm.uniform(-3,3)) for j in range(46)]
rb=np.random.default_rng(8);BL=[(rb.uniform(700,1950),rb.uniform(0,1),rb.uniform(.7,1.5),rb.uniform(0,6.28),rb.uniform(-1,1)) for _ in range(34)]
def vinyl():
    import mix10 as M9
    n=1300;g=cv2.resize(M9.grooves(),(n,n),interpolation=3)[...,None]*A([1,1,1.],f32);y,x=np.mgrid[0:n,0:n].astype(f32);x=(x-n/2)/(n/2)*1.06;y=(y-n/2)/(n/2)*1.06;r=np.hypot(x,y);th=np.arctan2(y,x)
    sh=np.exp(-(np.sin(th-.95)/.16)**2)+.35*np.exp(-(np.sin(th-.95)/.45)**2);sr=np.exp(-(np.sin(th+.55)/.13)**2)
    c=(.05+.60*sh)[...,None]*g*WHT+(1.1*sr)[...,None]*g*RED+.03;a=np.clip((1-r)*n/2/1.5,0,1);lb=M9.once('label',M9.label).get(0);k=int(2*420/M9.N_*n);lb=cv2.resize(lb,(k,k),interpolation=3);return np.dstack([c*a[...,None],a]).astype(f32),lb.astype(f32)
def record(F,cx,cy,R,t,op=1.):
    v,l=once('vin',vinyl);n=v.shape[0];s=R*1.06/(n/2);r,q=warp(v,mat(cx,cy,s,s,.02*math.sin(t*9),n,n));F[q]=F[q]*(1-r[...,3:]*op)+r[...,:3]*op
    r,q=warp(l,mat(cx,cy,s,s,t*3.5,l.shape[1],l.shape[0]));F[q]=F[q]*(1-r[...,3:]*op)+r[...,:3]*op*1.25
def bill():
    w,h=300,130;o=np.zeros((h,w,4),f32);o[...,3]=1;c=np.ones((h,w),f32)*.96;y,x=np.mgrid[0:h,0:w];c-=.05*(np.sin(x*.9+np.sin(y*.3)*3)>.4);e=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y));c=np.where((e>7)&(e<11),.30,c);r=np.hypot((x-150)/42,(y-65)/50);c=np.where((r<1)&(r>.9),.25,c);c=np.where(r<=.9,.62+.12*np.sin(x*1.3)*np.sin(y*1.3),c)
    for q in(45,255):r=np.hypot(x-q,y-65);c=np.where((r<24)&(r>19),.3,c)
    im=Image.fromarray(np.uint8(np.clip(c,0,1)*255));d=ImageDraw.Draw(im);f=ImageFont.truetype(ROCK,34)
    for q in(45,255):d.text((q,65),'$',font=f,fill=60,anchor='mm')
    c=A(im).astype(f32)/255;o[...,:3]=c[...,None];return o
def bills(F,t,t0,col,near=False,n=34,vy=900,qm=2):
    "banknotes falling and turning"
    b=once('bill',bill)
    for i,(x,q,s,p,w) in enumerate(BL[:n]):
        if (s>1.15)!=near or q>qm:continue
        y=-200-q*900+vy*(t-t0)*(.7+.45*s)
        if not -160<y<1250:continue
        f=math.cos(t*(4+2*w)+p);x_=x+70*math.sin(t*2.4+p);im=b*A([col[0],col[1],col[2],1.],f32);im[...,:3]*=.55+.45*abs(f)
        sx=s*C.z;sy=max(.08,abs(f))*sx;a=w*1.2+.5*math.sin(t*2+p);c,n_=math.cos(a),math.sin(a);M=A([[c*sx,-n_*sy,0],[n_*sx,c*sy,0.]]);M[:,2]=A([C.z*x_+C.x,C.z*y+C.y])-M[:,:2]@A([150,65]);r=roi(M,300,130)
        if r[2]<=r[0] or r[3]<=r[1]:continue
        M[:,2]-=r[:2];r_=cv2.warpAffine(im,M,(r[2]-r[0],r[3]-r[1]));Q=(slice(r[1],r[3]),slice(r[0],r[2]));F[Q]=F[Q]*(1-r_[...,3:])+r_[...,:3]
def gmask():
    w=word('Gangsta',False,900);return w
def gp():
    "the thickest place of the letters near the middle"
    def f():
        w=gmask();d=cv2.distanceTransform(np.uint8(w['m']>.5),2,5);y,x=np.mgrid[0:w['h'],0:w['w']];d=d-np.abs(x-w['w']*.5)*.02;j,i=np.unravel_index(d.argmax(),d.shape);s=1560./(w['w']-60);return 960+(i-w['w']/2)*s,560+(j-w['h']/2)*s
    return once('gp',f)
def nest(outer,inner,t,a,b,px,py,rx,ry,Zm):
    "fly into a hole of the outer picture; the next picture was inside it from the start"
    u=cl((t-a)/(b-a));u=u*u*(3-2*u);u=u**1.25;z=math.exp(math.log(Zm)*u);cx,cy=mix(px,960,u),mix(py,540,u)
    look(z,px,py,cx,cy);F=outer(t);d=np.hypot((gx_-cx)/(rx*z),(gy_-cy)/(ry*z)) if ry else None;look(z/Zm,960,540,cx,cy);I=inner(t);look();return F,I,d,u,z,cx,cy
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
def sun(F,x,y,r,soft=2.5,op=1.):
    if r<=0:return np.zeros((H,W),f32)
    d=disc(x,y,r,soft)*op;g=np.clip((wy()-(y-r))/(2*r),0,1);F[:]=F*(1-d[...,None])+(d*(1.10-.25*g))[...,None]*RED*1.08;return d
# ---------------------------------------------------------------- Cube
def s0(t):
    F=room();shot(F,0,t,1.40,905+10*t,-20-30*t,fl=30,rk=.15,rim=0,shade=.18)
    line(F,[('i',.16),('started',.28)],420,230,620,t,.90);blk(F,'This',500,520,660,t,.62,.90,col=BLK);return F
def s0_top(F,t):red(F,'Gangsta',800,770,1420,t,.92,1.48,depth=16)
X1,Y1,Z1=912.,-90.,1.40
def s1(t,words=True):
    F=room();y=wy()+7*t;p=54.;v=(y/p)%1.;sl=np.clip((.20-v)*p*C.z*.8,0,1)*np.clip(v*p*C.z*.8,0,1);x=wx()+18*t;m=np.clip((9-np.abs((x+140)%520-260))*C.z+.5,0,1);op=1-.0*t;F*=(1-(.16*sl+.22*m*(1-sl))*op)[...,None]
    if words:red(F,'Shit',480,560,780,t,1.50,2.34);line(F,[('and',2.38)],300,200,300,t,3.6);blk(F,'This',420,430,560,t,2.56,3.6);line(F,[('the',2.80)],790,640,230,t,3.6)
    shot(F,1,t,Z1,X1,Y1,rim=0,fl=10,shade=.2,rk=.15,i=min(88,frno(1,t)))
    if words:red(F,"Motherfuckin'",760,850,1420,t,2.94,3.6,depth=14)
    return F
def lensp():return X1+Z1*325,Y1+Z1*386
def s2(t,words=True):
    F=room();r=np.hypot(wx()-960,wy()-420)
    for b in(3.72,4.50,4.62,4.80,4.92):                                             # the telephone rings
        if t>b:q=t-b;k=(np.exp(-((r-250-1500*q)/(12+30*q))**2)*math.exp(-q*3.0))[...,None];F[:]=F*(1-k)+k*RED
    shot(F,2,t,1.40,470,-90-10*(t-3.7),rim=0,fl=40,fr=50,rk=.15,shade=.2)
    if words:line(F,[('i',3.98),('get?',4.12)],1590,330,440,t,4.42);hello(F,t)
    return F
def hello(F,t):
    if C.z<20:red(F,'Hello',HX,OY,HW,t,4.48,9,depth=18,size=900)
def thanks(F,t):red(F,'Thanks',960,800,1360,t,3.70,4.36,depth=16)
# ---------------------------------------------------------------- 2Pac
def tapeim():
    "a strip of red tape with torn ends"
    w,h=900,250;y,x=np.mgrid[0:h,0:w].astype(f32);g=np.random.default_rng(4);e=[np.repeat(g.uniform(0,34,25),10)[:h],np.repeat(g.uniform(0,34,25),10)[:h]];e=[np.convolve(np.pad(q,8,'edge'),np.ones(9)/9,'same')[8:-8] for q in e]
    a=np.clip(x-8-e[0][:,None],0,1)*np.clip(w-8-e[1][:,None]-x,0,1)*np.clip(y-6,0,1)*np.clip(h-6-y,0,1);n=cv2.resize(g.normal(size=(h//2,w//6)).astype(f32),(w,h));c=(1.0+.045*n-.10*np.exp(-((y-10)/9)**2)-.12*np.exp(-((y-h+10)/9)**2))[...,None]*RED*1.05
    return np.dstack([c*a[...,None],a]).astype(f32)
def tape(F,cx,cy,wid,ang,txt='',op=1.,dark=False):
    im=once('tape',tapeim)
    if dark:im=once('tapek',lambda:np.dstack([im[...,2:3]*A([.05,.045,.055],f32),im[...,3]]))
    s=wid/900.
    q=warp(im[...,3],mat(cx+5,cy+12,s,s,ang,900,250))
    if q:q,Q=q;F[Q]=F[Q]*(1-.35*op*cv2.GaussianBlur(q,(0,0),5)[...,None])
    q=warp(im,mat(cx,cy,s,s,ang,900,250))
    if not q:return
    q,Q=q;F[Q]=F[Q]*(1-q[...,3:]*op)+q[...,:3]*op
    if txt:w=word(txt,False,360);k=min(.70*250*s/(w['h']-60),.78*wid/(w['w']-60));stamp(F,w['c'],mat(cx,cy,k,k,ang,w['w'],w['h']),WHT,op)
FU=([128,129,131,132,133,134,135,136,137,138,142,143,145,146,147,148,149,151,161,165,169],[332,300,300,308,332,352,372,392,408,416,420,412,388,364,342,323,309,301,360,371,360])
def eyes(i):
    "where the strip belongs in the clip"
    return .6*float(np.interp(i,*FU))+.4*365,float(np.interp(i,[128,133,145,147,152,161,165,167,169],[628,630,626,644,648,632,626,642,642]))
def s3(t,words=True):
    "Hit 'Em Up room: one take, hands and rings; the strip carries the words that are sung"
    F=room();a=t<6.10;u=ss(5.42,5.70,t);sc=2.70*(1.30/2.70)**u;x0=mix(-8,985,(2.70-sc)/1.40)
    if a:i=min(150,max(128,int(round((t-.06)*25+1))));y=mix(490-2.70*632,-418*1.30,(2.70-sc)/1.40)+6*math.sin(t*4)
    else:i=float(np.interp(t,[6.10,6.38,6.56,6.561,7.1,7.6],[155,158,157,178,181,182]));y=-np.interp(t,[6.10,6.5,6.56,6.9,7.6],[318,300,215,217,232])*1.30
    s=sc*(1+.025*bt(t)*(t<6.1));x0-=(s-sc)*365*(1-u);y-=(s-sc)*632
    if words:
        blk(F,'N****s',440,330,740,t,5.54,6.02,depth=12)
        line(F,[("it's",6.02)],330,175,330,t,6.38);red(F,'On',560,660,860,t,6.14,6.46);line(F,[('for',6.40)],300,190,360,t,6.86)
        if t>6.74:red(F,'Life',560,610,1080,t,6.56,6.88,mode='still')
        line(F,[("don't",6.90)],360,190,480,t,7.44);blk(F,'let',420,520,560,t,7.10,7.44);line(F,[('the',7.32)],640,820,360,t,7.44)
    shot(F,3,t,s,x0,y+1500*ei(7.16,7.52,t),rim=0,shade=0,fl=60*u,fr=0,rk=.15,i=i)
    if t<6.26:                                                                    # stuck on for the first line, torn off at "On"
        e,v=eyes(i if a else 150);o=ei(6.08,6.26,t);tx='' if t>5.52 else 'them' if t>=5.32 else 'let' if t>=5.17 else 'i';p=0 if t<5.16 else math.exp(-(t-(5.32 if t>=5.32 else 5.17))*16)*.10*(t<5.6)
        ty=y+s*v if a else -418*1.30+s*648;tape(F,x0+s*e+1500*o,ty-420*o,s*400*(1+p),-.055+.9*o,tx)
    if words:red(F,'Know',470,720,860,t,5.78,6.02,depth=16)
    if words and 6.50<t<=6.74:                                                    # the word itself passes in front of the lens
        u=1-(1-cl((t-6.50)/.24))**2.2;write(F,'Life',mix(2700,560,u),mix(560,610,u),mix(3300,1080,u),t,6.4,9,col=RED,depth=14,side=BLK,mode='still')
    return F
SUN=(1390.,500.,440.);FT=([184,192,200,208,216,226,236],[620,396,516,588,480,216,504],[312,384,408,396,396,384,396])
def s4(t,words=True):
    "West Side: the sun is a window into the night, and he is in it"
    F=room();o=ss(7.14,7.52,t);dn=ss(8.94,9.6,t)*70;cx,cy,r=mix(1450,SUN[0],o),mix(620,SUN[1],o)+dn,mix(0,SUN[2],o)*(1+.035*bt(t))+90*(1-o)*o*4*.2
    if r<=1:return F
    d=disc(cx,cy,r,2.5);k=(np.exp(-np.clip(np.hypot(wx()-cx,wy()-cy)-r,0,None)/60)*(1-d)*.16)[...,None];F[:]=F*(1-k)+k*RED
    s=1.85;i=frno(4,max(t,7.44));u,v=np.interp(i,FT[0],FT[1]),np.interp(i,FT[0],FT[2]);sm=[np.interp(np.clip(i+j,184,239),FT[0],FT[1]) for j in range(-5,6)];u=float(np.clip(np.mean(sm),240,480))
    S=np.zeros((H,W,3),f32);x0,y0=cx-s*u,cy-20-s*(v+60);shot(S,4,t,s,x0,y0,bg=1.,rk=0,rim=0,shade=0,gain=1.2,i=i);l=np.clip(S[...,2],0,1.1)
    hi=np.clip((l-.10)/.75,0,1)[...,None];sh=np.clip(l/.14,0,1)[...,None];y=np.clip((wy()-(cy-r))/(2*r),0,1)[...,None]
    ha=ss(8.84,8.98,t);sh=mix(sh,1.,ha);hi=hi*(1-ha);I=RED*(.62+.42*sh)*(1.08-.22*y);I=I*(1-hi)+hi*WHT*1.04;F[:]=F*(1-d[...,None])+I*d[...,None]
    import mix10,west10 as Wt
    if t>7.3 and C.z==1:Wt.palms(F,[(x,h,1010,k,p,2600.) for x,h,k,p in((-840,240,1,.6),(-560,190,3,.8),(75,330,2,.5),(925,760,2,1.),(-330,170,0,.7))],(t-7.4)*22,ss(7.34,7.8,t),t)
    if words:
        blk(F,'West',470,330,760,t,7.48,7.98,depth=12);blk(F,'Side',470,640,680,t,7.72,7.98,depth=12);blk(F,'Ride',480,520,840,t,8.05,8.34,depth=12,ang=-.05)
        red(F,'Tonight',470,450,840,t,8.36,9.8)
    if t>8.84:                                                                     # the laugh: he comes up in front of the sun
        s=1.16;i=min(168,161+max(0,t-8.92)*18);x0=cx-s*362;y0=170-s*430+900*(1-eo(8.84,9.10,t))+10*bt(t);i=int(round(i));shot(F,3,t,s,x0,y0,rim=0,shade=.15,fl=50,fr=50,rk=.15,i=i)
        e,v=eyes(i);tape(F,x0+s*e,y0+s*v,s*410*(1+.10*math.exp(-abs(t-(9.16 if t>=9.16 else 8.96))*16)),-.05,'ha ha' if t>=9.14 else 'ha',dark=True)
    return F
# ---------------------------------------------------------------- Eazy
def s5p(t,words=True):
    F=room();x=photo('ezB');q=t-9.6;h=1640*(1+.05*q)+14*bt(t);s=h/x.shape[0];r=warp(x,mat(560,h/2-40-40*q,s,s,0,x.shape[1],x.shape[0]))
    if r:r,Q=r;u=(gx_[Q]-C.x)/C.z;k=np.clip((1130-u)/230,0,1)**1.2;F[Q]=F[Q]*(1-k[...,None])+r[...,:3]*k[...,None]
    if words:line(F,[('oh',9.68)],1230,190,240,t,10.42);red(F,'Yeah',1470,470,820,t,9.98,10.42,depth=16);line(F,[("let's",10.50),('take',10.90)],1480,330,700,t,11.9)
    return F
WIN=(75.,560.)
def s5(t,words=True):
    F=room();v=np.interp(t,[10.8,12.95],[262,232]);s=1.72;b=bt(t)
    shot(F,5,t,s,-120,-s*v,fl=0,fr=30,rk=.15,rim=0,shade=.28)
    if words:
        u=t-11.38;red(F,'Trip',1500,480,760,t,11.38,11.86,ang=-.10*math.exp(-max(0,u)*2.2)*math.cos(u*9))
        line(F,[('a',11.18)],1215,215,105,t,11.80);line(F,[('just',11.88)],1290,210,330,t,13);blk(F,'Sit',1420,480,520,t,12.22,13,depth=12);red(F,'Back',1510,800,680,t,12.52,13)
    return F
def s6(t,words=True):
    on=(cl((t-12.94)/.05)*(1-.35*math.exp(-max(0,t-12.98)*14)*abs(math.sin(t*70)))) if t>12.94 else 0.;F=room(.20+.80*on)
    if on:sun(F,1440,500,mix(8,400,eo(12.93,13.16,t))*(1+.03*bt(t)),op=on)
    if words:
        line(F,[('and',12.74)],1190,100,210,t,13.98,col=mix(WHT,BLK,on))
        blk(F,'Light',1440,375,760,t,12.94,13.98,side=DRED*.6,depth=10);line(F,[('a',13.10)],1130,605,90,t,13.98);write(F,'Spliff',1500,645,680,t,13.26,13.98,col=WHT,side=BLK,depth=14);line(F,[('with',13.50),('this',13.72)],1470,935,600,t,13.98)
    shot(F,6,t,1.40,-10,-120,rim=.5*(1-on),gain=.35+.65*on,rk=.15,fr=20,shade=.2)
    if words:line(F,[('and',14.06),("don't",14.32)],1440,235,520,t,16);blk(F,'Slip',1440,570,640,t,14.56,16,side=WHT,depth=10)
    return F
JB=16.18
def z7(t):return (1.0+.12*ss(15.1,16.05,t)-(.26*spring(t-JB,2.2,6.5) if t>JB else 0))
def s7(t,words=True):
    z=z7(t);cz=(C.z,C.x,C.y);C.x=C.x+C.z*960*(1-z);C.y=C.y+C.z*620*(1-z);C.z*=z
    F=room();d=disc(1165,585,610,60);F*=(1-.35*d)[...,None];record(F,1140,560,600*(1+.02*bt(t)),t)
    x0,y0,s=685,-130,1.24;j=t-JB
    if 0<j<.75:
        for d_,g in((.10,.55),(.24,.32),(.42,.18)):
            k=1+d_*(1-math.exp(-j*7))*1.6;sv=(C.z,C.x,C.y);C.x+=C.z*960*(1-k);C.y+=C.z*560*(1-k);C.z*=k;shot(F,7,t,s,x0,y0,op=g*math.exp(-j*4.5),shade=0,rim=0,fl=25,fr=25);C.z,C.x,C.y=sv
    shot(F,7,t,s,x0,y0,rim=.30,rimc=WHT,fl=25,fr=25,rk=.2,shade=.25)
    if words:
        line(F,[('on',14.86),('the',15.02)],280,170,330,t,16.10);line(F,[('funky',15.18)],290,350,400,t,16.10);red(F,'Dope',300,590,450,t,15.44,16.10);red(F,'Track',1000,830,900,t,15.74,16.10,depth=16)
        red(F,'Jump',300,470,620,t,JB,16.94);red(F,'Back',1660,470,600,t,16.48,16.94)
    C.z,C.x,C.y=cz;return F
TAPE=[(-.07,118,0),(.075,600,1),(-.05,880,0)]
def tapes(F,t):
    "straps with the word on them; they widen until everything is red"
    w=word('Strapped')
    for i,(a,y,k) in enumerate(TAPE):
        u=eo(16.88+.06*i,17.12+.06*i,t);
        if u<=0:continue
        hh=92+900*ei(17.20,17.44,t);c,s=math.cos(a),math.sin(a);X=(gx_-960)*c+(gy_-y)*s;Y=-(gx_-960)*s+(gy_-y)*c;edge=(X+1100 if k==0 else 1100-X);m=np.clip((hh-np.abs(Y))+.5,0,1)*np.clip(2200*u-edge,0,1)
        sh=G(cv2.resize(m,(W//4,H//4)),4);F*=(1-.35*cv2.resize(sh,(W,H)))[...,None];F[:]=F*(1-m[...,None])+m[...,None]*RED*1.02
        ln=np.clip(3-np.abs(np.abs(Y)-76),0,1)*m*(1-ss(17.2,17.32,t));F[:]=F*(1-ln[...,None])+ln[...,None]*WHT
        sc=520/(w['w']-60)
        for j in range(-2,4):
            xx=(j*620+(t-16.9)*(260 if k==0 else -260))-300;cx,cy=960+xx*c,y+xx*s
            if abs(xx)<1500:stamp(F,w['c'],mat(cx,cy,sc,sc,a,w['w'],w['h']),WHT,(1-ss(17.24,17.36,t)),cut=m)
def lac():
    x=np.load('v10/cut.npz')['lac'].astype(f32);l=x[...,:3]@A([.18,.50,.32],f32);o=x.copy();o[...,:3]=l[...,None]*A([1,1,1.],f32)*1.3;h,w=l.shape;o[int(.665*h):int(.81*h),int(.455*w):int(.60*w),:3]*=.42;return o
X8,Y8,Z8=-30.,-20.,1.46
def s8(t,words=True):
    F=room();r=2300*(1-eo(17.40,17.80,t))**1.0
    if r>6:sun(F,1500,300,r)
    if words:
        if t<19.4:bills(F,t,18.0,WHT*.93,vy=1250,qm=.5)
        line(F,[('with',17.42),('the',17.58)],1340,130,420,t,18.64,col=WHT if t<17.55 else BLK);line(F,[('fat',17.74)],1700,140,230,t,18.64,col=RED)
        blk(F,'Booty',1480,420,860,t,17.98,18.74,depth=12);red(F,'Sack',1480,790,800,t,18.38,18.78,depth=16)
    cw=once('lac',lac);sw=1330;s=sw/cw.shape[1];hh=cw.shape[0]*s;CY=905-.36*hh;w=cl((t-18.70)/.7)
    if w>0:
        cx=1450+1150*(1-eo(18.74,19.40,t));f=1-ss(20.80,21.0,t);q_=np.exp(-(((wx()-cx)/580)**2+((wy()-918)/26)**2));F*=(1-.55*q_*f)[...,None]
        rr=warp(cw,mat(cx,CY+5*math.sin(t*9)*math.exp(-max(0,t-19.4)*2)-8*bt(t),s,s,-.02*math.exp(-max(0,t-19.3)*4)*math.cos((t-19.3)*14),cw.shape[1],cw.shape[0]))
        if rr:rr,q=rr;F[q]=F[q]*(1-rr[...,3:]*f)+rr[...,:3]*f
        for u_,v_,g_ in((-.255,-.04,1.),(.26,.085,.8)):
            hx,hy=cx+u_*sw,CY+v_*hh;dd=np.hypot(wx()-hx,wy()-hy);F+=((np.exp(-(dd/60)**1.2)*.7+np.exp(-((wy()-hy)/8)**2-((wx()-hx)/300)**2)*.4)*g_*f*(.6+.6*bt(t))*ss(18.9,19.3,t))[...,None]*A([1.,.97,.98],f32)
        if words:
            line(F,[('and',18.72),('a',18.90)],1180,80,250,t,19.92);red(F,"'7",1125,270,150,t,19.12,20.26);red(F,'8',1262,275,108,t,19.38,20.26)
            blk(F,"'Lac",1530,270,370,t,19.60,20.26,depth=10);line(F,[('on',19.98)],1815,290,170,t,20.28)
        cl_=ss(20.30,20.72,t)                                                      # one shine leaves everything clean
        if 0<cl_:
            e=(wx()+.35*wy())-mix(900,2500,cl_);k=np.clip(-e/3+.5,0,1)
            if words:red(F,'Clean',1430,230,860,t,20.30,20.74,mode='cut',cut=k)
            if cl_<1:g_=(np.exp(-(e/30)**2))[...,None]*(1-cl_**4);F[:]=F*(1-g_)+g_*WHT*1.25
    up=1-eo(17.36,17.60,t)
    shot(F,8,max(t,17.36),Z8,X8,Y8+900*up,rim=0,fr=60,rk=.15,shade=.2)
    if words and t<19.4:bills(F,t,18.36,WHT*.96,True,n=30,vy=1350,qm=.32)
    return F
Z9=1.30;X9=960-Z9*430;Y9=-60.;LE=21.38
def lean(t):return -.135*spring(t-LE,1.7,5.) if t>LE else 0.
def s9(t,words=True):
    F=room()
    if words:line(F,[('i',21.78),('got',22.0)],400,240,420,t,23.2)
    if t>22.15:bills(F,t,22.20,A([.50,.80,.46],f32),False,vy=1100)
    shot(F,9,t,Z9,X9,Y9,rim=0,fl=40,fr=40,rk=.25,shade=.22)
    if t>22.15:bills(F,t,22.20,A([.50,.80,.46],f32),True,n=16,vy=1100)
    if words:red(F,'Lean',960,735,980,t,LE,21.76,depth=16);write(F,'Green',960,800,1180,t,22.22,22.66,col=GRN,side=BLK,depth=16)
    a=lean(t)
    if abs(a)>.002:c,s=math.cos(a)*1.0,math.sin(a);z=1+abs(a)*.62;M=f32([[c*z,-s*z,0],[s*z,c*z,0]]);M[:,2]=A([960,700])-M[:,:2]@A([960,700]);F=cv2.warpAffine(F,M,(W,H),borderMode=cv2.BORDER_REPLICATE)
    return F
# ---------------------------------------------------------------- ending
E0=22.60
def panel(kind,t):
    "one tall picture 720 wide, drawn in the middle of the screen (x 600..1320)"
    sv=(C.z,C.x,C.y);look();b=1+.05*bt(t,7.);C.z=b;C.x=960*(1-b);C.y=620*(1-b);q=t-kind[2];sl=22*q
    k,bg=kind[0],kind[1];F=room()
    if bg=='s':sun(F,960,470,300*(1+.05*bt(t)))
    if isinstance(k,int):
        s,x0,y0,t0=kind[3];shot(F,k,t0+(t-kind[2])*.7,s,x0,y0-sl*.4,rim=0,rk=.15,shade=.2,i=float(np.interp(q,[-.3,0,1.35],[177,177.5,182])) if k==3 else None)
    else:h,cx,cy=kind[3];pic(F,k,cx,cy-sl*.5,h*(1+.02*q))
    C.z,C.x,C.y=sv;return F
PL=[ # what each third shows, from when: left Cube, middle Pac, right Eazy
 [(1,'s',23.04,(1.36,960-1.36*350,-110,1.75)),('cubeB','s',24.95,(1010,1075,600))],
 [(3,'w',23.04,(1.22,960-1.22*360,-1.22*262,6.62)),('pacA','s',24.32,(1230,960,520)),('pacB','w',25.62,(1060,945,580))],
 [('g','w',0,None),('ezA','s',23.66,(1130,960,600)),('ezC','s',25.62,(1020,1000,600))]]
def tri(t):
    "the three of them, each in his own picture"
    F=room();u=ss(E0,23.02,t);ed=[0,640,1280,1920]
    for i in range(3):
        ks=[k for k in PL[i] if t>=k[2]-(.30 if k is PL[i][0] else .06)]
        if not ks:continue
        k=ks[-1];x0,x1=ed[i],ed[i+1]
        content=lambda k:s9(t) if k[0]=='g' else panel(k,t)
        P=content(k)
        if k[0]=='g':x0=int(round(mix(0,1280,u)));sx=int(960-(x1-x0)/2);F[:,x0:x1]=P[:,sx:sx+x1-x0];continue
        c=P[:,640:1280]
        if len(ks)==1:
            e=1-ss(k[2]-.30,k[2]+.03,t)**.8;d=int(1080*e)*(-1 if i==1 else 1);o=F[:,x0:x1]
            if d<0:o[:H+d]=c[-d:]
            elif d>0:o[d:]=c[:H-d]
            else:o[:]=c
        else:
            e=ss(k[2]-.06,k[2]+.16,t);old=content(ks[-2])[:,640:1280];n=6;h=H//n
            for j in range(n):
                a=cl(e*1.35-.06*j)*math.pi;z=abs(math.cos(a));s_=(old if a<math.pi/2 else c)[j*h:(j+1)*h];hh=max(1,int(round(h*z)));y=j*h+(h-hh)//2;F[j*h:(j+1)*h,x0:x1]=RED;F[y:y+hh,x0:x1]=cv2.resize(s_,(640,hh),interpolation=3 if hh<h else 1)*(.55+.45*z)
    x=int(round(mix(0,1280,u)))
    for q in(640,x):
        k=np.clip(5-np.abs(gx_-q),0,1)*(ss(22.86,23.0,t) if q==640 else ss(22.60,22.66,t));F[:]=F*(1-k[...,None])+k[...,None]*BLK
    return F
def end(t):
    "the pictures were inside the letters all along; then the record; then it all runs into the red centre and the room is white again"
    if t<26.20:return tri(t)
    P=tri(min(t,26.9));u=ss(26.20,26.86,t);zz=math.exp(math.log(30.)*(1-u));w=gmask();s=1560./(w['w']-60);hit=t-26.885;e=ei(27.16,27.56,t);g=max(.001,1-e)
    p=(1+.10*math.exp(-max(0,hit)*8)*(hit>0)-.03*cl(max(0,hit)))*g;ax,ay=gp();look(1.);q=ss(26.3,26.9,t);R=500*(.82+.18*q)*p
    bg=room();d=disc(975,560,R*1.02,50*g+2);bg*=(1-.35*d*q)[...,None]
    if R>4:record(bg,960,540,R,t+3*e*e,q)
    M=mat(960,mix(560,540,e),s*p,s*p,-.9*e,w['w'],w['h']);Z=A([[zz,0,(1-zz)*ax],[0,zz,(1-zz)*ay]]);M3=Z@np.vstack([M,[0,0,1]]);m=np.zeros((H,W),f32);r=warp(w['m'],M3)
    if r:m[r[1]]=r[0]
    m=np.maximum(m,1-ss(26.20,26.32,t));F=bg
    if hit>-.12:
        for i in range(9,0,-1):M4=M3.copy();M4[:,2]+=[1.0*i*g,2.0*i*g];stamp(F,w['m'],M4,BLK,cl((hit+.12)/.12))
    k=ss(0,.12,hit);c=P*(1-k)+full(RED*1.04)*k;F=F*(1-m[...,None])+c*m[...,None]
    if hit>0:rr=np.hypot(gx_-960,gy_-540);k=((np.exp(-((rr-1900*hit)/50)**2)*math.exp(-hit*4)))[...,None];F=F*(1-k)+k*RED
    if e>.3:logo(F,t,46*ss(.3,1,e))                                                # the label stays as a red point: the point of the name
    return F
def slats(FA,FB,u):
    "the wall turns over like the blinds it becomes"
    F=full(WHT*.80);n=12;h=H//n
    for j in range(n):
        a=cl(u*1.5-.5*j/(n-1));a=a*a*(3-2*a)*math.pi;z=abs(math.cos(a));s=(FA if a<math.pi/2 else FB)[j*h:(j+1)*h];hh=int(round(h*z))
        if hh<1:continue
        y=j*h+(h-hh)//2;F[y:y+hh]=cv2.resize(s,(W,hh),interpolation=3 if hh<h else 1)*(.86+.14*z)
    return F
def name():
    "godrap.tv without its point; and where the point belongs"
    f=ImageFont.truetype(ROCK,300);t='godrap.tv';b=f.getbbox(t);P=30;w,h=b[2]-b[0]+2*P+30,b[3]-b[1]+2*P;im=Image.new('L',(w,h));d=ImageDraw.Draw(im);x=P-b[0];d.text((x,P-b[1]),'godrap',font=f,fill=255);a=f.getlength('godrap');r=21;px=x+a+r+8;d.text((px+r+8,P-b[1]),'tv',font=f,fill=255);q=Image.new('L',(w,h));ImageDraw.Draw(q).text((x,P-b[1]),'d',font=f,fill=255);base=np.where(A(q).max(1)>128)[0].max()
    return A(im).astype(f32)/255,px,base-r,r,w,h
def logo(F,t,r0):
    m,px,py,r,w,h=once('name',name);s=1180./w*(1+.018*max(0,t-27.9));o=ss(27.52,27.92,t);X,Y=960-(w/2-px)*s,540-(h/2-py)*s;u=ss(27.50,27.80,t);x,y=mix(960,X,u),mix(540,Y,u);R=mix(r0,r*s,u)*(1+.10*math.exp(-max(0,t-27.9)*9)*math.sin(max(0,t-27.9)*30))
    if o>0:                                                                        # both halves come out of the point
        L_,R_=m.copy(),m.copy();L_[:,int(px):]=0;R_[:,:int(px)]=0
        for q,sg in((L_,1),(R_,-1)):
            dx=sg*(1-o)*(px if sg>0 else w-px)*s;cut=np.clip((x-gx_)*sg+.5,0,1)
            for i in range(5,0,-1):stamp(F,q,mat(960+dx+x-X+i*.9,540+y-Y+i*1.8,s,s,0,w,h),RED,cl(o*3),cut)
            stamp(F,q,mat(960+dx+x-X,540+y-Y,s,s,0,w,h),BLK,cl(o*3),cut)
    sun(F,x,y,R,2)
def mark(F,t):
    "the name, small, all through the film: dark on light and light on dark"
    m,px,py,r,w,h=once('name',name);o=.80*(1-ss(27.1,27.35,t))
    if o<=0:return
    s=250./w;x,y=1765,1030;y0,y1,x0,x1=950,1080,1600,1920;l=float(cv2.blur(F[y0:y1,x0:x1].mean(2),(9,9)).mean());M=once('markm',lambda:cv2.warpAffine(cv2.resize(m,(int(w*s),int(h*s)),interpolation=3),f32([[1,0,x-w*s/2],[0,1,y-h*s/2]]),(W,H)));lm=G(cv2.resize(F.mean(2),(W//4,H//4),interpolation=3)[y0//4:,x0//4:],7);k=cv2.resize(np.clip((lm-.50)/.12,0,1),(x1-x0,y1-y0));Q=(slice(y0,y1),slice(x0,x1));a=(M[Q]*o)[...,None];h_=(np.clip(G(M[Q],6)*1.5,0,1)*.55*o)[...,None];F[Q]=F[Q]*(1-h_)+h_*(WHT*k[...,None]+BLK*(1-k[...,None]));F[Q]=F[Q]*(1-a)+a*(BLK*k[...,None]+WHT*(1-k[...,None]))
    d=np.clip(r*s*1.15-np.hypot(gx_[Q]-(x-(w/2-px)*s),gy_[Q]-(y-(h/2-py)*s))+.5,0,1)[...,None]*min(1,o*1.25);c=mix(WHT,RED,1.) ;F[Q]=F[Q]*(1-d)+d*c
def film(t):
    look()
    if t<1.36:F=s0(t);s0_top(F,t);return F
    if t<1.74:F=slats(s0(t),s1(t),cl((t-1.36)/.38));s0_top(F,t);return F
    if t<3.36:return s1(t)
    if t<3.86:
        px,py=lensp();F,I,d,u,z,cx,cy=nest(s1,s2,t,3.36,3.86,px,py,92,58,17.);m=np.clip((1-d)*8/1,0,1)*ss(.12,.5,u);F=F*(1-m[...,None])+I*m[...,None];thanks(F,t);return F
    if t<4.80:F=s2(t);thanks(F,t);return F
    if t<5.20:
        ox,oy,r,q=ocentre();Zm=1150/r;F,I,_,u,z,cx,cy=nest(s2,s3,t,4.80,5.20,ox,oy,1,0,Zm);w=word('Hello',False,900);s=HW/(w['w']-60);look(z,ox,oy,cx,cy);m=np.zeros((H,W),f32);r_=warp(q,mat(HX,OY,s,s,0,w['w'],w['h']));look()
        if r_:m[r_[1]]=r_[0]
        m*=ss(.0,.10,u);return F*(1-m[...,None])+I*m[...,None]
    if t<7.14:return s3(t)
    if t<7.60:                                                                     # the sun opens out of his chain
        A_=s3(t);B=s4(t);o=ss(7.14,7.52,t);cx,cy,r=mix(1450,SUN[0],o),mix(620,SUN[1],o),1.2*mix(0,SUN[2],o);m=disc(cx,cy,mix(0,2600,ss(7.30,7.60,t)) if t>7.44 else r,8)
        k=ss(7.44,7.56,t);m=np.maximum(m,k)[...,None];return np.minimum(A_,1.2)*(1-m)+B*m
    if t<9.44:return s4(t)
    if t<9.84:return slide(s4,s5p,t,9.44,9.84)
    if t<11.02:return s5p(t)
    if t<11.44:
        px,py=WIN;F,I,d,u,z,cx,cy=nest(s5p,s5,t,11.02,11.44,px,py,80,150,17.);m=np.clip((1-d)*7,0,1)*ss(.08,.45,u);return F*(1-m[...,None])+I*m[...,None]
    if t<12.60:return s5(t)
    if t<12.94:return roll(s5(t),s6(t),ss(12.60,12.94,t))
    if t<14.64:return s6(t)
    if t<15.06:return slip(s6(t),s7(t),t)
    if t<17.40:F=s7(t);tapes(F,t);return F
    if t<20.90:F=s8(t)
    elif t<21.26:                                                                  # both pictures share his glasses: the camera simply pulls back
        u=ss(20.90,21.26,t);z=math.exp(math.log(R89)*u);gx,gy=mix(X8+Z8*355,X9+Z9*485,u),mix(Y8+Z8*335,Y9+Z9*300,u);look(z,X8+Z8*355,Y8+Z8*335,gx,gy);A_=s8(t);look(z/R89,X9+Z9*485,Y9+Z9*300,gx,gy);B=s9(t);look();w=ss(20.98,21.16,t);F=A_*(1-w)+B*w
    elif t<E0:F=s9(t)
    else:return end(t)
    if t>20.8:line(F,[('gangsta',20.86)],mix(1480,1560,ss(20.86,21.4,t)),300,640,t,21.40)
    return F
R89=Z9*230/(Z8*365)
def frame(n):
    t=n/FPS;m=1
    for a,b,k in((3.40,3.90,12),(4.80,5.22,14),(5.42,5.70,8),(6.08,6.28,5),(8.84,9.04,8),(6.5,6.76,12),(7.14,7.6,3),(11.02,11.46,12),(20.9,21.28,6),(JB,JB+.14,3),(26.2,26.88,9),(17.1,17.36,3),(17.36,17.8,8),(22.60,23.05,8),(27.16,27.92,5)):
        if a<=t<b:m=k
    F=sum(film(t+j/m/FPS*.55) for j in range(m))/m;b=1+.010*bt(t,9.);F=cv2.warpAffine(F.astype(f32),f32([[b,0,960*(1-b)],[0,b,540*(1-b)]]),(W,H),borderMode=cv2.BORDER_REPLICATE);mark(F,t);return post(F,n)
N=int(29.60*FPS)
if __name__=='__main__':
    if sys.argv[1]=='s':
        for a in map(float,sys.argv[2:]):cv2.imwrite(f'v13/st/{a:05.2f}.jpg',frame(int(round(a*FPS))),[1,92])
    else:
        a,b=int(sys.argv[2]),min(N,int(sys.argv[3]));p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -crf 13 -pix_fmt yuv420p v13/p{a:04d}.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(a,b):p.stdin.write(frame(n).tobytes())
        p.stdin.close();p.wait()
