# ------------------------------------------------ the chorus and his last words
from hmap import pos as hpos,SH,fi
END=68.60;N=int((END-T0)*FPS);BT=[13.11+.6303*k for k in range(-1,104)];C0=54.40
ANC=dict(M=(1330,1845),O=(1330,1885),U=(1330,1905),V=(1330,1895),S=(1300,1880),H=(1390,1660),E=(1330,1800),X=(1330,1820),W=(1330,1880))
def spic(k,p):
    a,b=p//24,p%24;q=k.lower() if k=='E' else k
    if b:
        x=cv2.imread(f'h7/z/{k}{p:04d}.jpg')
        if x is not None:return x.astype(f32)/255
        a+=b>=12
    return pic(f'{q}{a:04d}')
@lru_cache(4)
def cut_(k,p):
    c=clean(grade(spic(k,p)));q=solid(c,7,900);b=np.uint8(q[...,3]>.12);n,l,s,_=cv2.connectedComponentsWithStats(b)   # specks away
    if n>2 and not(k=='W' and p>24*21):
        g=np.isin(l,[j for j in range(1,n) if s[j,4]>2600]).astype(f32);q=q*cv2.dilate(g,np.ones((5,5),np.uint8))[...,None]
    return q
EF=[f'{float(x[:-4]):.4f}' for x in sorted(os.listdir('h4/x')) if x.endswith('.jpg')]
@lru_cache(2)
def cut_e(i):return solid(clean(grade(cv2.imread(f'h4/x/{EF[i]}.jpg').astype(f32)/255)),7,900)
def fig(k,t,z,X,Y,deg=0.,flip=False):
    "the man of a shot: size, where he stands (px of the screen), as a cut-out"
    ax,ay=ANC[k];q=cut_(k,hpos(k,t));z*=1+.012*hit(t,BT);m=rs(z,deg,ax,ay,X-ax,Y-ay)[:2]
    if flip:m=m@np.array([[-1,0,2*ax],[0,1,0],[0,0,1.]],f32)
    return cn(cv2.warpAffine(q,A(*m),(W,H),flags=cv2.INTER_AREA if z<.6 else cv2.INTER_CUBIC,borderMode=0),0,1)
def tw(F,t,ws,cx,cy,size,wid=None,t1=None,v0=None,op=1.,pop=.18):
    "words as in the rest of the film"
    if t<(ws[0][0]-.03 if v0 is None else v0) or (t1 and t>=t1):return
    ws=[w if len(w)>2 else (*w,INK) for w in ws];o=op*(1-ss(t1-.05,t1,t) if t1 else 1.);line(F,t,ws,cx*K,cy*K,size*K*(1+.02*(t-ws[0][0])),INK,wid=wid and wid*K,op=float(o),pop=pop)
def big_(F,t,t0,txt,cx,cy,size,col,wid=None,ang=0.,op=1.):
    "one very large word that comes down hard"
    if t<t0-.03 or op<=0:return
    e=max(0,t-t0);z=1+.42*math.exp(-e*15)+.02*e;s=size*z
    if wid:s=min(size,wid/width(txt,1.))*z
    put(F,txt,cx*K,cy*K,s*K,col,'r',ang,op=float(op*(1 if e>.02 else .85)))
def quake(t,S,a=1.):
    j=sum(math.exp(-(t-q)*12)*math.sin((t-q)*78) for q in S if 0<=t-q<.5);return 13*a*j,8*a*j
