"Gangsta, second life: every clip runs at full speed, the scenes became places, and it ends as a tape that is wound back"
import sys,os,json,subprocess;L=json.load(open('g5/words.json'));sys.path[:0]=['g5','v11','.']
_s=open('v14/movie.py').read()
for a,b in(("i=min(150,max(128,int(round((t-.06)*25+1))))","i=pos(3,FT[0])"),("i=float(np.interp(t,[6.10,6.38,6.56],[156,158,157])) if t<=6.56 else int(min(180,176+(t-6.56)*8.4))","i=pos(3,FT[0])"),
  ("i=None if t<21.66 else min(562,542+13.5*(t-21.66))","i=pos(9,FT[0])"),("i=min(88,frno(1,t))","i=pos(1,FT[0])"),
  ("-8*bt(t),s,s,-.02*math","-30*bt(t,6.),s,s,.020*bt(t,6.)*(1 if int((t+.2)/.645)%2 else -1)-.02*math"),
  ("i=int(min(180,max(175,175+(q+.10)*8.4))) if k==3 else None","i=pos('pac' if k==3 else 'cube',FT[0])")):
    assert a in _s,a;_s=_s.replace(a,b)
exec(_s[:_s.index("if __name__")]);import mix10
import e11,src5
from src5 import pos
FT=[0.];MISS=set();e11.BT=.4795+.64488*np.arange(46);N=720;ZB=25.63;ZA=22.72;B0=e11.BT
frno=lambda k,t:pos(k,FT[0])
@lru_cache(8)
def tf(x):
    if x%1==0:return e11.tex(int(x))
    p=f'g5/in/{x:.2f}'
    if not os.path.exists(p+'.png'):MISS.add(x);return e11.tex(int(round(x)))
    return np.dstack([cv2.imread(p+'.jpg'),cv2.imread(p+'.png',0)])
e11.texf=lambda f:tf(float(f));e11.frno=frno
# borrowed from the other film
_k=open('ak3/movie.py').read();_a=open('ak/movie.py').read()
import re
def take(src,*names):
    for n in names:
        m=re.search(r'^(?:@lru_cache\([^)]*\)\n)?def '+n+r'\(.*?(?=^\S)',src,re.S|re.M);exec(m[0],globals())
take(_a,'put','foto');take(_k,'poly','birds','spark','sunset','last')
@lru_cache(None)
def npy(k):
    "photo in black and white with its cut-out edge"
    x=cv2.imread(f'g5/{k}.png',-1).astype(f32)/255;a=np.load(f'g5/{k}_a.npy').astype(f32) if os.path.exists(f'g5/{k}_a.npy') else np.clip((x[...,3]-.12)/.78,0,1);g=x[...,:3]@f32([.18,.50,.32]);v=g[a>.8];lo,hi=np.percentile(v,[1.,99.2]);g=np.clip((g-lo)/(hi-lo),0,1)**GM.get(k,.85);g=.55*g+.45*g*g*(3-2*g);g=np.clip(g+.25*(g-G(g,3)),0,1)
    if k in EDG:a=a*np.clip((np.arange(a.shape[0])[::-1]/ (a.shape[0]*EDG[k])),0,1)[:,None]
    if k=='eazG':u=np.arange(a.shape[1])/a.shape[1];a=a*np.clip(np.minimum((1-u)/.13,u/.05),0,1)[None]**1.2
    return np.dstack([g,a]).astype(f32)
GM=dict(pacB=.62,cubeL=.62,eazC=.80,eazG=.66,eazS=.72,eazK=.8,pacW=.7);EDG={}
# ---------------------------------------------------------------- opening: the camera is already moving back
def s0(t):
    F=room();z=1+.42*(1-eo(-.10,.95,t));look(z,1380,470,1380,470);shot(F,0,t,1.40,905+10*t,-20-30*t,fl=30,rk=.15,rim=0,shade=.18);look()
    line(F,[(L[16],.16),(L[0],.28)],420,230,620,t,.90);blk(F,L[1],500,520,660,t,.62,.90,col=BLK);return F
