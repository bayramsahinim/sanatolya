"Three cars, one red sun. t is film time; the song starts at 10.054 and every beat is .4724 long"
import sys,os,subprocess;sys.path[:0]=['v11','.']
_s=open('v14/movie.py').read();exec(_s[:_s.index('if __name__')])
import e11
FPS=25;N=900;BE=.4724;e11.BT=BE*np.arange(76);NITE=A([.055,.050,.060],f32);CJ='/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
# ---------------------------------------------------------------- pictures
@lru_cache(None)
def npy(k):
    x=np.load(f'td/p/{k}.npy').astype(f32)
    if k=='post':x[:,992:,3]=0;x[:713,893:,3]=0;x=x[:,:1010].copy()
    return x
WH=dict(evo=[(1211,841,95,132),(1884,814,44,97)],z=[(1205,1038,141,158),(2070,929,61,136)],lean=[(1083,1898,260,267)],post=[(460,1040,88,250)])
def spin(k,phi,arc=.5):
    "the wheels of a photograph turn: the rim is put upright, turned and laid back into its ellipse"
    x=npy(k).copy()
    for cx,cy,a,b in WH[k]:
        r=int(max(a,b)*1.08);x0,y0=max(0,cx-r),max(0,cy-r);P=x[y0:cy+r,x0:cx+r,:3].copy();h,w=P.shape[:2];o=0;n=7 if arc<1 else 18;T=A([[1,0,cx-x0],[0,1,cy-y0],[0,0,1.]]);S=np.diag([a,b,1.])
        for j in range(n):
            q=phi+arc*(j/(n-1)-.5);R=A([[math.cos(q),-math.sin(q),0],[math.sin(q),math.cos(q),0],[0,0,1.]]);o=o+cv2.warpAffine(P,f32((T@S@R@np.linalg.inv(S)@np.linalg.inv(T))[:2]),(w,h),borderMode=cv2.BORDER_REFLECT)
        y,z=np.mgrid[0:h,0:w].astype(f32);d=np.hypot((z-cx+x0)/a,(y-cy+y0)/b);m=np.clip((1-d)*a/3,0,1)[...,None];x[y0:cy+r,x0:cx+r,:3]=P*(1-m)+o/n*m
    return x
def put(F,q,M,op=1.,gain=1.,add=0.,cut=None):
    r=warp(q,M)
    if r is None:return
    r,S=r;a=np.clip(r[...,3:],0,1)*op
    if cut is not None:a=a*cut[S][...,None]
    c=np.where(r[...,3:]>.02,r[...,:3],0)*gain+add;F[S]=F[S]*(1-a)+c*a
def pmat(s,u,v,x,y,ang=0.):
    "the picture point u,v stands at the world point x,y"
    c,n=math.cos(ang)*s*C.z,math.sin(ang)*s*C.z;M=A([[c,-n,0],[n,c,0.]]);M[:,2]=A([C.z*x+C.x,C.z*y+C.y])-M[:,:2]@A([u,v]);return M
def foto(F,k,s,u,v,x,y,ang=0.,phi=None,arc=.5,**kw):put(F,npy(k) if phi is None else spin(k,phi,arc),pmat(s,u,v,x,y,ang),**kw)
@lru_cache(6)
def spr(i):
    x=cv2.imread(f'td/sp/{i:05d}.jpg').astype(f32)/255;return np.dstack([x,cv2.imread(f'td/sp/{i:05d}.png',0).astype(f32)/255])
def clip(F,i,s,X,Y,**kw):
    if i<2349 and i>2300:kw['cut']=np.clip((Y+800*s-wy())/90,0,1)
    i=float(i);j=int(i);f=i-j;put(F,spr(j) if f<.12 else spr(j+1) if f>.88 else spr(j)*(1-f)+spr(j+1)*f,A([[C.z*s,0,C.z*X+C.x],[0,C.z*s,C.z*Y+C.y]]),**kw)