def move(F,dx,dy,z=1.,cx=1280,cy=720):
    if not(abs(dx)>.05 or abs(dy)>.05 or abs(z-1)>1e-4):return F
    return cv2.warpAffine(F,A((z,0,cx-z*cx+dx),(0,z,cy-z*cy+dy)),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
# 1 -- his name in front of his face; then the page shrinks into a poster while the lights turn
PO=(1280,706,440,650)   # middle, half width, half height
@lru_cache(None)
def levels(n):
    "a cut-out photograph (colours times mask) in three sizes"
    if n=='g':
        x=cv2.imread('h6/p/g2.png').astype(f32)/255;b=np.load('h6/p/gs.npy').astype(f32);b=cn(b*.35+.5,0,1) if b.max()>1.5 or b.min()<-.5 else b;c,l,q,_=cv2.connectedComponentsWithStats(np.uint8(b>.5));b=b*(l==1+q[1:,4].argmax()) if c>1 else b;a=ss(.40,.86,G(cv2.resize(b,(x.shape[1],x.shape[0]),interpolation=2),2.4));k=618*4/x.shape[1]
    elif n=='p':   # the officer
        x=cv2.imread('h7/cop/pu.png').astype(f32)/255;h,w=x.shape[:2];b=np.load('h7/cop/p0.npy').astype(f32);b[:740]=np.load('h7/cop/p2.npy').astype(f32)[:740];a=ss(.30,.92,G(cv2.resize(b[:h//4],(w,h),interpolation=2),3.));g=x@A(.14,.50,.36);g=cn((g-.012)/.80,0,1)**.72;x=np.repeat(g[...,None],3,2);k=1.
    else:
        x=cv2.imread('h7/cop/u.png').astype(f32)/255;a=np.load('h7/cop/m0.npy').astype(f32);a=ss(.30,.95,G(a,1.6));h,w=a.shape;m=np.zeros((h,w),f32);cv2.fillPoly(m,[np.int32(np.array([(-10,-10),(575,-10),(575,480),(655,600),(655,1000),(-10,1000)])*3)],1.);m=m if n=='t' else 1-m;a=a*m
        g=x@A(.12,.45,.43);g=cn((g-.02)/.90,0,1)**.80;x=np.repeat(g[...,None],3,2);k=1.
        if n=='o':x=x*.93
    q=np.dstack([x*a[...,None],a]).astype(f32);q=cv2.resize(q,None,fx=k,fy=k,interpolation=3) if abs(k-1)>.01 else q
    return q,cv2.resize(q,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),cv2.resize(q,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)
def lay(n,s,px,py,x,y,r=0.):
    "photo point (px,py), in pixels as sent, comes to x,y at s screen pixels for one of its own"
    j=0 if s>2.6 else 1 if s>1.3 else 2;d=(4,2,1)[j];return cn(cv2.warpAffine(levels(n)[j],np.float64([[s/d,r,x-(px*s)-r*py*d],[-r,s/d,y-py*s+r*px*d]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=0),0,1)
KEY=((54.20,2.25,330,300,900,700),(54.50,2.30,330,310,900,700),(54.74,3.75,385,690,800,1052),(55.20,3.95,385,690,800,1040),(55.54,1.90,330,380,1030,704),(56.95,2.00,330,380,1030,716))
def name_(t):
    F=page();i=max(0,min(4,sum(t>=q[0] for q in KEY)-1));a,b=KEY[i],KEY[i+1];u=cl((t-a[0])/(b[0]-a[0]));u=u if i in(0,2,4) else u*u*(3-2*u);S=math.exp(mix(math.log(a[1]),math.log(b[1]),u));v=[mix(p,q,u) for p,q in zip(a[2:],b[2:])]
    big_(F,t,55.56,'*',290,560,530,R_);big_(F,t,55.74,'*',1385,560,530,R_)
    c=lay('g',S,*v);sh=cv2.warpAffine(c[...,3],A((1,0,18),(0,1,26)),(W,H));F[:]=F*(1-.22*G4(sh,30.)[...,None]);ov(F,c)
    tw(F,t,((54.42,'*',R_),(54.52,'*')),1530,205,250,640,55.50,v0=C0-.3);tw(F,t,((54.66,'*'),),1530,430,340,700,55.50);tw(F,t,((54.96,'*'),(55.16,'*')),1530,640,200,600,55.50);tw(F,t,((55.32,'*',R_),),1530,890,260,600,55.50)
    return move(F,*quake(t,(54.68,55.56,55.74)))
def beacon(t,x,ph):
    "the lamp of a police car, seen as light only: it comes round about twice in a second"
    a=t*2*math.pi*1.9+ph;p=max(0.,math.cos(a))**3;w=math.sin(a);d=np.hypot((X_-x)*.8,(Y_-430));return ss(1750,120,d)*(.20+.80*p)*(1+.35*w*np.sign(.5-(x>W/2))*(X_-x)/W)
def lit(F,c,red):
    "a cut-out with its shadow, the red lamp falls on it from the right"
    sh=cv2.warpAffine(c[...,3],A((1,0,14),(0,1,24)),(W,H));F=F*(1-.25*G4(sh,30.)[...,None]);l=red*c[...,3:];rgb=c[...,:3]*(1-l)+c[...,:3]*(R_*1.25+.12)*l;return F*(1-c[...,3:])+rgb
def lamps(t,o):
    F=page()
    for x,c,ph,m in((2420,R_,0.,.95),(140,INK,math.pi,.20)):b=cn(beacon(t,x,ph)*m*o,0,1)[...,None];F=F*(1-b)+c*b
    return F,cn(beacon(t,2420,0.)*o,0,1)[...,None]
def officer(t):
    F,red=lamps(t,float(ss(56.62,56.95,t)));k=1+.012*hit(t,BT);s=(2.06+.10*(t-56.7))*k;F=lit(F,lay('p',s,832,700,W+6,H+8),.34*red)
    tw(F,t,((56.96,'*'),(57.16,'*')),520,250,260,800);tw(F,t,((57.24,'*',R_),),520,600,460,860);return move(F,*quake(t,(57.24,)))
def fingers(t):
    F,red=lamps(t,.60);k=1+.012*hit(t,BT);F=lit(F,lay('t',(2.02+.05*(t-56.7))*k,0,150,-4,268),.42*red)
    tw(F,t,((57.46,'*'),(57.68,'*')),1400,165,210,760);tw(F,t,((57.87,'*'),),1400,455,265,560);big_(F,t,58.10,'*',1400,810,470,R_,wid=900);return move(F,*quake(t,(58.10,)))
def cops(t):
    "the light of the police car sweeps over the page and leaves the next picture behind it"
    if t<57.44:return officer(t)
    if t>=58.02:return fingers(t)
    n=9;O=0;P0,P1=officer(min(t,57.98)),fingers(t)
    for i in range(n):
        q=t+(i/(n-1)-.5)/FPS*.6;u=cl((q-57.44)/.56);u=u*u*(3-2*u);x=3150-3750*u;d=X_+(Y_-720)*.32-x;m=ss(-60,60,d)[...,None];g=np.where(d>0,np.exp(-(d/430)**2),np.exp(-(d/230)**2))[...,None];w=np.exp(-(d/70)**2)[...,None];f=P0*(1-m)+P1*m;f=f*(1-.93*g)+R_*1.04*.93*g;O=O+(f*(1-.85*w)+.85*w)/n
    return O
# 2 -- the poster turns over: behind it the page is glass
IMP=((59.52,1010,330,1.),(59.80,235,700,.85),(60.36,1120,1130,.75))
@lru_cache(None)
def crack_lines(k):
    "lines of a break in glass: (distance along, points)"
    _,x,y,s=IMP[k];r=np.random.default_rng(31+k);L=[];n=15;base_=np.sort(np.linspace(0,2*math.pi,n,endpoint=False)+r.uniform(-.14,.14,n));RD=[]
    for a in base_:
        p=np.array([x,y],float);q=[p.copy()];d=a;l=0
        for j in range(16):
            d+=r.uniform(-.17,.17);st=r.uniform(50,120)*s;p=p+st*np.array([math.cos(d),math.sin(d)]);q.append(p.copy())
        RD.append(np.array(q));L.append(np.array(q))
    for ring in(1,2,4):
        for i in range(n):
            if r.random()<.72:L.append(np.array([RD[i][ring],(RD[i][ring]+RD[(i+1)%n][ring])/2*.985+np.array([x,y])*.015,RD[(i+1)%n][ring]]))
    return L
def glass_(Q,t):
    for k,(t0,x,y,s) in enumerate(IMP):
        e=t-t0
        if e<-.01:continue
        R0=(260+1700*(1-math.exp(-max(e,0)*7)))*s;z=np.zeros((H,W),np.uint8);h=z.copy();free=1-.93*ss(1190,1420,X_)
        for q in crack_lines(k):
            d=np.hypot(*(q-[x,y]).T)
            for a,b,da in zip(q,q[1:],d):
                if da<R0:
                    w=max(1,int(round(6*s*(1-da/2300))));cv2.line(z,tuple(np.int32(a*16)),tuple(np.int32(b*16)),255,w,cv2.LINE_AA,4);cv2.line(h,tuple(np.int32((a+[4,5])*16)),tuple(np.int32((b+[4,5])*16)),255,max(1,w-2),cv2.LINE_AA,4)
        add(Q,h.astype(f32)/255*.25*free,INK);add(Q,z.astype(f32)/255*.88*free,INK);r=np.random.default_rng(70+k);poly(Q,[(x+r.uniform(26,44)*s*math.cos(a),y+r.uniform(26,44)*s*math.sin(a)) for a in np.linspace(0,2*math.pi,13,endpoint=False)],R_)
def who(t,last=None):
    F=page();Q=sheet();glass_(Q,t);ov(F,Q);x=mix(480,462,ss(59.6,61.2,t))
    tw(F,t,((59.40,'*'),(59.52,'*',R_)),1455,170,340,840,v0=59.1);tw(F,t,((59.80,'*'),(60.00,'*'),(60.17,'*')),1455,395,270,800);tw(F,t,((60.36,'*'),(60.58,'*')),1455,615,270,830)
    if t>60.89:   # the last word is not finished
        e=t-60.92;s=316*(1+.4*math.exp(-max(e,0)*15));a=width('*',s);b=width('*',s);c=width('*',s);x0=1450-(a+b+c)/2;put(F,'*',(x0+a/2)*K,870*K,s*K,R_,'r');f=max(0,t-61.10)
        put(F,'*',(x0+a+b/2)*K+60*f,(870+30*ss(61.0,61.12,t))*K+2600*f*f,s*K,R_,'r',float(.28*ss(61.0,61.12,t))+3*f);f=max(0,t-61.06);put(F,'*',(x0+a+b+c/2)*K+260*f,(870+44*ss(60.98,61.08,t))*K+3000*f*f,s*K,R_,'r',float(.5*ss(60.98,61.08,t))+5*f)
    ov(F,fig('U',t,float(np.interp(hpos('U',t)/24,[4,7,10,13,16,20,25],[.80,.755,.735,.745,.80,.88,.93])),x*K,1425));return move(F,*quake(t,(59.52,59.80,60.36)))
def turn_page(t):
    "the page turns over: its back is the next one"
    u=cl((t-59.10)/.46);v=u*u*(3-2*u);th=math.pi*v
    if u<=0:return cops(t)
    z0=1-.20*math.sin(math.pi*v);c,s_=math.cos(th),math.sin(th);f=3200.;F=page();b=cn(beacon(t,2420,0.)*.57*(1-v),0,1)[...,None];F=F*(1-b)+R_*b
    pts=[(1280+x*c*z0*f/(f+x*s_),720+y*z0*f/(f+x*s_)) for x,y in((-1280,-720),(1280,-720),(1280,720),(-1280,720))];src=cops(t) if th<math.pi/2 else who(t)[:,::-1]
    M=cv2.getPerspectiveTransform(A((0,0),(W,0),(W,H),(0,H)),np.array(pts,f32));al=cv2.warpPerspective(np.ones((H,W),f32),M,(W,H),flags=cv2.INTER_LINEAR)[...,None];im=cv2.warpPerspective(src.astype(f32),M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);sh=cv2.warpAffine(G4(al[...,0],60.),A((1,0,14),(0,1,26)),(W,H))[...,None]*.32*min(1,s_*2);F=F*(1-sh);return F*(1-al)+im*(1-.13*abs(s_))*al
# 3 -- the glass comes down, his shadow stands up behind him
GL=[None]
def glass_bits():
    if GL[0] is None:
        z=who(61.14);GL[0]=bits(np.dstack([z,np.ones((H,W),f32)]),17,42)
    return GL[0]
def shadow_(t):
    F=page();z=float(np.interp(hpos('V',t)/24,[4,7,10,13,16,20,25],[.62,.565,.55,.56,.61,.70,.74]));q=fig('V',t,z,1300*K,1420);g=eo(61.70,62.80,t)
    if g>0:   # the shadow
        k=1+.50*g;a=cv2.resize(q[...,3],(W//2,H//2),interpolation=3);a=cv2.warpAffine(a,A((k,0,(1300*K*(1-k)+230*g)/2),(0,k,1420*(1-k)/2)),(W//2,H//2));a=cv2.resize(G(a,1.+1.*g),(W,H))[...,None]*min(1,g*5);r=ss(62.38,62.52,t);F=F*(1-a*(.20+.76*r))+(R_*r+INK*(1-r))*a*(.20+.76*r)
    ov(F,q);tw(F,t,((61.22,'*'),(61.46,'*'),(61.62,'*'),(61.77,'*')),500,150,220,820);tw(F,t,((61.92,'*'),(62.09,'*')),450,335,290,700);big_(F,t,62.42,'*',470,548,370,R_,wid=700);tw(F,t,((62.62,'*'),(62.74,'*')),470,725,200,300);big_(F,t,62.88,'*',480,915,370,INK,wid=800);return move(F,*quake(t,(62.42,62.88),1.6))
def drop(t):
    F=shadow_(t);e=t-61.14;Q=sheet()
    for m,x,y,r in glass_bits():
        dl=.10*np.hypot(x-1720,y-470)/1500;v=max(0,e-dl);X=x+(x-1500)*.25*v+r[1]*90*v;Y=y+3300*v*v+60*r[0]*v;c=1-min(.75,abs(r[2])*2.6*v);h,w=m.shape[:2]
        if Y-h/2>H:continue
        M=np.float64(mat(X,Y,c,1.,r[3]*1.6*v,w,h));z=cv2.warpAffine(m,M,(W,H));Q[:]=Q*(1-z[...,3:])+z*np.array([1-.10*(1-c)]*3+[1.],f32)
    under(Q,24.,16,30,.35);ov(F,Q);return F
# 4 -- the title again
def him(t):return fig('O',t,float(np.interp(hpos('O',t)/24,[8,22,40],[.70,.65,.60]))*(1+.05*ss(64.30,64.80,t)),900*K,1428)
def title(t):
    F=page();tw(F,t,((63.42,'*',R_),(63.76,'*')),960,230,330,1000,63.84,v0=63.1);e=max(0,t-64.14);up=0
    for h,x,c in((63.86,390,R_),(64.00,940,INK),(64.14,1540,R_)):blast(F,x*K,190*K,t-h if t-h<.21 else -1,760,c)
    big_(F,t,63.86,'*',390,185,350,INK);big_(F,t,64.00,'*',940,185,350,R_);big_(F,t,64.14,'*',1540,185,350,INK)
    ov(F,him(t));return move(F,*quake(t,(63.86,64.00,64.14),1.2))
# 9 -- he goes to pieces, the pieces make the last picture
BK=64.795;BE=66.06;PX_=(385*K,1432)
def last_(t):return fig('X',t,mix(.98,1.05,cl((t-64.8)/3.8)),PX_[0],PX_[1])
@lru_cache(None)
def parts():
    a=bits(him(BK),2,150);t=BE;b=bits(last_(t),3,150);f=lambda L:sorted(L,key=lambda p:(round(p[2]/130),p[1]));a,b=f(a),f(b);n=max(len(a),len(b));return [(a[int(i*len(a)/n)],b[int(i*len(b)/n)]) for i in range(n)]
def morph(t):
    F=page();u=(t-BK)/(BE-BK);O=0;r=np.random.default_rng(6);R=r.uniform(-1,1,(400,5));Q=sheet();cxa,cya=900*K,980
    for i,(a,b) in enumerate(parts()):
        d=.40*(R[i,0]*.5+.5);v=cl((u-d)/.60);p=1-(1-cl(v/.45))**3;q=cl((v-.38)/.62);q=q*q*(3-2*q)
        ax,ay=a[1],a[2];bx,by=b[1],b[2];g=math.atan2(ay-cya,ax-cxa)+.5*R[i,1];l=520+520*(R[i,2]*.5+.5);sx,sy=ax+math.cos(g)*l*p,ay+math.sin(g)*l*.62*p-60*p;sw=1.4*math.sin(q*math.pi)
        X=mix(sx,bx,q)+140*sw*R[i,3];Y=mix(sy,by,q)+90*sw*R[i,4];ph=v*math.pi*(1 if R[i,3]>0 else -1)*3;z=1+.55*math.sin(v*math.pi)*(.5+.5*R[i,2]);c=abs(math.cos(ph))
        if v<=0 or v>=1:c=1.
        m=a[0] if v<.5 else b[0]
        if v<.5 and abs(v*3-.5)<0:pass
        h,w=m.shape[:2];e=(1.6*R[i,4])*math.sin(v*math.pi)
        M=np.float64(mat(X,Y,z*max(c,.10),z,e,w,h));k=warp(m,M)
        if k is None:continue
        k,S=k;Q[S]=Q[S]*(1-k[...,3:])+k*np.array([1-.22*(1-c)]*3+[1.],f32)
    e=t-BK;o=1-float(ss(.34,.62,e))
    if o>0:Z=F.copy();[burst(Z,w,x*K,185*K,350*K*1.013,c,e*.62,n,.9,2600) for w,x,c,n in(('*',390,INK,3),('*',940,R_,4),('*',1540,INK,5))];F=F*(1-o)+Z*o
    ov(F,Q);return F
def fin(t):
    F=page();ov(F,last_(t));return F
def closing(t):
    F=morph(t) if t<BE else fin(t);L=BE-.03;z=1+.34*math.exp(-max(0,t-L)*12)
    if t>=L-.02:logo(F,1300,560,228*z*(1+.010*(t-L)),eo(L-.02,L+.08,t))
    return F
# ------------------------------------------------ one after the other
def push(fa,fb,tc,dx,dy,w=.15):
    def f(t):
        a=fa(min(t,tc+.02));b=fb(max(t,tc-.06));O=0;n=25
        for i in range(n):
            q=t+(i/(n-1)-.5)/FPS*.85;u=cl((q-(tc-w))/(2*w));v=u**2.4/(u**2.4+(1-u)**2.4);g=np.empty_like(a)
            if dx:
                e=int(round(v*W))
                if dx>0:g[:,e:]=a[:,:W-e];g[:, :e]=b[:,W-e:]
                else:g[:, :W-e]=a[:,e:];g[:,W-e:]=b[:, :e]
            else:
                e=int(round(v*H))
                if dy>0:g[e:]=a[:H-e];g[:e]=b[H-e:]
                else:g[:H-e]=a[e:];g[H-e:]=b[:e]
            O=O+g/n
        return O
    return f
_old=fr
def old(t):return _old(min(t,54.56))
HK=((54.25,54.55,push(old,name_,C0,-1,0)),(54.55,56.65,name_),(56.65,56.95,push(name_,cops,56.80,-1,0)),(56.95,59.10,cops),(59.10,59.56,turn_page),(59.56,61.14,who),(61.14,62.10,drop),(62.10,63.19,shadow_),(63.19,63.49,push(shadow_,title,63.34,0,-1)),(63.49,BK,title),(BK,80.,closing))
_say=len(P)
for i,q in enumerate(P):   # the last word leaves with its page
    if q[1]>54.8 and 0:P[i]=(q[0],54.60,*q[2:])
def hook(t):
    for a,b,f in HK:
        if a<=t<b:return f(t)