# ---------------------------------------------------------------- West Side
HZ=905.;VX=1390.
def city():
    "downtown on the horizon: a wall of towers, and which windows are lit"
    g=np.random.default_rng(12);h,w=230,2100;m=Image.new('L',(w*2,h*2));d=ImageDraw.Draw(m);wi=Image.new('L',(w*2,h*2));e=ImageDraw.Draw(wi);x=-20
    while x<w:
        b=g.uniform(24,74);c=560;hh=g.uniform(22,62)+118*math.exp(-((x-c)/250)**2)*g.uniform(.55,1.25)+50*math.exp(-((x-1830)/170)**2)*g.uniform(.5,1.2);hh=min(hh,205);k=g.integers(0,5);y=h-hh
        d.rectangle([x*2,y*2,(x+b)*2,h*2],fill=255)
        if hh>90 and k==0:d.polygon([(x*2,y*2),((x+b)*2,y*2),((x+b/2)*2,(y-20)*2)],fill=255)
        elif hh>90 and k==1:d.rectangle([(x+b*.2)*2,(y-12)*2,(x+b*.8)*2,y*2],fill=255);d.line([((x+b/2)*2,(y-38)*2),((x+b/2)*2,y*2)],fill=255,width=3)
        elif hh>90 and k==2:d.ellipse([x*2,(y-b*.3)*2,(x+b)*2,(y+b*.3)*2],fill=255)
        for yy in np.arange(y+7,h-4,8):
            for xx in np.arange(x+5,x+b-5,7):
                if g.random()<.42:e.rectangle([xx*2,yy*2,(xx+3)*2,(yy+4)*2],fill=int(g.uniform(110,255)))
        x+=b*g.uniform(.72,1.05)
    q=lambda i:np.asarray(i.resize((w,h),Image.LANCZOS)).astype(f32)/255
    return q(m),q(wi)
def stars(F,t,op):
    r=np.random.default_rng(5);n=170;X,Y,B_,P_=r.uniform(0,W,n),r.uniform(0,HZ-90,n),r.uniform(.2,1,n)**2,r.uniform(0,6.3,n)
    for x,y,c,p in zip(X,Y,B_,P_):
        o=op*c*(.6+.4*math.sin(t*6+p));R=1.+1.5*c;i,j=int(x),int(y)
        if 5<i<W-6 and 5<j<H-6:yy,xx=np.mgrid[j-4:j+5,i-4:i+5];F[j-4:j+5,i-4:i+5]+=(o*np.exp(-((xx-x)**2+(yy-y)**2)/(R*R)))[...,None].astype(f32)
CARX=(8.02,9.86)
def car(t):
    "distance of the car: it comes down the road towards us"
    u=cl((t-CARX[0])/(CARX[1]-CARX[0]));z=mix(9.,1.12,1-(1-u)**1.35);d=1/z;return d,VX-1010*d-20,HZ+165*d
def carlamps(t):
    d,x,y=car(t);sw=1080*d;cw=once('lac',lac);hh=sw*cw.shape[0]/cw.shape[1];cy=y-.36*hh;return [(x-.255*sw,cy-.04*hh,sw),(x+.26*sw,cy+.085*hh,sw)]
def west(F,t,n):
    "road, towers, palms; n = how much night"
    y=wy();gr=np.clip((y-HZ)/2+.5,0,1);c=mix(.80,.075,n);g=(c*(1+.10*np.clip((y-HZ)/175,0,1)))[...,None]*A([1,1,1.],f32);F[:]=F*(1-gr[...,None])+g*gr[...,None]
    m,wi=once('city',city);M=mat(VX-330-10*(t-7.2),HZ-113,1.,1.,0,m.shape[1],m.shape[0]);r=warp(m,M)
    if r:r,S=r;tone=mix(.34,.030,n);F[S]=F[S]*(1-r[...,None])+r[...,None]*tone
    r=warp(wi,M)
    if r and n>0:r,S=r;tw=ss(8.36,8.9,t);F[S]+=(np.clip(r*1.5*tw-(1-tw)*.4,0,1)*n*.9)[...,None]*A([.72,.90,1.],f32)
    k=np.clip((y-HZ)/175,0,None);x=wx()-VX;hw=14+980*k;rd=np.clip((hw-np.abs(x))/2.5+.5,0,1)*gr;F[:]=F*(1-rd[...,None])+rd[...,None]*mix(.055,.035,n)
    d=k.clip(1e-3);z=1/d;ph=(z+t*3.4)%1.5;ln=np.clip((8*d+1.-np.abs(x))/1.2,0,1)*(ph<.75)*np.clip(d*7-.3,0,1)*rd;ed=np.clip((9*d+.6-np.abs(np.abs(x)-930*d-8))/1.2,0,1)*np.clip(d*7-.3,0,1)*rd;F[:]=F+(np.maximum(ln,ed)*(1-gr*0)*.80)[...,None]*(1-F)
    sx=np.exp(-(x/(60+330*k))**2)*gr*(1-n)*.55+np.exp(-(x/(40+230*k))**2)*gr*n*.50;F[:]=F*(1-sx[...,None])+sx[...,None]*RED                                     # the sun lies on the wet road
    import mix10,west10 as Wt
    P=Wt.once('palms',lambda:[Wt.palm(k) for k in(3,8,14,21)]);L_=[];o=-(t*2.1%1.25)
    for i in range(9):
        zz=o+1.25*(i+1);j=i+int(t*2.1/1.25)
        if zz<.60:continue
        d=1/zz
        for sd in(1,-1):
            if sd<0 and d>.30:continue
            L_.append((d,VX+sd*(70+(690 if sd>0 else 1150)*d),HZ+150*d,P[(j*2+(sd>0))%4],cl((.30-d)/.08) if sd<0 else 1.))
    for d,x_,y_,p,a in sorted(L_,key=lambda q:q[0]):
        s=1180*d/1500
        if -400*d<x_-500*d<W:Wt.paste(F,p,x_,y_-750*s,s,0,a*cl((d-.09)/.06),shear=.012*math.sin(t*1.7+x_*.01))