def shad(F,x,y,rx,ry,k=.5):F*=(1-k*np.exp(-(((wx()-x)/rx)**4+((wy()-y)/ry)**2)))[...,None]
# ---------------------------------------------------------------- smoke, marks, speed
def fbm(h,w,seed,s0=64):
    g=np.random.default_rng(seed);o=0;a=1.
    for k in range(5):n=s0>>k;o=o+a*cv2.resize(g.normal(size=(h//n+3,w//n+3)).astype(f32),(w,h),interpolation=cv2.INTER_CUBIC);a*=.56
    return (o-o.min())/(o.max()-o.min())
def puffs():
    R=[]
    for j in range(5):
        n=fbm(320,320,j+20,96);y,x=np.mgrid[-1:1:320j,-1:1:320j].astype(f32);d=np.hypot(x,y);a=np.clip((1-d)*1.7,0,1)**1.3*np.clip((n-.22-.35*d**2)*3.,0,1);l=np.clip(.62+.55*n-.22*y,0,1);R.append(np.dstack([l*.985,l*.985,l,a]))
    return R
def smoke(F,pos,t,t0,t1,vx=0,vy=-60,rate=22,size=330,life=1.3,op=.75,gain=1.,seed=0,tint=None):
    "puffs that leave the tyres, swell and thin out; pos may move"
    for j in range(int(max(0,(min(t,t1)-t0)*rate))+1):
        e=t0+j/rate;q=t-e
        if e>t1 or q<0 or q>life:continue
        g=np.random.default_rng(j*7+seed);x,y=pos(e) if callable(pos) else pos;u=q/life;P=once('puffs',puffs)[g.integers(5)];s=size/320*(.35+1.15*u**.6)*g.uniform(.75,1.3)
        put(F,P,mat(x+vx*q*g.uniform(.6,1.3)+g.uniform(-30,30),y+vy*q*g.uniform(.5,1.4)+g.uniform(-14,14),s,s,g.uniform(0,6)+q*g.uniform(-.8,.8),320,320),op=op*cl(q/.06)*(1-u)**1.2,gain=gain if tint is None else gain*tint)
def flood(FA,FB,t,a,b,dark=False,seed=3):
    "smoke rolls over one picture and thins out over the next"
    u=cl((t-a)/(b-a));n=once(('fl',seed),lambda:fbm(H//2+200,W//2+400,seed,256));k=int(200*u);v=cv2.resize(n[100:100+H//2,200-k:200-k+W//2],(W,H));c=(.60+.42*v)[...,None]*A([.99,.99,1.],f32)
    if dark:c=c*mix(1.,.07,ss(.2,.75,u))
    m1=np.clip((u*2.6-.35-(1-v)*1.1)*2.2,0,1)[...,None];m2=np.clip(((u-.42)*2.6-.30-v*1.0)*2.2,0,1)[...,None];F=FA*(1-m1)+c*m1;return F*(1-m2)+FB*m2
def marks(F,cx,cy,rx,ry,a0,a1,w=22,op=.85,gap=.13,col=BLK):
    "two black lines of rubber on the floor"
    if a1-a0<.01:return
    a=np.linspace(a0,a1,max(8,int(abs(a1-a0)*40)));m=np.zeros((H,W),np.uint8)
    for g in(0,gap):
        x=C.z*(cx+rx*(1-g)*np.cos(a))+C.x;y=C.z*(cy+ry*(1-g)*np.sin(a))+C.y;p=np.stack([x,y],1);th=np.clip(w*C.z*(.55+.45*np.sin(a)),2,90).astype(int)
        for i in range(len(a)-1):cv2.line(m,tuple(int(v) for v in p[i]),tuple(int(v) for v in p[i+1]),255,int(th[i]),cv2.LINE_AA)
    n=once('mk',lambda:np.clip((fbm(H,W,9,16)-.30)*5,0,1));lay(F,col,G(m.astype(f32)/255,.8)*op*(.35+.65*n))
def rush(F,t,v,y0=80,y1=1000,n=30,seed=4,ang=0.,op=.9):
    "speed: long strokes of ink running past"
    g=np.random.default_rng(seed);c,s=math.cos(ang),math.sin(ang);X,Y=wx()-960,wy()-540;xr=X*c+Y*s+960;yr=-X*s+Y*c+540
    for j in range(n):
        y=g.uniform(y0,y1);L=g.uniform(260,1000);w=g.uniform(1.2,6.5);k=g.uniform(.7,1.5);x=(g.uniform(0,3600)+v*k*t)%3600-900;m=np.clip(w/2-np.abs(yr-y)+.5,0,1)*np.clip((xr-x)/200,0,1)*np.clip((x+L-xr)/60,0,1)*op;lay(F,RED if j%3==0 else BLK,m)
def flare(F,x,y,k,r=26,ln=330):
    X,Y=np.abs(wx()-x),np.abs(wy()-y);d=np.hypot(X,Y);F+=((np.exp(-(d/r)**1.3)*1.4+.55*np.exp(-d/(r*4))+.9*np.exp(-Y/3.2)*np.exp(-X/ln)+.45*np.exp(-X/2.6)*np.exp(-Y/(ln*.35)))*k)[...,None]*A([1.,1.,1.],f32)
def drift(F,x,y,wid,t,t0,t1=99,ang=0.,fr=620,col=RED,side=BLK,txt='Drift'):
    "the word comes in sideways and leaves its own rubber behind"
    if t<t0-.10 or t>t1+.14:return
    p=lambda q:(x+fr*math.exp(-7.5*(q+.10)),y-.10*fr*math.exp(-6*(q+.10)),ang-.55*math.copysign(1,fr)*math.exp(-6.5*(q+.10))*math.cos(5*(q+.10)));q=t-t0;w=word(txt,False,520);s=wid/(w['w']-2*w['P']);o=1-ss(t1,t1+.14,t)
    for j in range(9,0,-1):
        z=q-.022*j
        if z>-.10:a=p(z);stamp(F,w['m'],mat(a[0],a[1],s,s,a[2],w['w'],w['h']),BLK,.10*o*math.exp(-max(0,q)*3.))
    a=p(q)
    for i in range(7,0,-1):stamp(F,w['m'],mat(a[0]+1.1*i,a[1]+2.*i,s,s,a[2],w['w'],w['h']),side,o)
    stamp(F,w['c'],mat(a[0],a[1],s,s,a[2],w['w'],w['h']),col,o)
@lru_cache(None)
def kan(txt,size=300):
    f=ImageFont.truetype(CJ,size);im=Image.new('L',(size+60,int(size*1.06)*len(txt)+60));d=ImageDraw.Draw(im)
    for i,c in enumerate(txt):d.text((30,20+int(size*1.06)*i),c,font=f,fill=255,stroke_width=7,stroke_fill=255)
    m=A(im).astype(f32)/255;h,w=m.shape;n=fbm(h,w,len(txt)+31,16);return m*np.clip((n-.22)*5,0,1)
def kanji(F,txt,x,y,h,t,t0,t1,col=RED):
    "a column of Japanese, stamped like a seal"
    if t<t0 or t>t1+.15:return
    m=kan(txt);s=h/m.shape[0];q=t-t0;z=s*(1+.5*math.exp(-q*16));stamp(F,m,mat(x,y,z,z,0,m.shape[1],m.shape[0]),col,cl(q/.06)*(1-ss(t1,t1+.15,t)))
def whip(fa,fb,t,a,b,d=1,k=18):
    "the camera runs to the next picture (d=1 right, -1 left)"
    A_,B=fa(t),fb(t);X=np.concatenate([A_,B] if d>0 else [B,A_],1);o=0
    for j in range(k):
        u=ss(a,b,t+j/k/FPS*.7);x=(u if d>0 else 1-u)*W;i=min(W-1,int(x));f=x-i;o=o+X[:,i:i+W]*(1-f)+X[:,i+1:i+1+W]*f
    return o/k
def nline(F,parts,cx,cy,wid,t,t1):
    "handwriting over a night picture, with a dark edge so that it can be read"
    B=np.zeros((H,W,3),f32);line(B,parts,cx,cy,wid,t,t1,col=A([1.,1.,1.],f32));k=B[...,0]
    if k.max()<=0:return
    s=cv2.resize(k,(W//4,H//4),interpolation=3);s=np.clip(cv2.resize(G(s,4)*2.2+G(s,1.3)*1.2,(W,H)),0,1)[...,None]*.88;F[:]=F*(1-s)+s*BLK;F[:]=F*(1-k[...,None])+k[...,None]*WHT*1.04
def night(F=None):
    F=full(NITE);F*=(1-.45*np.clip((wy()-800)/300,0,1))[...,None];return F
PH=lambda t,v=26.:-t*v
# ---------------------------------------------------------------- 1. the lights go on
HL,HR=(1182,758),(1925,720);S1=.74;P1=(1130.,612.)
def s1(t):
    sv=(C.z,C.x,C.y);u=eo(0,1.7,t);z=mix(1.75,1.,u)*(1+.012*t)
    if sv==(1.,0.,0.):look(z,mix(P1[0]+90,960,u),mix(P1[1]-10,540,u))
    F=room();sun(F,1180,mix(760,455,eo(-.1,1.5,t)),400*(1+.025*bt(t)));shad(F,1210,880,760,46,.72)
    b=3*math.sin(t*9)*math.exp(-1.2*t);foto(F,'rx',S1,*HL,P1[0],P1[1]+b)
    g=.30+.95*bt(t,6.)+.35*bt(t+BE/2,8.)*(t<3.1)
    for h,k in((HL,1.),(HR,.8)):flare(F,P1[0]+(h[0]-HL[0])*S1,P1[1]+b+(h[1]-HL[1])*S1,g*k)
    smoke(F,(430,880),t,-.9,3.6,vx=-60,vy=-36,rate=9,size=300,life=1.7,op=.55)
    if sv==(1.,0.,0.):look()
    if sv==(1.,0.,0.):w1(F,t)
    return F
def w1(F,t):line(F,[('*',1.52),('*',1.72)],330,170,480,t,3.12);line(F,[('*',2.30),('*',2.55),('*',2.85)],390,985,560,t,3.12)
# ---------------------------------------------------------------- 2. Tokyo
def city(i,z,cx=960,cy=404,dim=1.):
    x=once(('ni',i),lambda:cv2.imread(f'td/ni/{i:05d}.jpg').astype(f32)/255);s=1080/808*z*C.z;M=f32([[s,0,960*C.z+C.x-cx*s],[0,s,540*C.z+C.y-cy*s]]);return cv2.warpAffine(x,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)*dim
SU=(1390.,500.,400.)
def s2(t):
    i=int(min(6013,5960+max(0,t-3.05)*27));F=city(i,mix(1.22,1.04,ss(3.0,5.0,t)));F=F*(.55+.45*np.clip(np.abs(wy()-560)/520,0,1))[...,None]
    nline(F,[('*',3.24),('*',3.60),('*',3.86),('*',4.10)],960,215,900,t,5.2)
    red(F,'*',900,590,1240,t,4.38,5.2,depth=18);kanji(F,'東京',1740,560,560,t,4.46,5.2,WHT);return F
def s12_(t):
    F,I,d,u,z,cx,cy=nest(s1,s2,t,3.00,3.70,P1[0],P1[1],46,40,26.);m=np.clip((1-d)*5,0,1)*ss(.10,.5,u);F=F*(1-m[...,None])+I*m[...,None];g=np.exp(-np.clip(d-.25,0,None)**2*1.1)*(1-ss(.35,.95,u))*1.0+np.exp(-((d-1)/.16)**2)*.8*(1-ss(.8,1,u));return F+g[...,None]*1.1
def s2x(t):
    "the sun comes up over the city and the white room comes out of it"
    F=s2(t);r=SU[2]*eo(4.62,4.92,t);R=mix(0,2300,ei(4.86,5.16,t))
    if R>r*.98:
        B=s3(t);m=disc(SU[0],SU[1],R,14)[...,None];F=F*(1-m)+B*m;k=np.exp(-((np.hypot(gx_-SU[0],gy_-SU[1])-R)/30)**2)[...,None];F=F*(1-k)+k*RED*1.1
    else:sun(F,SU[0],SU[1],r)
    return F
# ---------------------------------------------------------------- 3. seen it, mean it, go
def s3(t):
    F=room();o=ss(6.08,6.46,t);sun(F,mix(SU[0],960,o),mix(500,440,o),mix(400,430,o)*(1+.03*bt(t)))
    if o<1:foto(F,'guy',.86*(1+.02*(t-5)),1480,1320,1400+900*o,1112+520*(1-eo(4.90,5.26,t)))
    line(F,[('*',4.90),('*',5.35)],380,215,400,t,6.05);red(F,'*',500,480,800,t,5.66,6.08,depth=17);line(F,[('*',5.95)],850,740,170,t,6.08)
    if o>0:doors(F,t,o)
    return F
def doors(F,t,o,open_=0.):
    q=npy('face');s=.90*(1+.022*(t-6.4));d=1250*(1-o)+1400*open_
    for sd in(0,1):
        cut=(wx()<960-d if sd==0 else wx()>=960+d).astype(f32);put(F,q,pmat(s,1170,1320,960+(d if sd else -d),1110),cut=cut)
    if open_<.02:nline(F,[('*',6.17),('*',6.45)],330,1005,400,t,7.10);red(F,'*',1010,790,820,t,6.70,7.10,depth=17);line(F,[('*',6.92)],1600,960,150,t,7.10)
def s5(t):
    F=room();sun(F,960,440,430*(1+.03*bt(t)));shad(F,960,925,830,40,.7);foto(F,'wide',.98,1199,973,960,935)
    line(F,[('*',7.12),('*',7.38),('*',7.55)],300,150,470,t,8.9);line(F,[('*',7.80),('*',8.08),('*',8.32)],1640,150,470,t,8.9);write(F,'*',800,250,430,t,8.54,9.3,col=WHT,side=BLK,depth=17)
    k=ss(7.08,7.52,t)
    if k<1:doors(F,t,1.,k)
    return F
# ---------------------------------------------------------------- 4. the race
def s6(t):
    F=room();sun(F,1010,660,345*(1+.04*bt(t)));rush(F,t,2600,60,860,26,4);y=600+5*math.sin(t*31)+3*math.sin(t*47);x=1010-70*ss(9.2,10.9,t)
    blk(F,'*',430,215,640,t,8.92,10.9,depth=14);line(F,[('*',9.22)],815,250,95,t,10.9);red(F,'*',1370,235,960,t,9.52,10.9,depth=17)
    shad(F,x,892,800,34,.75);smoke(F,(x+650,850),t,8.7,11.4,vx=900,vy=-60,rate=26,size=330,life=.95,op=.8);foto(F,'evo',.90*(1+.045*(t-9)),1164,705,x,y,.008*math.sin(t*19),phi=PH(t));smoke(F,(x+60,870),t,8.7,11.4,vx=1100,vy=-20,rate=16,size=190,life=.7,op=.6,seed=5)
    return F
def s7(t):
    F=room();i=min(2348,max(2309,2310+(t-11.16)*24));u=cl((t-11.1)/1.6)
    marks(F,760,560,980,300,2.5-1.55*u,2.5,26);clipx=1.30
    for t0,x,y,a in((11.38,1430,200,-.10),(12.02,1540,480,-.05),(12.50,1500,770,.05)):drift(F,x,y,630,t,t0,12.86,a,fr=-700)
    p=lambda e:(330-60*cl((e-11.1)/1.6)+60,860-40*cl((e-11.1)/1.6));smoke(F,p,t,11.0,12.8,vx=-160,vy=-90,rate=24,size=420,life=1.1,op=.75);clip(F,i,1.16,-40,70);smoke(F,p,t,11.0,12.8,vx=60,vy=-50,rate=14,size=300,life=.9,op=.6,seed=9);return F
def s8(t):
    F=room();sun(F,1150,610,300*(1+.04*bt(t)));rush(F,t,-2300,40,1000,26,8,ang=.16);i=min(2677,max(2626,2628+(t-12.86)*25))
    blk(F,'*',400,190,560,t,12.86,15.2,depth=14);line(F,[('*',13.08)],745,225,90,t,15.2);red(F,'*',1420,215,900,t,13.30,15.2,depth=17)
    q=lambda e:(300,760);smoke(F,(330,800),t,12.7,15.3,vx=-700,vy=-60,rate=24,size=320,life=.9,op=.7);clip(F,i,1.42,-520,-60);return F
# ---------------------------------------------------------------- 5. the other one comes past and keeps turning
def s9(t):
    F=room();a=3.3*cl((t-14.7)/1.8)**.8;marks(F,960,800,1010,230,-1.0,-1.0+a*1.9,24)
    for t0,x,a,f in((15.10,350,-.10,500),(15.78,960,-.03,500),(16.26,1570,.07,500)):drift(F,x,210,540,t,t0,16.9,a,fr=f)
    if t>14.86:
        i=min(1969,max(1935,1935+(t-14.80)*20.5));X=-60;p=lambda e:(X+330,880);smoke(F,(X+400,900),t,14.9,17,vx=-190,vy=-110,rate=26,size=470,life=1.3,op=.8);clip(F,i,1.5,X,-30);smoke(F,(X+440,930),t,14.9,17,vx=-60,vy=-70,rate=18,size=360,life=1.1,op=.7,seed=3)
    return F
# ---------------------------------------------------------------- 6. the same words at night
TL=(1639,622);SK=(.93,-61.,-20.)
def s10(t):
    F=night();b=bt(t,5.);g=.55+.75*b;x,y=TL[0]*SK[0]+SK[1],TL[1]*SK[0]+SK[2];d=np.hypot(wx()-x,(wy()-y));F+=(np.exp(-d/420)*.20*g)[...,None]*A([.12,.08,1.],f32)
    M=A([[C.z*SK[0],0,C.z*SK[1]+C.x],[0,C.z*SK[0],C.z*SK[2]+C.y]]);put(F,npy('sky'),M,gain=mix(.10,.62,ss(16.6,17.3,t))+.10*b)
    for u,v,r in((1639,622,1.),(1752,630,.8),(2094,630,1.)):
        X,Y=u*SK[0]+SK[1],v*SK[0]+SK[2];e=np.hypot(wx()-X,(wy()-Y)/1.18);F+=((np.exp(-(e/40)**2)*.35+np.exp(-np.abs(e-46)/9)*.75+np.exp(-e/130)*.33)*g*r)[...,None]*A([.10,.06,1.],f32)
    smoke(F,(1180,1060),t,16.5,19,vx=160,vy=-120,rate=9,size=460,life=1.9,op=.35,tint=A([.35,.33,.9],f32))
    if C.z==1.:w10(F,t)
    return F
O2=15.117
def w10(F,t):line(F,[('*',1.60+O2),('*',1.76+O2),('*',2.28+O2),('*',2.58+O2),('*',2.87+O2)],640,115,1010,t,18.30,col=WHT)
def s11(t):
    i=int(min(969,908+max(0,t-18.0)*28));u=ss(18.1,20.2,t);F=city(i,mix(1.30,1.06,u),960,mix(400,385,u));F=F*(.62+.38*np.clip((wy()-420)/360,0,1))[...,None]
    r=1-ss(18.35,18.95,t)
    if r>0:F=F*(1-r[...,None] if hasattr(r,'shape') else 1-.8*r)+.8*r*(F.mean(2,keepdims=True)*1.3+.25)*RED
    nline(F,[('*',18.38),('*',18.76),('*',18.98),('*',19.22)],760,100,600,t,20.3);red(F,'*',820,345,820,t,19.50,20.3,depth=18);kanji(F,'東京',1690,330,480,t,19.58,20.3,WHT)
    return F
def s1011(t):
    x,y=TL[0]*SK[0]+SK[1],TL[1]*SK[0]+SK[2];F,I,d,u,z,cx,cy=nest(s10,s11,t,17.98,18.72,x,y,50,58,22.);m=np.clip((1-d)*5,0,1)*ss(.08,.45,u);F=F*(1-m[...,None])+I*m[...,None];k=np.exp(-((d-1)/.10)**2)*(1-ss(.85,1,u))*.9;F=F*(1-k[...,None])+k[...,None]*RED*1.15;return F
def s11x(t):
    "its headlights come up to the camera until everything is white"
    k=ei(19.86,20.20,t);F=s11(t);d=np.minimum(np.hypot(gx_-635,(gy_-602)*1.1),np.hypot(gx_-1246,(gy_-602)*1.1));R=2600*k;m=np.clip((R-d)/(260+300*k)+.5*(k>0),0,1)[...,None] if k>0 else 0
    if k>0:F=F*(1-m)+s12(t)*m;F+=(np.exp(-((d-R)/(160+500*k))**2)*1.2*cl(k*12)*(1-k))[...,None]
    return F
# ---------------------------------------------------------------- 7. again: seen it, mean it, go
def s12(t):
    F=room();z=1+.03*(t-20);sun(F,1240,470,430*eo(19.98,20.35,t)*(1+.03*bt(t)));foto(F,'pair',.90*z,2352,1320,1921,1100)
    line(F,[('*',4.88+O2),('*',5.40+O2)],270,225,350,t,21.24);red(F,'*',315,480,540,t,20.80,21.26,depth=16);line(F,[('*',5.95+O2)],460,725,150,t,21.24)
    line(F,[('*',6.17+O2),('*',6.45+O2)],290,225,420,t,22.4);blk(F,'*',320,480,550,t,21.86,22.4,depth=14);line(F,[('*',22.04)],470,725,150,t,22.4);return F
LW=(1630.,851.)
def s13(t):
    F=room();sun(F,1300,430,340*(1+.03*bt(t)));shad(F,1560,1040,560,26,.6);foto(F,'lean',.56,1083,1898,*LW,phi=PH(t,18.)*ss(23.2,23.9,t) if t>23.2 else None,arc=.45*ss(23.2,23.9,t))
    line(F,[('*',7.12+O2),('*',7.38+O2),('*',7.55+O2)],470,215,680,t,23.98);line(F,[('*',7.80+O2),('*',8.08+O2),('*',8.32+O2)],470,400,600,t,23.98);red(F,'*',470,690,560,t,8.58+O2,24.0,depth=18);return F
def s14(t):
    F=room();vx,vy=1340.,770.;X,Y=wx()-vx,wy()-vy;a=np.arctan2(Y,X);r=np.hypot(X,Y);g=np.random.default_rng(6);sun(F,vx,vy,225*(1+.05*bt(t)))
    for j in range(34):
        q=g.uniform(-3.14,3.14);w=g.uniform(.002,.008);v=(g.uniform(0,1)+(t-24)*g.uniform(1.6,2.8))%1.;R=300+1500*v*v;L=120+700*v*v;da=np.abs((a-q+math.pi)%(2*math.pi)-math.pi);lay(F,RED if j%3==0 else BLK,np.clip((w-da)*r/1.5+.5,0,1)*np.clip((r-R)/80,0,1)*np.clip((R+L-r)/40,0,1)*.9)
    jx,jy=4*math.sin(t*37),5*math.sin(t*29);shad(F,330,1040,560,40,.5);foto(F,'post',.95*(1+.03*(t-24)),0,1320,-12+jx,1100+jy,phi=PH(t,30.),arc=2.4);smoke(F,(300,1010),t,23.8,27,vx=-300,vy=-120,rate=20,size=430,life=1.,op=.75)
    blk(F,'*',1300,170,600,t,8.92+O2,26.4,depth=14);line(F,[('*',9.24+O2)],1690,215,95,t,26.4);red(F,'*',1430,425,880,t,9.54+O2,26.4,depth=17);return F
def s1314(t):
    "the wheel rolls across the screen, and it is another car that comes with it"
    u=ss(23.86,24.50,t);px,py=mix(LW[0],424.,u),mix(LW[1],834.,u);R=mix(146.,204.,u)
    zo=R/146.;look();C.z=zo;C.x=px-zo*LW[0];C.y=py-zo*LW[1];FA=s13(t);zi=R/204.;C.z=zi;C.x=px-zi*424.;C.y=py-zi*834.;FB=s14(t);look()
    e=mix(2050.,px,ss(0,.34,u));m=np.clip((gx_-e)/70+.5,0,1);m=np.maximum(m,np.clip((R*.93-np.hypot(gx_-px,gy_-py))/14+.5,0,1)*ss(.1,.4,u));m=np.maximum(m,ss(.80,.99,u))[...,None];return FA*(1-m)+FB*m
# ---------------------------------------------------------------- 8. three slides of one car
def zpos(t):
    p=((26.10,2500,640,-.20),(26.47,1330,740,-.05),(27.15,640,760,.07),(27.62,1010,700,-.02));x,y,a=p[0][1:]
    for t0,X,Y,A_ in p[1:]:k=eo(t0-.22,t0+.34,t);x=mix(x,X,k);y=mix(y,Y,k);a=mix(a,A_,k)+.16*math.sin(math.pi*k)*(1 if X<x else -1)
    return x,y,a
def s15(t):
    F=room();sun(F,960,650,330*(1+.04*bt(t)));u=cl((t-26.2)/1.5);marks(F,960,850,900,150,-.1,-.1+3.4*u,24);x,y,a=zpos(t)
    for t0,X,Y,A_,f in((26.47,480,200,-.09,700),(27.15,1440,215,.06,-700),(27.62,960,215,0,600)):drift(F,X,Y,680 if t0<27.6 else 900,t,t0,(27.10,27.56,28.0)[(26.47,27.15,27.62).index(t0)],A_,fr=f)
    p=lambda e:(zpos(e)[0]+470,zpos(e)[1]+190);q=lambda e:(zpos(e)[0]+40,zpos(e)[1]+230);shad(F,x,y+235,720,36,.7);smoke(F,p,t,26.2,28.2,vx=240,vy=-110,rate=30,size=430,life=1.1,op=.8);foto(F,'z',.66,1145,825,x,y,a,phi=PH(t,22.));smoke(F,q,t,26.2,28.2,vx=60,vy=-60,rate=16,size=260,life=.8,op=.65,seed=4);return F
# ---------------------------------------------------------------- 9. three lanes, three cars, the last three
LN=((27.95,'evo',WHT,-1),(28.24,'rx',RED,1),(28.48,'z',BLK,-1));DR=(30.22,30.90,31.39)
def lane(j,t):
    "one lane 1920 x 360, drawn around y=540"
    t0,k,bg,d=LN[j];F=full(bg*(1.02 if j==0 else 1.));sv=(C.z,C.x,C.y);look();q=t-t0;hit=DR[j];sk=spring(t-hit,1.6,5.) if t>hit else 0.
    rush(F,t+j,-d*2500,380,700,16,j+11,op=.8 if j==0 else .55) if j!=1 else [lay(F,BLK if i%2 else WHT,np.clip(2.5-np.abs(wy()-y),0,1)*.7*(((wx()+2500*t*(1 if i%2 else 1.3)+i*431)%1500)<520)) for i,y in enumerate((392,430,505,560,622,684))]
    x0=1500 if d<0 else 420;x=x0+d*(-1)*900*math.exp(-6*q)*(1 if q>0 else 1);x=x-d*(-60)*cl(q/3);y=560+4*math.sin(t*33+j*2);a=-d*-.16*sk*1.
    s,u,v=dict(evo=(.52,1164,705),rx=(.50,1188,760),z=(.46,1145,840))[k];smoke(F,(x-d*330,650),t,t0,40,vx=-d*800,vy=-40,rate=20,size=240 if t<hit else 340,life=.8,op=.8 if j!=2 else .6);foto(F,k,s,u,v,x,y,a,phi=PH(t,26.) if k in WH else None)
    if k=='rx':
        for h,g in((HL,1.),(HR,.8)):flare(F,x+(h[0]-u)*s,y+(h[1]-v)*s,(.35+.6*bt(t))*g,18,200)
    wxp=600 if d<0 else 1330;w=('*','&','*')[j];cc=(BLK,WHT,WHT)[j];sd=(RED,BLK,RED)[j]
    if t<hit:
        if w=='&':line(F,[('and',t0)],wxp,545,330,t,hit-.14,col=WHT)
        else:write(F,w,wxp,535,(560,0,820)[j],t,t0,hit-.16,col=cc,side=sd,depth=10)
    drift(F,wxp,535,720,t,hit,99,(-.06,.05,-.05)[j],fr=(700,-700,700)[j],col=(RED,WHT,RED)[j],side=(BLK,BLK,WHT*.9)[j])
    C.z,C.x,C.y=sv;return F
def lanes(t):
    F=s15(t) if t<28.8 else full(WHT)
    for j in range(3):
        t0,k,bg,d=LN[j];e=1-ss(t0-.14,t0+.10,t)
        if e>=1:continue
        o=int(round(e*W))*(1 if d<0 else -1);P=lane(j,t)[360:720];y=j*360
        if o>0:F[y:y+360,o:]=P[:,:W-o]
        elif o<0:F[y:y+360,:W+o]=P[:,-o:]
        else:F[y:y+360]=P
        x0,x1=(max(0,o),W+min(0,o))
        for yy in(y,y+360):
            if 0<yy<H:F[yy-3:yy+3,x0:x1]=BLK if j<1 or yy==360 else WHT
    b=1+.03*eb(t);return cv2.warpAffine(F.astype(f32),f32([[b,0,960*(1-b)],[0,b,540*(1-b)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
def tri(t):return lanes(min(t,32.3))
EC=[31.39,32.124,33.069,34.014,34.958];ZA,ZB=31.52,32.124
def last(t):
    "one of them drives by under the name and underlines it with its tyres"
    F=end(t);a=33.02
    if t<a-.4:return F
    x=lambda e:2700-3700*((e-a)/1.75)**1.25 if e>a else 2700.;X=x(t);n=once('mk2',lambda:np.clip((fbm(H,W,12,16)-.27)*5,0,1))
    for y,w,c in((952,15,BLK),(978,8,RED)):
        yy=y+5*np.sin(gx_*.004+.7);m_=np.clip(w/2-np.abs(gy_-yy)+.5,0,1)*np.clip((gx_-X-330)/60,0,1)*(.45+.55*n)*np.clip((gx_-150)/260,0,1)*np.clip((1770-gx_)/260,0,1);lay(F,c,m_)
    smoke(F,lambda e:(x(e)+400,930),t,a,34.9,vx=130,vy=-70,rate=30,size=300,life=1.25,op=.75)
    if -900<X<2650:shad(F,X,955,470,20,.7);foto(F,'evo',.50,1164,705,X,795+3*math.sin(t*31),phi=PH(t,28.));smoke(F,lambda e:(x(e)+40,945),t,a,34.9,vx=300,vy=-20,rate=18,size=150,life=.6,op=.6,seed=5)
    return F
def film(t):
    look()
    if t<3.0:return s1(t)
    if t<3.70:return s12_(t)
    if t<4.60:return s2(t)
    if t<5.16:return s2x(t)
    if t<7.0:return s3(t)
    if t<8.80:return s5(t)
    if t<9.24:return whip(s5,s6,t,8.80,9.24,-1)
    if t<10.72:return s6(t)
    if t<11.42:return flood(s6(t),s7(t),t,10.66,11.42)
    if t<12.70:return s7(t)
    if t<13.06:return whip(s7,s8,t,12.70,13.06,1)
    if t<14.62:return s8(t)
    if t<15.08:return whip(s8,s9,t,14.62,15.08,1)
    if t<16.36:return s9(t)
    if t<17.0:return flood(s9(t),s10(t),t,16.36,17.0,True,5)
    if t<17.98:return s10(t)
    if t<18.72:return s1011(t)
    if t<19.86:return s11(t)
    if t<20.20:return s11x(t)
    if t<22.10:return s12(t)
    if t<22.54:return whip(s12,s13,t,22.10,22.54,1)
    if t<23.86:return s13(t)
    if t<24.50:return s1314(t)
    if t<26.02:return s14(t)
    if t<26.46:return whip(s14,s15,t,26.02,26.46,1)
    if t<27.80:return s15(t)
    if t<ZA:return lanes(t)
    return last(t)
def frame(n):
    t=n/FPS;m=1
    for a,b,k in((3.0,3.72,8),(4.84,5.18,5),(6.08,6.5,5),(7.08,7.54,5),(18.0,18.74,8),(19.86,20.2,3),(23.86,24.48,8),(26.3,27.9,3),(27.8,28.6,3),(ZA,ZB,7),(ZB,ZB+.12,3),(33.0,34.5,9)):
        if a<=t<b:m=k
    F=sum(film(t+j/m/FPS*.55) for j in range(m))/m;b=1+.008*bt(t,9.);F=cv2.warpAffine(F.astype(f32),f32([[b,0,960*(1-b)],[0,b,540*(1-b)]]),(W,H),borderMode=cv2.BORDER_REPLICATE);mark(F,t);return post(F,n)
if __name__=='__main__':
    if sys.argv[1]=='s':
        for a in map(float,sys.argv[2:]):cv2.imwrite(f'td/st/{a:05.2f}.jpg',frame(int(round(a*FPS))),[1,92])
    else:
        a,b=int(sys.argv[2]),min(N,int(sys.argv[3]));p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -crf 13 -pix_fmt yuv420p td/r{a:04d}.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(a,b):p.stdin.write(frame(n).tobytes())
        p.stdin.close();p.wait()
