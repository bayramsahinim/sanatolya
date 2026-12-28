# ------------------------------------------------ the chorus and his last words
from hmap import pos as hpos,SH,fi
END=76.90;N=int((END-T0)*FPS);BT=[13.11+.6303*k for k in range(-1,104)];C0=54.40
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
def name_(t):
    F=page();tw(F,t,((54.42,'*',R_),(54.52,'*')),1530,190,250,600,55.50,v0=C0-.3);tw(F,t,((54.66,'*'),),1530,410,330,640,55.50);tw(F,t,((54.96,'*'),(55.16,'*')),1530,620,210,560,55.50);tw(F,t,((55.32,'*',R_),),1530,840,330,600,55.50)
    f=1-ss(56.72,56.95,t);big_(F,t,55.56,'*',285,560,560,R_,op=f);big_(F,t,55.74,'*',1360,560,560,R_,op=f)
    ov(F,fig('M',t,mz(t),MX*K,mix(1412,1428,ss(55,57,t))));return move(F,*quake(t,(55.56,55.74)))
MX=770
def mz(t):return float(np.interp(hpos('M',t)/24,[2,14,20,29,47],[.80,.765,.76,.70,.70]))
def lamp_(Q,x,y,a,col,op,w=.20,L=2700):
    "a beam of light that turns"
    d=math.cos(a);l=L*(.35+.65*abs(d)) ;tip=[(x+l*math.cos(a+s*w),y+l*math.sin(a+s*w)) for s in(-1,1)];z=np.zeros((H//4,W//4),np.uint8);cv2.fillPoly(z,[np.int32(np.array([(x,y-16),*tip,(x,y+16)])/4*16)],255,cv2.LINE_AA,4);z=cv2.resize(G(z.astype(f32)/255,5.),(W,H));r=np.hypot(X_-x,Y_-y);add(Q,z*op*ss(2700,150,r)*ss(0,60,r),col)
@lru_cache(None)
def dome(col):
    Q=np.zeros((420,460,4),f32)
    def p(P_,c,o=1.):
        z=np.zeros((420,460),np.uint8);cv2.fillPoly(z,[np.int32(np.array(P_)*16)],255,cv2.LINE_AA,4);a=(z.astype(f32)/255*o)[...,None];Q[...,:3]=Q[...,:3]*(1-a)+A(*col_(c))*a;Q[...,3:]=Q[...,3:]*(1-a)+a
    col_=lambda c:c
    arc=[(230+150*math.cos(a),250-190*math.sin(a)) for a in np.linspace(0,math.pi,60)];p(arc+[(80,300),(380,300)],col);p([(230+104*math.cos(a),246-136*math.sin(a)) for a in np.linspace(1.75,2.75,24)]+[(230+88*math.cos(a),246-116*math.sin(a)) for a in np.linspace(2.75,1.75,24)],W_,.75);p([(58,296),(402,296),(402,346),(58,346)],INK);p([(34,346),(426,346),(426,372),(34,372)],INK);return Q
def siren(F,t,o):
    Q=sheet();w=t*7.2
    for x,c,ph in((250,R_,0.),(2310,INK,1.9)):
        for k in(0,1):a=w*(1 if x<1000 else -1)+ph+k*math.pi;lamp_(Q,x,250,a,c,o*(.46 if c is R_ else .26))
    ov(F,Q)
    for x,c in((250,R_),(2310,INK)):
        d=(1-eo(56.72,57.02,t))*-460;z=.92*(1+.05*hit(t,BT));ov(F,cv2.warpAffine(dome(tuple(float(v) for v in c)),mat(x,250+d,z,z,0,460,420),(W,H),flags=cv2.INTER_AREA))
def poster(t):
    "0 full page ... 1 poster on the page"
    u=cl((t-56.70)/.42);return u*u*(3-2*u)
def cops(t):
    u=poster(t);cx,cy,hw,hh=PO;F=page()
    if u>0:siren(F,t,float(ss(56.80,57.05,t)))
    P_=name_(min(t,56.72)) if t<56.72 else name_(t);z=mix(1.,.90,u);X=MX*K;l,r=mix(0,X-hw/z,u),mix(W,X+hw/z,u);x0=mix(0,cx-hw,u);y0,y1=mix(0,cy-hh,u),mix(H,cy+hh,u)
    m=A((z,0,mix(0,cx-z*X,u)),(0,z,mix(0,y1-z*H,u)));c=cv2.warpAffine(P_,m,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE);x1=mix(W,cx+hw,u);a=mix(0,-.035,u)+.012*math.sin((t-57)*3)*u;R=cv2.getRotationMatrix2D((cx,cy),math.degrees(a),1).astype(f32)
    b=np.maximum(np.abs(X_-(x0+x1)/2)-(x1-x0)/2,np.abs(Y_-(y0+y1)/2)-(y1-y0)/2);al=ss(.8,-.8,b);sh=ss(46,-30,b);e=ss(1,-1,np.abs(b+30)-5*u) if u>.02 else b*0
    if u>.4:c=c*(1-(e*float(ss(.5,.9,u)))[...,None])+INK*(e*float(ss(.5,.9,u)))[...,None]
    tr=lambda q:cv2.warpAffine(q,R,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE if u<.02 else 0);S=cv2.warpAffine(tr(sh.astype(f32)),A((1,0,14),(0,1,26)),(W,H))[...,None]*.30*u;F=F*(1-S);al=tr(al.astype(f32))[...,None];F=F*(1-al)+tr(c)*al
    tw(F,t,((56.96,'*'),(57.16,'*')),310,530,260,540);tw(F,t,((57.24,'*'),),310,780,400,540);tw(F,t,((57.46,'*'),(57.68,'*')),1600,530,240,540);tw(F,t,((57.87,'*',R_),),1600,745,350,540)
    big_(F,t,58.10,'*',PO[0]/K,905,330,R_,wid=655,ang=-.035);tw(F,t,((58.80,'*'),),1470,990,180,300);return move(F,*quake(t,(57.24,58.10)))
# 2 -- the poster turns over: behind it the page is glass
IMP=((59.52,1010,330,1.),(59.80,235,700,.85),(60.36,1120,1130,.75))
@lru_cache(None)
def cracks(k):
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
        for q in cracks(k):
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
def turn(t):
    "the poster turns round its axis and its back becomes the next page"
    u=cl((t-59.10)/.46);v=u*u*(3-2*u);th=math.pi*v;cx,cy,hw,hh=PO;front=th<math.pi/2;B=cops(min(t,59.40))
    if u<=0:return B
    G0=page();siren(G0,t,1.);bg=G0;q=ss(.45,1.,v);hw2,hh2=mix(hw,1280,q),mix(hh,720,q);X,Y=mix(cx,1280,q),mix(cy,720,q);c,s=math.cos(th),math.sin(th);f=3200.
    def pr(x,y):z=f/(f+x*s*(1 if front else 1));return X+x*c*z,Y+y*z
    pts=[pr(-hw2,-hh2),pr(hw2,-hh2),pr(hw2,hh2),pr(-hw2,hh2)]
    if front:src=B[int(cy-hh):int(cy+hh),int(cx-hw):int(cx+hw)];src=src.copy()
    else:
        S=who(t);w2=int(hw2);h2=int(hh2);src=S[max(0,720-h2):720+h2,max(0,1280-w2):1280+w2];src=src[:,::-1]
    h,w=src.shape[:2];M=cv2.getPerspectiveTransform(A((0,0),(w,0),(w,h),(0,h)),np.array(pts,f32));al=cv2.warpPerspective(np.ones((h,w),f32),M,(W,H),flags=cv2.INTER_LINEAR);im=cv2.warpPerspective(src,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);sh=cv2.warpAffine(G4(al,60.),A((1,0,14),(0,1,26)),(W,H))[...,None]*.3*(1-float(q));lt=1-.13*abs(s);F=bg*(1-sh);al=al[...,None];F=F*(1-al)+im*lt*al;o=float(ss(.0,.35,u))
    if o<1:   # words of the last page leave with the turn
        m=np.abs(B-cops_empty(t)).max(2)
        keep=cn(m*9,0,1)*(1-o);keep=(keep*((np.abs(X_-cx)>hw+36)))[...,None];F=F*(1-keep)+B*keep
    return F
def cops_empty(t):F=page();siren(F,min(t,59.40),1.);return F
# 3 -- the glass comes down, his shadow stands up behind him
GL=[None]
def shards():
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
    for m,x,y,r in shards():
        dl=.10*np.hypot(x-1720,y-470)/1500;v=max(0,e-dl);X=x+(x-1500)*.25*v+r[1]*90*v;Y=y+3300*v*v+60*r[0]*v;c=1-min(.75,abs(r[2])*2.6*v);h,w=m.shape[:2]
        if Y-h/2>H:continue
        M=np.float64(mat(X,Y,c,1.,r[3]*1.6*v,w,h));z=cv2.warpAffine(m,M,(W,H));Q[:]=Q*(1-z[...,3:])+z*np.array([1-.10*(1-c)]*3+[1.],f32)
    under(Q,24.,16,30,.35);ov(F,Q);return F
# 4 -- the title again
def title(t):
    F=page();tw(F,t,((63.42,'*',R_),(63.76,'*')),960,230,330,1000,63.84,v0=63.1);e=max(0,t-64.14);up=0
    for h,x,c in((63.86,390,R_),(64.00,940,INK),(64.14,1540,R_)):blast(F,x*K,190*K,t-h if t-h<.21 else -1,760,c)
    big_(F,t,63.86,'*',390,185,350,INK);big_(F,t,64.00,'*',940,185,350,R_);big_(F,t,64.14,'*',1540,185,350,INK)
    ov(F,fig('O',t,float(np.interp(hpos('O',t)/24,[8,22,40],[.70,.65,.60])),900*K,1428));return move(F,*quake(t,(63.86,64.00,64.14),1.2))
# 5 -- what time it is
CX,CY=520*K,540*K
def dial(Q,t):
    d=np.hypot(X_-CX,Y_-CY);p=eo(64.62,64.95,t);R0=640*(.8+.2*p);add(Q,ss(R0+1.5,R0-1.5,d)*ss(R0-27,R0-24,d),INK);add(Q,ss(R0-43,R0-45,d)*ss(R0-51,R0-49,d),R_)
    for i in range(60):
        a=i*math.pi/30;l=74 if i%5==0 else 30;w=9 if i%5==0 else 4;r1=R0-66;c,s=math.cos(a),math.sin(a);n=np.array([-s,c]);u=np.array([c,s]);o=np.array([CX,CY]);poly(Q,[o+u*r1+n*w,o+u*r1-n*w,o+u*(r1-l)-n*w,o+u*(r1-l)+n*w],R_ if i%15==0 else INK)
def ang_(t):
    "the hands race and stop on the word"
    s=[(66.09,1),(66.31,1),(66.44,1)];e=1-(1-cl((t-64.5)/(66.09-64.5)))**2;m=e*2*math.pi*5;return m+(.5236*sum(eo(q,q+.09,t) for q in(66.31,66.44)))
def hands(Q,t):
    m=ang_(t);o=np.array([CX,CY]);v=(ang_(t+.02)-ang_(t-.02))/.04/FPS
    for a,l,w,c in((m/30-2.129,430,21,INK),(m,560,13,R_)):
        n=max(1,min(25,int(abs(v)*(1 if c is R_ else .05)*40)+1))
        for j in range(n):
            b=a-math.pi/2-(j/max(n,1))*v*.8*(1 if c is R_ else .033);u=np.array([math.cos(b),math.sin(b)]);q=np.array([-u[1],u[0]]);poly(Q,[o-u*90+q*w*.8,o+u*l*.8+q*w,o+u*l,o+u*l*.8-q*w,o-u*90-q*w*.8],c,1. if n==1 else min(1.,2./n))
    add(Q,ss(31,29,np.hypot(X_-CX,Y_-CY)),INK)
def clock(t):
    F=page();Q=sheet();dial(Q,t);hands(Q,t);ov(F,Q);i=int(cl(fi(t)-fi(64.45),0,56));q=cut_e(i);z=mix(.80,.96,cl((t-64.45)/2.3));x=mix(1370,1330,cl((t-64.45)/2.));foot=mix(1790,1640,cl(i/56));ov(F,cn(cv2.warpAffine(q,A((z,0,CX-z*x),(0,z,1425-z*foot)),(W,H),flags=cv2.INTER_CUBIC,borderMode=0),0,1))
    tw(F,t,((64.42,'*'),(64.80,'*'),(64.92,'*')),1450,190,280,820,v0=64.4);tw(F,t,((65.12,'*'),(65.24,'*',R_)),1450,400,250,840);tw(F,t,((65.80,'*'),(65.97,'*')),1450,590,260,760);big_(F,t,66.09,'*',1450,785,310,R_,wid=520);tw(F,t,((66.31,'*'),(66.44,'*')),1450,985,240,380);return move(F,*quake(t,(66.09,)))
def wipe(t):
    "the red hand sweeps round and leaves the next page behind"
    u=cl((t-66.52)/.42);v=u*u*(3-2*u);a0=ang_(66.52)%(2*math.pi);th=(np.arctan2(Y_-CY,X_-CX)+math.pi/2-a0)%(2*math.pi);r=np.hypot(X_-CX,Y_-CY);w=np.minimum(.9,2.2/np.maximum(r,1));m=ss(-w,w,v*2*math.pi-th)[...,None] if v<.999 else 1.
    F=clock(min(t,66.60))*(1-m)+track_(t)*m
    if 0<v<.985:
        Q=sheet();b=a0+v*2*math.pi-math.pi/2;U=np.array([math.cos(b),math.sin(b)]);q=np.array([-U[1],U[0]]);o=np.array([CX,CY]);poly(Q,[o-U*90+q*12,o+U*2600+q*15,o+U*2600-q*15,o-U*90-q*12],R_);ov(F,Q)
    return F
# 6 -- the sound itself stands behind him, then one bar lifts him over the rest
BARS=np.load('h7/bars.npy');NB=44
def sp(t):
    p=(t-66.)*FPS;a=int(cl(p,0,len(BARS)-2));u=cl(p-a);return BARS[a]*(1-u)+BARS[a+1]*u
def bars(Q,t,base_=1440.,g=1.):
    v=np.maximum.reduce([sp(t-j/FPS)*(.80**j) for j in range(5)]);w=W/NB
    for i in range(NB):
        k=abs(i-(NB-1)/2)/(NB/2);h=(60+(560 if i<18 else 380)*v[i]**1.2)*g;poly(Q,[(i*w+7,base_-h),((i+1)*w-7,base_-h),((i+1)*w-7,base_+900),(i*w+7,base_+900)],R_ if i%3 else INK,1.)
def track_(t):
    F=page();Q=sheet();bars(Q,t,1440,eo(66.45,66.8,t));ov(F,Q);tw(F,t,((66.62,'*'),(66.70,'*'),(66.80,'*'),(66.94,'*')),1330,150,250,1080,v0=66.4);big_(F,t,67.08,'*',1330,362,330,R_);tw(F,t,((67.26,'*'),(67.38,'*'),(67.47,'*'),(67.64,'*',R_)),1330,640,250,1040);ov(F,fig('S',t,mix(.86,.92,ss(66.4,68.2,t)),430*K,1432));return move(F,*quake(t,(67.08,67.64)))
LV=1050*K
def level(t):
    "he stands on the highest bar"
    F=page();Q=sheet();r=np.random.default_rng(9);up=eo(68.0,69.35,t);top=mix(1380,870,up);w=W/11
    for i in range(11):
        if i==5:continue
        h=r.uniform(70,250)+22*math.sin(t*9+i*1.9)*hit(t,BT);poly(Q,[(i*w+16,1440-h),((i+1)*w-16,1440-h),((i+1)*w-16,2400),(i*w+16,2400)],INK)
    poly(Q,[(5*w-40,top),(6*w+40,top),(6*w+40,2400),(5*w-40,2400)],R_)
    for j in range(8):
        y=top+70+j*92;poly(Q,[(5*w-40,y),(5*w+(46 if j%2 else 96)-40,y),(5*w+(46 if j%2 else 96)-40,y+9),(5*w-40,y+9)],W_)
    ov(F,Q);tw(F,t,((68.24,'*'),(68.36,'*')),430,200,260,740,v0=67.9);tw(F,t,((68.58,'*'),(68.74,'*')),430,430,260,720);tw(F,t,((68.92,'*'),(69.08,'*')),1490,200,260,640);big_(F,t,69.29,'*',1490,480,360,R_,wid=620);ov(F,fig('H',t,.66,1280,top+8+.66*(1660-float(np.interp(hpos('H',t)/24,[5,8,11,18],[1722,1664,1642,1640])))));return move(F,*quake(t,(69.29,)))
# 7 -- the cars
@lru_cache(None)
def car_(k):
    "a low car from the side, drawn"
    w_,h_=1300,470;Z=2;im=np.zeros((h_*Z,w_*Z,4),f32);S=lambda P_:np.int32(np.array(P_,float)*Z*16)
    def p(P_,c,o=1.):
        z=np.zeros(im.shape[:2],np.uint8);cv2.fillPoly(z,[S(P_)],255,cv2.LINE_AA,4);a=(z.astype(f32)/255*o)[...,None];im[...,:3]=im[...,:3]*(1-a)+c*a;im[...,3:]=im[...,3:]*(1-a)+a
    def crv(P_,n=26):   # smooth line through points
        P_=np.array(P_,float);Q=np.vstack([2*P_[0]-P_[1],P_,2*P_[-1]-P_[-2]]);o=[]
        for a,b,c,d in zip(Q,Q[1:],Q[2:],Q[3:]):
            for u in np.linspace(0,1,n,endpoint=False):o.append(.5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3))
        return o+[P_[-1]]
    body=R_ if k==0 else INK;tr=W_
    p(crv([(420,168),(500,84),(600,62),(730,64),(800,92),(860,172)])+[(860,190),(420,190)],INK if k==0 else INK+.05)
    p(crv([(452,170),(520,100),(604,82)])+[(628,82),(628,172)],A(.80,.83,.85));p([(646,82),*crv([(646,82),(724,84),(778,108),(822,172)]),(646,172)],A(.80,.83,.85))
    p(crv([(30,214),(120,186),(300,172),(430,166)])+crv([(430,166),(860,168),(1080,176),(1230,196),(1272,222)])+crv([(1272,222),(1276,262),(1262,312)])+[(1262,330),(40,330)]+crv([(40,330),(20,300),(22,250),(30,214)]),body)
    p([(46,246),(1262,246),(1266,254),(46,254)],tr);p([(60,310),(1240,310),(1240,318),(60,318)],tr,.8);p([(1232,214),(1262,222),(1262,240),(1226,240)],W_);p([(26,214),(52,208),(52,240),(26,240)],W_ if k==0 else R_);p([(638,176),(643,176),(643,306),(638,306)],W_ if k else INK,.5);p([(560,206),(612,206),(612,213),(560,213)],tr)
    for x in(270,1010):
        a=np.linspace(0,2*math.pi,80);ar=lambda r,y=338:[(x+r*math.cos(q),y+r*math.sin(q)) for q in a];p([(x+112*math.cos(q),326+104*math.sin(q)) for q in np.linspace(math.pi,2*math.pi,50)],INK*.4)
    return cv2.resize(im,(w_,h_),interpolation=cv2.INTER_AREA)
@lru_cache(None)
def wheel():
    n=460;y,x=np.mgrid[0:n,0:n].astype(f32);x-=n/2;y-=n/2;r=np.hypot(x,y)/2.28;Q=np.zeros((n,n,4),f32)
    def p(a,c):a=a[...,None];Q[...,:3]=Q[...,:3]*(1-a)+c*a;Q[...,3:]=Q[...,3:]*(1-a)+a
    p(ss(90,89,r),INK);p(ss(76,75,r)*ss(66,67,r),W_);p(ss(56,55,r),A(.82,.84,.86));th=np.arctan2(y,x)
    for i in range(12):p(ss(.085,.055,np.abs((th-i*math.pi/6+math.pi)%(2*math.pi)-math.pi))*ss(52,50,r)*ss(14,16,r),INK)
    p(ss(20,19,r),R_);p(ss(9,8,r),W_);return Q
CARS=((69.55,0,1.02,1428,0.),(69.88,1,.86,1338,1.3),(70.28,1,1.06,1434,2.2),(70.72,0,1.30,1452,3.4))
def carx(i,t):t0,_,s,_,_=CARS[i];return -900*s+(t-t0)*(2250 if i<3 else 3050+5200*max(0,t-70.80))
def auto(F,i,t):
    t0,k,s,y,ph=CARS[i];x=carx(i,t)
    if x<-760*s or x>W+760*s:return
    b=abs(math.sin((t-13.11)/.6303*math.pi*2+ph));hop=(34*b)*s;til=.028*math.sin((t-13.11)/.6303*math.pi*2+ph+.6);sb=np.zeros((H,W),f32);O=0;n=9 if i<3 else 19;yy=y-120*s
    sh=np.exp(-(((X_-x)/(560*s))**4+((Y_-(y-4))/(22*s))**2))*.40;F*=(1-sh)[...,None]
    c,w=car_(k),wheel();v=(carx(i,t+.01)-carx(i,t-.01))/.02/FPS*.5
    for j in range(n):
        d=(j/(n-1)-.5)*v;q=cv2.warpAffine(c,np.float64(mat(x+d,yy-105*s-hop,s,s,til,1300,470)),(W,H),flags=cv2.INTER_AREA);Z=q
        for wx in(-380,360):
            m=np.float64(mat(x+d+wx*s,y-88*s*.98,s*.43,s*.43,(x+d)/(88*s),460,460));z=cv2.warpAffine(w,m,(W,H),flags=cv2.INTER_AREA);Z=Z*(1-z[...,3:])+z
        O=O+Z/n
    ov(F,O)
def rider(t):
    F=page();tw(F,t,((69.56,'*'),(69.72,'*'),(69.84,'*')),480,190,250,760,v0=69.3);tw(F,t,((70.00,'*'),(70.18,'*',R_)),480,400,280,820);big_(F,t,70.52,'*',1560,260,440,R_,wid=600);tw(F,t,((70.76,'*'),(70.96,'*')),1550,520,250,540)
    auto(F,1,t);p=hpos('E',t)/24;z=mix(1.10,1.24,cl((t-69.4)/1.9));x=mix(1400,1290,cl((p-44)/15)) ;foot=mix(1690,1560,cl((p-44)/15));q=cut_('E',hpos('E',t));ov(F,cn(cv2.warpAffine(q,A((z,0,1010*K-z*x),(0,z,1405-z*foot)),(W,H),flags=cv2.INTER_CUBIC,borderMode=0),0,1))
    for i in(0,2):auto(F,i,t)
    return F
def pull(t):
    "the last car pulls the next page in behind it"
    x=carx(3,t)-520*1.30;F=rider(t)
    if x>-40:
        B=badboy(t);m=ss(x+1.5,x-1.5,X_)[...,None];sh=(ss(x+70,x,X_)*ss(x-1,x+1,X_)*.28)[...,None];F=F*(1-sh)*(1-m)+B*m
    auto(F,3,t);return F
# 8 -- the two words stand beside him, he throws his arms apart
BO=72.80
def badboy(t):
    F=page();tw(F,t,((71.10,'*',R_),(71.32,'*')),390,220,270,640,72.62,v0=70.7);tw(F,t,((71.60,'*',R_),),1550,220,300,500,72.62)
    e=t-BO
    if e<0:big_(F,t,72.04,'*',370,520,520,INK,wid=560);big_(F,t,72.18,'*',1550,520,520,R_,wid=560);tw(F,t,((72.50,'*'),),1550,840,280,560) if t>=72.4 else None
    else:
        o=1-float(ss(.12,.27,e))
        if o>0:Z=F.copy();burst(Z,'*',370*K,520*K,520*K*.99,INK,e,3,1.);burst(Z,'*',1550*K,520*K,520*K*.99,R_,e,5,1.);F=F*(1-o)+Z*o
    tw(F,t,((72.94,'*',R_),),365,560,440,570);tw(F,t,((73.20,'*',R_),),1500,560,440,500)
    ov(F,him(t));return move(F,*quake(t,(72.04,72.18,BO),1.2))
def him(t):return fig('W',t,mix(.84,.90,cl((t-70.8)/2.6)),960*K,1428)
# 9 -- he goes to pieces, the pieces make the last picture
BK=73.32;PX_=(385*K,1432)
def last_(t):return fig('X',t,mix(.98,1.05,cl((t-73.3)/3.6)),PX_[0],PX_[1])
@lru_cache(None)
def parts():
    a=bits(him(BK),2,150);t=74.30;b=bits(last_(t),3,150);f=lambda L:sorted(L,key=lambda p:(round(p[2]/130),p[1]));a,b=f(a),f(b);n=max(len(a),len(b));return [(a[int(i*len(a)/n)],b[int(i*len(b)/n)]) for i in range(n)]
def morph(t):
    F=page();u=(t-BK)/(74.30-BK);O=0;r=np.random.default_rng(6);R=r.uniform(-1,1,(400,5));Q=sheet();cxa,cya=960*K,820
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
    ov(F,Q);return F
def fin(t):
    F=page();e=max(0,t-74.30);ov(F,last_(t));return F
def closing(t):
    F=morph(t) if t<74.30 else fin(t);L=74.26;z=1+.34*math.exp(-max(0,t-L)*12)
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
HK=((54.25,54.55,push(old,name_,C0,-1,0)),(54.55,56.70,name_),(56.70,59.10,cops),(59.10,59.56,turn),(59.56,61.14,who),(61.14,62.10,drop),(62.10,63.19,shadow_),(63.19,63.49,push(shadow_,title,63.34,0,-1)),(63.49,64.55,title),(64.55,64.85,push(title,clock,64.70,1,0)),(64.85,66.52,clock),(66.52,66.94,wipe),(66.94,67.96,track_),(67.96,68.26,push(track_,level,68.11,0,1)),(68.26,69.45,level),(69.45,69.75,push(level,rider,69.60,0,-1)),(69.75,70.80,rider),(70.80,71.60,pull),(71.60,BK,badboy),(BK,80.,closing))
_say=len(P)
for i,q in enumerate(P):   # the last word leaves with its page
    if q[1]>54.8:P[i]=(q[0],54.60,*q[2:])
def hook(t):
    for a,b,f in HK:
        if a<=t<b:return f(t)