def s4(t,words=True):
    "West Side: the sun is a window, he is in it; tonight it turns into the moon and somebody comes down the road"
    F=room();o=ss(7.14,7.52,t);n=ss(8.30,8.66,t);cx,cy,r=mix(1450,SUN[0],o),mix(620,SUN[1],o),mix(0,SUN[2],o)*(1+.035*bt(t))+90*(1-o)*o*4*.2
    if r<=1:return F
    if n>0:sk=np.clip(wy()/HZ,0,1)[...,None];F=F*(1-n)+n*(A([.060,.045,.042],f32)+.05*sk*A([1.,.8,.9],f32));stars(F,t,n)
    d=disc(cx,cy,r,2.5);dr=np.clip(np.hypot(wx()-cx,wy()-cy)-r,0,None);k=((np.exp(-dr/60)*.16+n*np.exp(-dr/230)*.34)*(1-d))[...,None];F[:]=F*(1-k)+k*RED
    ha=ss(8.70,8.92,t)
    if ha<1:
        s=1.85;i=pos(4,FT[0]);v=np.interp(i,FT_[0],FT_[2]);sm=[np.interp(np.clip(i+j,184,239),FT_[0],FT_[1]) for j in range(-5,6)];u=float(np.clip(np.mean(sm),240,480))
        S=np.zeros((H,W,3),f32);x0,y0=cx-s*u,cy-20-s*(v+60);shot(S,4,t,s,x0,y0,bg=1.,rk=0,rim=0,shade=0,gain=1.2,i=i);l=np.clip(S[...,2],0,1.1)
        hi=np.clip((l-.10)/.75,0,1)[...,None];sh=np.clip(l/.14,0,1)[...,None]
    else:hi=sh=np.float32(0.)
    y=np.clip((wy()-(cy-r))/(2*r),0,1)[...,None];sh=mix(sh,1.,ha);hi=hi*(1-ha);I=RED*(.62+.42*sh)*(1.08-.22*y)
    if ha>0:
        sm_=2*r/1000;g=warp(once('moon',lambda:np.load('ak3/moon.npy').astype(f32)),mat(cx,cy,sm_*1.01,sm_*1.01,-.25,1000,1000));g,Q=g;l=np.clip((g[...,0]-.22)/.55,0,1.1)*np.clip(g[...,1],0,1);I=np.broadcast_to(I,F.shape).copy();I[Q]=I[Q]*(1-ha)+ha*(RED*(.34+.78*l[...,None])+(np.clip(l-.72,0,1)*.35)[...,None]*WHT)
    I=I*(1-hi)+hi*WHT*1.04;F[:]=F*(1-d[...,None])+I*d[...,None]
    if t>7.24 and C.z==1:
        gd=ss(7.24,7.56,t);Q=F.copy();west(Q,t,n);m=np.clip((wy()-(HZ+190-420*gd))/60,0,1)[...,None];F=F*(1-m)+Q*m if gd<1 else Q
        birds(F,t,7.62,1800,235,70,-95,10,14,col=A([.02,.02,.02],f32),sz=.8)
    if t>CARX[0]:
        dd,x,y_=car(t);cw=once('lac',lac);sw=1080*dd;s=sw/cw.shape[1];hh=cw.shape[0]*s;cy_=y_-.36*hh-10*dd*bt(t,6.);q=np.exp(-(((wx()-x)/(sw*.44))**2+((wy()-y_-4*dd)/(20*dd))**2));F*=(1-.6*q*cl(dd*8-.8))[...,None];rr=warp(cw,mat(x,cy_,s,s,.012*bt(t,6.),cw.shape[1],cw.shape[0]));a_=cl((dd-.108)/.03)
        if rr:rr,S=rr;F[S]=F[S]*(1-rr[...,3:]*a_)+rr[...,:3]*a_*mix(1.,.62,n)
        for i,(hx,hy,sw) in enumerate(carlamps(t)):
            hy-=10*dd*bt(t,6.);e=np.hypot(wx()-hx,wy()-hy);R=(26+66*n)*dd*2;F+=((np.exp(-(e/R)**1.1)*.95+np.exp(-np.abs(wy()-hy)/(5+7*dd))*np.exp(-np.abs(wx()-hx)/(420*dd+30))*.55*n)*(1. if i==0 else .9)*a_)[...,None]*A([1.,.98,.96],f32)
            b_=np.exp(-((wy()-HZ-172*dd)/(34*dd+4))**2-((wx()-hx)/(230*dd))**2)*.22*n;F+=b_[...,None]
    if words:
        W_=mix(1.,0.,n)
        blk(F,L[2],470,300,760,t,7.48,7.98,depth=12);blk(F,L[3],470,600,680,t,7.72,7.98,depth=12)
        if t<8.5:write(F,L[4],480,500,840,t,8.05,8.34,col=BLK*(1-n)+WHT*n,side=RED,depth=12,ang=-.05)
        red(F,L[5],470,400,840,t,8.36,9.8,side=BLK*(1-n)+A([.25,.02,.02],f32)*0+BLK*n)
    if t>8.84:                                                                     # the laugh: he comes up in front of the moon
        s=1.16;i=pos('laugh',FT[0]);x0=cx-s*362+60;y0=170-s*430+900*(1-eo(8.84,9.10,t))+10*bt(t);shot(F,3,t,s,x0,y0,rim=.6,shade=.15,fl=50,fr=50,rk=.15,i=i)
        e,v=eyes(int(i));tape(F,x0+s*e,y0+s*v,s*410*(1+.10*math.exp(-abs(t-(9.16 if t>=9.16 else 8.96))*16)),-.05,L[15]+' '+L[15] if t>=9.14 else L[15],dark=False)
    return F
FT_=([184,192,200,208,216,226,236],[620,396,516,588,480,216,504],[312,384,408,396,396,384,396])
def headlight(t):
    "into the lamp of the car, and out into daylight"
    a,b=9.44,9.86;u=cl((t-a)/(b-a));u=u*u*(3-2*u);u=u**1.2;z=math.exp(math.log(15.)*u);px,py,sw=carlamps(t)[1];cx,cy=mix(px,960,u),mix(py,540,u);F=s4(t);F=cv2.warpAffine(F.astype(f32),f32([[z,0,cx-z*px],[0,z,cy-z*py]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    d=np.hypot(gx_-cx,gy_-cy);F=F+(np.exp(-(d/(70+900*u*u))**2)*1.2*ss(0,.35,u))[...,None]*A([1.,.98,.96],f32);R=1500*u**2.4;m=np.clip((R-d)/(12+190*u)+.5,0,1)[...,None];look(mix(1.35,1.,u),960,540,cx,cy);I=s5p(t);look();lt=(1-ss(.55,1.,u))*.75;return F*(1-m)+(I*(1-lt)+lt*1.06)*m
# ---------------------------------------------------------------- Eazy: the car door, then the watch
def back():
    "the street behind him without him"
    x=cv2.imread('g5/eazK.png')[...,:3];a=np.load('g5/eazK_a.npy').astype(f32);s=cv2.resize(x,(387,516),interpolation=3);m=np.uint8(cv2.resize(a,(387,516))>.03)*255;m=cv2.dilate(m,np.ones((13,13),np.uint8));q=cv2.inpaint(s,m,7,cv2.INPAINT_TELEA);b=cv2.resize(q,(x.shape[1],x.shape[0]),interpolation=cv2.INTER_CUBIC);k=G(np.float32(cv2.resize(m,(x.shape[1],x.shape[0])))/255,6)[...,None];b=b*k+x*(1-k);g=b@f32([.18,.50,.32])/255;g=np.clip((g-.04)/.88,0,1)**.85;return (.55*g+.45*g*g*(3-2*g)).astype(f32)
def s5p(t,words=True):
    F=room();q=t-9.55;bk=once('back',back);h,w=bk.shape;zb=.80*(1+.035*q);zp=.80*(1+.085*q+.012*bt(t));ax,ay=800,900
    r=warp(bk,mat(590-14*q+(w/2-ax)*zb*0,h*zb/2-60-10*q,zb,zb,0,w,h))
    if r:r,S=r;u=(gx_[S]-C.x)/C.z;k=np.clip((1150-u)/260,0,1)**1.3;F[S]=F[S]*(1-k[...,None])+(r*k)[...,None]*A([.985,.985,1.],f32)
    P=npy('eazK');X,Y=590-14*q+(ax-w/2)*.80,h*.80/2-60+(ay-h/2)*.80
    sh=np.zeros((H,W),f32);z=zp*C.z;g=warp(P[...,1],A([[z,0,(X+16-ax*zp)*C.z+C.x],[0,z,(Y+18-ay*zp)*C.z+C.y]]))
    if g:sh[g[1]]=g[0]
    F*=(1-.30*cv2.resize(G(cv2.resize(sh,(W//4,H//4)),7),(W,H)))[...,None];foto(F,'eazK',zp,ax,ay,X,Y)
    for i,b in enumerate(B0):                                                      # the rope chain and the cross catch the light
        if b<=t<b+.5:spark(F,(X+(((960,1380),(905,1130),(985,1040))[i%3][0]-ax)*zp)*C.z+C.x,(Y+(((960,1380),(905,1130),(985,1040))[i%3][1]-ay)*zp)*C.z+C.y,95,math.exp(-(t-b)*8)*.8)
    if words:line(F,[(L[14],9.68)],1250,190,240,t,10.42);red(F,L[13],1480,470,800,t,9.98,10.42,depth=16)
    return F
SX,SY,SS=1230.,-18.,.80
WAT=(SX+315*SS,SY+1130*SS)
def s5q(t,words=True):
    F=room();q=t-10.4;sun(F,1575,430,365*(1+.05*bt(t))*eo(10.40,10.75,t));birds(F,t,10.52,1330,300,-420,-110,9,33)
    P=npy('eazS');z=SS*C.z;sh=np.zeros((H,W),f32);g=warp(P[...,1],A([[z,0,(SX-18)*C.z+C.x],[0,z,(SY+20)*C.z+C.y]]))
    if g:sh[g[1]]=g[0]
    F*=(1-.32*cv2.resize(G(cv2.resize(sh,(W//4,H//4)),7),(W,H)))[...,None];foto(F,'eazS',SS,0,0,SX,SY)
    x,y=WAT;spark(F,x*C.z+C.x,y*C.z+C.y,150*min(3,C.z),.9*ss(10.80,11.0,t)*(1-ss(11.05,11.25,t)))
    if words:line(F,[(L[7],10.50),(L[8],10.90)],600,470,820,t,11.9)
    return F
def lens(fa,fb,t,a,b,k=9):
    "whip along the wall"
    return slide(fa,fb,t,a,b,k)
def s5(t,words=True):
    F=room();q=t-11.3;x,y=wx()-560,wy()-470;r=np.hypot(x,y);th=np.arctan2(y,x);o=(1-ss(11.86,12.2,t))*ss(11.02,11.3,t)       # a trip: the wall itself turns
    if o>0:
        s=np.sin(2*th+13*np.log(r+30)-9*q);m=np.clip(s*np.maximum(r,20)/16*C.z**0+.5,0,1)*np.clip(r/70,0,1)*(1-.55*np.clip(r/1500,0,1));F=F*(1-.17*(m*o)[...,None])+(.17*m*o)[...,None]*RED*.9
    v=np.interp(t,[10.8,12.95],[262,232]);s=1.72*(1+.02*max(0,q));shot(F,5,t,s,-120,-s*v,fl=0,fr=30,rk=.15,rim=0,shade=.28)
    if words:
        u=t-11.38;red(F,L[9],1500,480,760,t,11.38,11.86,ang=-.22*math.exp(-max(0,u)*2.2)*math.cos(u*9))
        line(F,[(L[17],11.18)],1215,215,105,t,11.80);line(F,[(L[10],11.88)],1290,210,330,t,13);blk(F,L[11],1420,480,520,t,12.22,13,depth=12);red(F,L[12],1510,800,680,t,12.52,13)
    return F
# ---------------------------------------------------------------- strapped
TAPE=[(-.045,92,0),(.04,1000,1)]
def sg(t):
    F=room();q=t-16.86;sun(F,960,470,400*(1+.04*bt(t)));s=.66*(1.10-.10*eo(0,.25,q)+.05*q);P=npy('eazG');X,Y=960,592;foto(F,'eazG',s,900,900,X,Y);sp=math.exp(-max(0,q-.10)*6)*cl(q/.1)
    spark(F,X+(1640-900)*s,Y+(1010-900)*s,170,sp);return F
def strap(t):
    F=s7(t)
    if t>16.86:u=eo(16.88,17.12,t);m=np.clip((2200*u-1100-(gx_-960)*math.cos(TAPE[0][0])-(gy_-TAPE[0][1])*math.sin(TAPE[0][0])*0)/3+.5,0,1)[...,None];F=F*(1-m)+sg(t)*m if u>0 else F
    tapes(F,t);return F
# ---------------------------------------------------------------- ending
E0=21.56;EC=[21.765,22.09,22.41,22.73]
PL=[(1,'s',EC[1],(1.36,960-1.36*350,-110,1.75)),(3,'w',EC[0],(1.22,960-1.22*360,-1.22*262,6.62))]
R3=(('cubeL',.69,1064,350,285),('pacB',.62,760,1130,470),('eazC',.62,992,600,430))
def tri5(t):
    F=tri(t);k=ss(22.36,22.46,t)
    if k>0:
        q=t-22.36;Q=full(RED*1.0)
        for i,(n,s,u,v,y) in enumerate(R3):
            P=full(RED*1.02);d=np.hypot(gx_-960,gy_-420);P*=(1.05-.25*np.clip(d/900,0,1))[...,None];foto(P,n,s*(1+.05*q),u,v,960,y);write(P,L[6],960,860,390,t,22.41,40.,col=WHT,side=BLK,depth=12);Q[:,i*640:(i+1)*640]=P[:,640:1280]
        for x in(640,1280):l=np.clip(5-np.abs(gx_-x),0,1)[...,None];Q=Q*(1-l)+l*BLK
        b=1+.03*math.exp(-max(0,t-22.41)*11);Q=cv2.warpAffine(Q.astype(f32),f32([[b,0,960*(1-b)],[0,b,540*(1-b)]]),(W,H),borderMode=cv2.BORDER_REPLICATE);F=F*(1-k)+Q*k
    return F
CW,CHT=1300,820;LX,LY,LW,LH=74,40,1152,648;HB=((445,556),(855,556));CS=.80;CC_=(960.,570.)
def cass():
    "the cassette: body, and what lies over its label (4 channels each)"
    k=2;b=Image.new('L',(CW*k,CHT*k));d=ImageDraw.Draw(b);d.rounded_rectangle([2*k,2*k,(CW-2)*k,(CHT-2)*k],36*k,fill=255);a=np.asarray(b.resize((CW,CHT),Image.LANCZOS)).astype(f32)/255
    c=np.ones((CHT,CW),f32)*.085;n=np.random.default_rng(3).normal(size=(CHT,CW)).astype(f32);c+=.012*G(n,.8);e=cv2.erode(a,np.ones((9,9)));c+=np.clip(a-G(e,2),0,1)*np.linspace(.55,.05,CHT,dtype=f32)[:,None]
    t=Image.new('L',(CW*k,CHT*k));d=ImageDraw.Draw(t);d.polygon([(250*k,CHT*k),(292*k,706*k),(1008*k,706*k),(1050*k,CHT*k)],fill=255);q=np.asarray(t.resize((CW,CHT),Image.LANCZOS)).astype(f32)/255;c=c*(1-q)+q*.13+np.clip(q-G(q,3),0,1)*.55
    im=Image.fromarray(np.uint8(np.clip(c,0,1)*255)).resize((CW*k,CHT*k));d=ImageDraw.Draw(im)
    for x,y in((40,38),(1260,38),(40,782),(1260,782),(650,770)):
        d.ellipse([(x-15)*k,(y-15)*k,(x+15)*k,(y+15)*k],fill=70);d.ellipse([(x-12)*k,(y-12)*k,(x+12)*k,(y+12)*k],fill=120);d.line([((x-7)*k,(y-5)*k),((x+7)*k,(y+5)*k)],fill=20,width=5);d.line([((x+5)*k,(y-7)*k),((x-5)*k,(y+7)*k)],fill=20,width=5)
    for x,r in((370,20),(930,20),(505,14),(795,14)):d.ellipse([(x-r)*k,(766-r)*k,(x+r)*k,(766+r)*k],fill=236)
    body=np.dstack([np.repeat((np.asarray(im.resize((CW,CHT),Image.LANCZOS)).astype(f32)/255)[...,None],3,2)*a[...,None],a])
    o=Image.new('RGBA',(CW*k,CHT*k));d=ImageDraw.Draw(o);d.rectangle([LX*k,(LY+566)*k,(LX+LW)*k,(LY+LH)*k],fill=(219,11,22,255));d.rectangle([LX*k,(LY+556)*k,(LX+LW)*k,(LY+562)*k],fill=(245,243,240,255));f=ImageFont.truetype(ROCK,62*k);d.text(((LX+34)*k,(LY+606)*k),'godrap.tv',font=f,fill=(245,243,240,255),anchor='lm');d.text(((LX+LW-34)*k,(LY+606)*k),'side A',font=f,fill=(245,243,240,255),anchor='rm')
    x0,y0,x1,y1=320,466,980,646;d.rounded_rectangle([x0*k,y0*k,x1*k,y1*k],52*k,fill=(245,243,240,255));d.rounded_rectangle([(x0+9)*k,(y0+9)*k,(x1-9)*k,(y1-9)*k],44*k,fill=(16,15,17,255))
    o=np.asarray(o.resize((CW,CHT),Image.LANCZOS)).astype(f32)/255;o=np.dstack([o[...,2::-1]*o[...,3:],o[...,3]]);g=np.random.default_rng(3).normal(size=(CHT//2,CW//2)).astype(f32);return body.astype(f32),o.astype(f32)
def over(F,im,M,op=1.):
    r=warp(im,M)
    if r:r,S=r;F[S]=F[S]*(1-r[...,3:]*op)+r[...,:3]*op
OLD=['v14/full.mp4']
if os.path.exists('g5/main.mp4'):OLD[0]='g5/main.mp4'
@lru_cache(12)
def old(n):
    c=cv2.VideoCapture(OLD[0]);c.set(cv2.CAP_PROP_POS_FRAMES,n);q,x=c.read();return x.astype(f32)/255
CUTS=((23.30,20.05),(23.62,17.10),(23.945,15.75),(24.27,8.62),(24.59,5.55),(24.91,3.20))      # backwards through the film, two scenes to a beat
def lab(t):
    if t<CUTS[0][0]:return tri5(t)
    a=[c for c in CUTS if t>=c[0]][-1];I=old(max(0,int(round((a[1]-(t-a[0]))*FPS)))).copy();n=int(round(t*FPS));g=np.random.default_rng(n)      # wound back: the lines of the picture tear
    for _ in range(3):
        y=int(g.uniform(0,H-90));h=int(g.uniform(16,80));I[y:y+h]=np.roll(I[y:y+h],int(g.uniform(-70,70)),1);I[y:y+5]=I[y:y+5]*.3+.7
    return I
def tilt(t):
    "it leans with every echo of the word"
    return .115*spring(t-23.33,1.5,5.5)*(t>23.33)-.215*spring(t-23.975,1.5,5.5)*(t>23.975)+.100*spring(t-24.60,1.6,6.)*(t>24.60)
def winds(t):return -(2.0*max(0,t-22.9)+9.5*max(0,t-23.3)**1.35)
def tapeview(t):
    e=1-(1-cl((t-ZA)/.72))**3;u=cl((t-25.06)/.55)**2.3;a=tilt(t);c,s=math.cos(a),math.sin(a);P=lambda x,y:(CC_[0]+((x-CW/2)*c-(y-CHT/2)*s)*CS,CC_[1]+((x-CW/2)*s+(y-CHT/2)*c)*CS)
    lx,ly=P(LX+LW/2,LY+LH/2);hx,hy=P(*HB[1]);z0=W/(LW*CS);z=math.exp(math.log(z0)*(1-e))*(1+.018*max(0,t-ZA-.6))*math.exp(math.log(34.)*u)
    if u<=0:look(z,lx,ly,mix(960,lx,e),mix(540,ly,e))
    else:look(z,hx,hy,mix(hx,960,u),mix(hy,540,u))
    F=room();body,ov=once('cass',cass);M=mat(*CC_,CS,CS,a,CW,CHT);sh=np.zeros((H,W),f32);r=warp(body[...,3],mat(CC_[0]+20,CC_[1]+30,CS,CS,a,CW,CHT))
    if r:sh[r[1]]=r[0]
    F*=(1-.42*cv2.resize(G(cv2.resize(sh,(W//4,H//4)),max(3,7*min(C.z,3))),(W,H)))[...,None]
    if t>23.2 and u<.8:                                                            # the word, once on either side
        kw=dict(depth=13);red(F,L[6],212,330,310,t,23.33,40.,ang=.115,**kw);blk(F,L[6],1712,330,310,t,23.975,40.,ang=-.10,**kw);blk(F,L[6],212,800,310,t,24.60,40.,**kw);red(F,L[6],1712,800,310,t,24.93,40.,**kw)
    over(F,body,M);I=lab(t) if u<.7 else full(RED);T=mat(lx,ly,CS*LW/W,CS*LH/H,a,W,H);r=warp(np.dstack([I,np.ones((H,W),f32)]).astype(f32),T)
    if r:r,S=r;F[S]=F[S]*(1-r[...,3:])+r[...,:3]
    k=ss(ZA+.02,ZA+.24,t);over(F,ov,M,k);w=winds(t);p=cl((t-23.2)/1.8)
    if k>0:                                                                        # the reels
        clip=np.zeros((H,W),f32);r=warp(once('win',lambda:cv2.GaussianBlur(cv2.rectangle(np.zeros((CHT,CW),f32),(332,478),(968,634),1.,-1),(0,0),1.)),M)
        if r:clip[r[1]]=r[0]
        for i,(x,y) in enumerate(HB):
            X,Y=P(x,y);R=mix((176,92)[i],(92,176)[i],p)*CS;m=disc(X,Y,R)*clip*k;rr=np.hypot(wx()-X,wy()-Y);F=F*(1-m[...,None])+m[...,None]*(.17+.05*np.sin(rr*1.9)*(C.z<4))[...,None]*A([1.,.95,1.05],f32)
            red_=ss(24.86,25.0,t);h=disc(X,Y,56*CS)*k;F=F*(1-h[...,None])+h[...,None]*WHT;h=disc(X,Y,47*CS)*k;col=mix(BLK*4,RED*1.02,red_);F=F*(1-h[...,None])+h[...,None]*col
            for j in range(6):
                an=w+a+j*math.pi/3;q0,q1=28*CS,48*CS;nx,ny=-math.sin(an)*5*CS,math.cos(an)*5*CS;vx,vy=math.cos(an),math.sin(an);poly(F,[[(X+vx*q0+nx,Y+vy*q0+ny),(X+vx*q1+nx,Y+vy*q1+ny),(X+vx*q1-nx,Y+vy*q1-ny),(X+vx*q0-nx,Y+vy*q0-ny)]],WHT,k*(1-ss(.35,.7,u)))
    g=((wx()-CC_[0])*.85+(wy()-CC_[1])*.5)/620;x=mix(-1.7,1.9,cl((t-22.95)/.6));sh=(np.exp(-((g-x)/.10)**2)*.30+np.exp(-((g-x+.26)/.045)**2)*.18)*(0<cl((t-22.95)/.6)<1);r=warp(body[...,3],M)
    if r and np.any(sh):F[r[1]]+=(r[0]*sh[r[1]])[...,None]
    look();k=ss(.80,1.,u)
    if k>0:F=F*(1-k)+sunset(t)*k
    return F
# ----------------------------------------------------------------
def film(t):
    look()
    if t<1.36:F=s0(t);s0_top(F,t);return F
    if t<1.74:F=slats(s0(t),s1(t),cl((t-1.36)/.38));s0_top(F,t);return F
    if t<7.14:return film14(t)
    if t<7.60:
        A_=s3(t);B=s4(t);o=ss(7.14,7.52,t);cx,cy,r=mix(1450,SUN[0],o),mix(620,SUN[1],o),1.2*mix(0,SUN[2],o);m=disc(cx,cy,mix(0,2600,ss(7.26,7.60,t)) if t>7.42 else r,8);k=ss(7.42,7.56,t);m=np.maximum(m,k)[...,None];return np.minimum(A_,1.2)*(1-m)+B*m
    if t<9.44:return s4(t)
    if t<9.86:return headlight(t)
    if t<10.36:return s5p(t)
    if t<10.70:return slide(s5p,s5q,t,10.36,10.70)
    if t<11.02:return s5q(t)
    if t<11.46:
        F,I,d,u,z,cx,cy=nest(s5q,s5,t,11.02,11.46,*WAT,20,23,34.);m=np.clip((1-d)*7,0,1)*ss(.05,.35,u);return F*(1-m[...,None])+I*m[...,None]
    if 15.06<=t<17.40:return strap(t)
    if t<E0:return film14(t)
    if t<ZA:return tri5(t)
    if t<ZB:return tapeview(t)
    return last(t)
_f=_s[_s.index('def film(t):'):];film14=None;exec(_f[:_f.index('\nR89=')].replace('def film(t):','def film14(t):'))
def frame(n):
    t=n/FPS;m=1;FT[0]=t
    for a,b,k in((0,.5,3),(3.36,3.90,12),(4.76,5.22,14),(5.42,5.70,8),(6.08,6.28,5),(6.5,6.76,12),(7.14,7.6,3),(7.6,8.84,2),(8.84,9.04,8),(9.04,9.44,2),(9.44,9.88,10),(10.4,10.7,2),(11.02,11.48,12),(12.6,12.94,4),(16.18,16.32,3),(16.86,17.14,10),(17.14,17.36,4),(17.36,17.8,8),(18.7,19.4,3),(20.9,21.28,6),(E0,EC[0]+.04,7),(EC[1]-.17,EC[1]+.04,5),(22.36,22.5,3),(ZA,ZA+.7,10),(23.3,25.06,3),(25.06,ZB,12),(ZB,ZB+.4,5),(ZB+.4,30,2)):
        if a<=t<b:m=k;break
    F=sum(film(t+j/m/FPS*.55) for j in range(m))/m;b=1+.010*bt(t,9.);F=cv2.warpAffine(F.astype(f32),f32([[b,0,960*(1-b)],[0,b,540*(1-b)]]),(W,H),borderMode=cv2.BORDER_REPLICATE);mark(F,t);return post(F,n)
if __name__=='__main__':
    if sys.argv[1]=='s':
        for a in map(float,sys.argv[2:]):cv2.imwrite(f'g5/st/{a:05.2f}.jpg',frame(int(round(a*FPS))),[1,92])
    else:
        a,b=int(sys.argv[2]),min(N,int(sys.argv[3]));p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -crf 13 -pix_fmt yuv420p g5/r{a:04d}.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(a,b):p.stdin.write(frame(n).tobytes())
        p.stdin.close();p.wait()
    if MISS:print('missing',len(MISS),sorted(MISS)[:6])
