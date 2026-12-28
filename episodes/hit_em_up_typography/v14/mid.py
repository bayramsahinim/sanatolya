# ------------------------------------------------ the middle: every line gets its picture behind the men
def sheet():return np.zeros((H,W,4),f32)
def add(Q,a,col,S=(slice(None),slice(None))):
    a=a[...,None] if a.ndim==2 else a;Q[S]=Q[S]*(1-a);Q[S+(slice(0,3),)]+=col*a;Q[S+(slice(3,4),)]+=a
def poly(Q,P_,col,op=1.):
    P_=np.asarray(P_,np.float64);x0,x1,y0,y1=int(cl(P_[:,0].min()-2,0,W)),int(cl(P_[:,0].max()+3,0,W)),int(cl(P_[:,1].min()-2,0,H)),int(cl(P_[:,1].max()+3,0,H))
    if x1-x0<2 or y1-y0<2:return
    z=np.zeros((y1-y0,x1-x0),np.uint8);cv2.fillPoly(z,[np.int32((P_-[x0,y0])*16)],255,cv2.LINE_AA,4);add(Q,z.astype(f32)/255*op,col,(slice(y0,y1),slice(x0,x1)))
def under(Q,s=20.,dx=12,dy=22,op=.25):
    "a soft shadow below what is on the layer"
    a=cv2.warpAffine(Q[...,3],A((1,0,dx),(0,1,dy)),(W,H));a=cv2.resize(cv2.GaussianBlur(cv2.resize(a,(W//4,H//4),interpolation=3),(0,0),s/4),(W,H))[...,None]*op*(1-Q[...,3:]);Q[...,3:]+=a;return Q
def shift(Q,dx,dy):return Q if not(dx or dy) else cv2.warpAffine(Q,A((1,0,dx*K),(0,1,dy*K)),(W,H))
# running: a red track comes from far away and flows under his feet
def track(Q,t):
    g=eo(28.52,28.95,t);vx,vy,yn=1500.,800.,1500.;yf=vy+34
    if g<=0:return
    y1=yf+(yn-yf)*g**2.2;X=lambda u,y:vx+u*(y-vy)*1.2;poly(Q,[(X(-1,yf),yf),(X(1,yf),yf),(X(1,y1),y1),(X(-1,y1),y1)],R_);D=0 if t<29.3 else 0
    z=(t-28.52)*2.2+5.2*max(0,t-29.62)**1.25
    for u in(-.92,-.46,0,.46,.92):
        w=.011 if abs(u)<.9 else .016;poly(Q,[(X(u-w,yf),yf),(X(u+w,yf),yf),(X(u+w,y1),y1),(X(u-w,y1),y1)],W_)
    for i in range(16):   # marks on the lanes: depth d, nearer as time goes on
        d=(i*.5-z*.5)%8*.42+.40;d2=d+.05;ya,yb=vy+280/d,vy+280/d2
        if yb<yf or yb>y1:continue
        for u0 in(-.69,-.23,.23,.69):poly(Q,[(X(u0-.028,yb),yb),(X(u0+.028,yb),yb),(X(u0+.028,min(ya,y1)),min(ya,y1)),(X(u0-.028,min(ya,y1)),min(ya,y1))],W_,.9)
    f=ss(yf,yf+70,Y_);Q*=f[...,None]
    e=t-29.72
    if e>0:   # the air rushes past
        r=np.random.default_rng(11);o=min(1,e*8)
        for i in range(26):
            y=r.uniform(60,1380);l=r.uniform(260,760);v=r.uniform(4200,7000);x=W+300-((e*v+r.uniform(0,W+1600))%(W+1600));w=r.uniform(2,6)
            if 320<y<570 or 680<y<920:continue
            poly(Q,[(x,y),(x+l,y-w/2),(x+l,y+w/2)],INK if i%3 else R_,.55*o)
# shots in the wall behind him
TX,TY=1010,740
HOLES=((31.28,520,400,.95,0),(31.42,1560,600,.9,1),(31.56,560,1040,1.,2),(31.90,1450,250,.95,3),(32.02,330,700,.9,4),(32.14,1600,1010,1.,5),(32.52,900,210,1.05,2),(32.60,240,1130,.95,1))
@lru_cache(None)
def hole(k):return np.load(f'h7/cop/hole{k}.npy').astype(f32)
@lru_cache(None)
def dust(k):
    r=np.random.default_rng(90+k);z=np.zeros((400,400),f32);y,x=np.mgrid[0:400,0:400].astype(f32)
    for i in range(46):a=r.uniform(0,6.28);d=abs(r.normal(0,58));z+=r.uniform(.05,.17)*np.exp(-((x-200-d*math.cos(a))**2+(y-200-d*math.sin(a))**2)/(2*r.uniform(14,34)**2))
    return 1-np.exp(-z*1.5)
def target(Q,t):
    for i,(h,x,y,k,n) in enumerate(HOLES):
        e=t-h
        if e<0:continue
        z=cn(cv2.warpAffine(hole(n),np.float64(mat(x,y,k*(1+.10*math.exp(-e*40)),k*(1+.10*math.exp(-e*40)),i*1.9 if 0 else .0,900,900)),(W,H),flags=cv2.INTER_AREA),0,1);Q[:]=Q*(1-z[...,3:])+z
    for i,(h,x,y,k,n) in enumerate(HOLES):
        e=t-h
        if 0<=e<.75:
            s=.8+2.3*(1-math.exp(-e*7));o=math.exp(-e*5.2)*float(ss(.75,.5,e))*.85;add(Q,cv2.warpAffine(dust(n),np.float64(mat(x,y-60*e,s,s,.4*e+i,400,400)),(W,H),flags=cv2.INTER_LINEAR)*o,A(.52,.53,.54));r=np.random.default_rng(200+i)
            for j in range(16):   # crumbs of the wall
                a=r.uniform(0,6.28);v=r.uniform(300,1300);b=r.uniform(4,13);p=np.array([x+math.cos(a)*(60+v*e),y+math.sin(a)*(60+v*e)+1900*e*e]);w=r.uniform(-18,18)*e;c=r.uniform(.30,.72);poly(Q,[tuple(p+b*u*np.array([math.cos(w+g),math.sin(w+g)])) for g,u in zip((0,1.5,2.9,4.4),r.uniform(.6,1.2,4))],A(c,c,c),float(ss(.75,.55,e)))
def bits(Q,seed,n=54):
    "a picture on a layer in pieces"
    ys,xs=np.where(Q[::4,::4,3]>.5);r=np.random.default_rng(seed);j=r.choice(len(ys),n,replace=False);z=np.full((H,W),255,np.uint8);z[ys[j]*4,xs[j]*4]=0;_,l=cv2.distanceTransformWithLabels(z,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);L=[]
    for i in range(1,l.max()+1):
        m=(l==i)&(Q[...,3]>.01)
        if m.sum()<200:continue
        yy,xx=np.where(m);y0,y1,x0,x1=yy.min(),yy.max()+1,xx.min(),xx.max()+1;p=np.pad((l[y0:y1,x0:x1]==i).astype(f32),3);p=cn(G(p,1.3)*2-1,0,1)[...,None];L.append((np.pad(Q[y0:y1,x0:x1],((3,3),(3,3),(0,0)))*p,(x0+x1)/2,(y0+y1)/2,r.uniform(-1,1,4)))
    return L
@lru_cache(None)
def pieces_of(k):return bits(board(6),5) if k=='board' else bits(peace(2),8,44)
def fall(Q,k,cx,cy,e,pw=1.):
    for m,x,y,r in pieces_of(k):
        dx,dy=x-cx,y-cy;d=math.hypot(dx,dy)+80;q=1-math.exp(-e*4.5);v=pw*(1000+500*r[0]);X=dx/d*v*q*.8+r[1]*160*q;X=x+(X if X<0 else X*.12);Y=y+dy/d*v*q*.5-260*q+.5*5200*e*e;s=1+.35*max(0,r[2])*q;c=max(.15,abs(math.cos(r[1]*5*e)));h,w=m.shape[:2]
        if Y-h>H:continue
        M=np.float64(mat(X,Y,s*c,s,r[3]*4.5*e,w,h));z=cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_LINEAR);Q[:]=Q*(1-z[...,3:])+z
@lru_cache(4)
def slowman(i):
    x=cv2.imread(f'h7/ys/{i}.jpg');return solid(clean(grade(x.astype(f32)/255)),7,900)
def steady(t):
    i=int(cl(round((t-13.09)*FPS),419,452));p=34+(i-419)*18/33.;u=cl((t-30.62)/1.3);s=mix(1.12,1.02,u)*(1+.013*hit(t,BT));hy=float(np.interp(p,(34,41,47,49,52),(230,245,330,365,450)));return cv2.warpAffine(slowman(i),A((s,0,TX-1530*s),(0,s,170-hy*s)),(W,H),flags=cv2.INTER_CUBIC,borderMode=0)
# *: laurel and columns in place of the corridor
@lru_cache(None)
def column(w,h):
    Q=np.zeros((h,int(w*1.5),4),f32);W2=Q.shape[1];c=W2/2;y,x=np.mgrid[0:h,0:W2].astype(f32);u=(x-c)/(w/2);cap=int(w*.42)
    def part(m,l):
        m=m[...,None];Q[...,:3]=Q[...,:3]*(1-m)+m*(l[...,None]*A(.985,.99,1.));Q[...,3:]=Q[...,3:]*(1-m)+m
    ta=.90+.10*cn((y-cap)/h,0,1);s=u/ta;fl=np.abs(np.sin(np.arcsin(cn(s,-1,1))*7));sh=.94-.30*np.abs(s+.25)**1.6-.20*(1-fl)**2;part(ss(1+2/w,1-2/w,np.abs(s))*(y>=cap*.7),cn(sh,.42,1))
    e=cn((y-cap*.42)/(cap*.5),0,1);part(ss(1.5,-1.5,np.abs(x-c)-w*(.70-.24*e**1.5))*(y>=cap*.42)*(y<cap*.92),.90-.32*e-.10*np.abs(u));part(((np.abs(x-c)<w*.73)&(y>=2)&(y<cap*.44)).astype(f32),.93-.10*(y/cap/.44)-.05*np.abs(u));part(((np.abs(x-c)<w*.52)&(y>=cap*.92)&(y<cap*1.02)).astype(f32),.70-.1*np.abs(u));return Q
def temple(Q,t):
    for x,w,top,t0 in((590,190,1050,34.16),(1960,190,1050,34.22),(240,230,1010,34.28),(2330,230,1010,34.34)):
        e=t-t0
        if e<0:continue
        y=top+1500*math.exp(-e*13)*math.cos(e*7) if e<1 else top;c=column(w,H+60);m=A((1,0,x-c.shape[1]/2),(0,1,y));z=cv2.warpAffine(c,m,(W,H),flags=cv2.INTER_LINEAR);Q[:]=Q*(1-z[...,3:])+z
    n=17;R0=470;cx,cy=1280,700
    for sd in(-1,1):
        P_=[(cx+sd*(R0)*math.sin(a),cy+R0*math.cos(a)) for a in np.linspace(.02,2.62,60)]
        g=cl((t-33.80)/.42)
        for i in range(n):
            f=i/(n-1);o=cl((g-f*.8)/.2)
            if o<=0:continue
            a=mix(.10,2.56,f);px,py=cx+sd*R0*math.sin(a),cy+R0*math.cos(a);tx,ty=sd*math.cos(a),-math.sin(a);L=(165-50*abs(f-.45))*(1-(1-o)**3)
            for s2,an in((1,.62),(-1,.62)):
                dx,dy=tx*math.cos(an)-s2*ty*math.sin(an),ty*math.cos(an)+s2*tx*math.sin(an);nx,ny=-dy,dx;w=L*.19;B=[(px+dx*L*q+nx*w*k*math.sin(math.pi*q**.8),py+dy*L*q+ny*w*k*math.sin(math.pi*q**.8)) for k,qs in((1,np.linspace(0,1,12)),(-1,np.linspace(1,0,12))) for q in qs];poly(Q,B,R_*(1.05 if s2>0 else .80));poly(Q,[(px+nx*2.5,py+ny*2.5),(px+dx*L*.93,py+dy*L*.93),(px-nx*2.5,py-ny*2.5)],W_,.55)
        k=int(60*min(1,g*1.1))
        if k>2:
            q=np.zeros((H,W),np.uint8);cv2.polylines(q,[np.int32(np.array(P_[:k])*16)],False,255,9,cv2.LINE_AA,4);add(Q,q.astype(f32)/255,R_*.7)
_O=cv2.DISOpticalFlow_create(2);_gx,_gy=np.meshgrid(np.arange(960,dtype=f32),np.arange(720,dtype=f32))
def fused(v,R=2):
    "one picture of the clip, made calmer with its neighbours"
    rd=lambda d:cv2.imread(f'h2/k/{v+1+d:04d}.png');a=rd(0);g=cv2.cvtColor(a,6);S=a.astype(f32);N=np.ones((720,960,1),f32)
    for d in range(-R,R+1):
        b=rd(d) if d else None
        if b is None:continue
        fl=_O.calc(g,cv2.cvtColor(b,6),None);m=cv2.remap(b,_gx+fl[...,0],_gy+fl[...,1],2,borderMode=1).astype(f32);e=cv2.GaussianBlur(np.abs(m-a).mean(2),(0,0),2);k=np.exp(-(e/9)**2)[...,None]*.9;S+=m*k;N+=k
    return S/N
@lru_cache(4)
def hallcut(n):
    "the man of the corridor in grey; his face from the clip itself, the enhanced one is too hard when he is far away"
    x=pic(n);a=cv2.resize(cv2.imread(f'h2/m/{n[1:]}.png',0),(2560,1920),interpolation=2).astype(f32)/255;b=np.uint8(a>.5);c,l,q,_=cv2.connectedComponentsWithStats(b);b=l==1+q[1:,4].argmax();y0=int(np.argmax(b.sum(1)>12));v=int(n[1:]);h=float(np.interp(v,(500,521,533,543,552,560),(330,300,250,200,155,140)));r=b[y0+int(.12*h):y0+int(.5*h)];xc=float(np.median(np.where(r)[1]))
    y,X=np.mgrid[0:1920,0:2560].astype(f32);d=np.hypot((X-xc)/(.62*h),(y-y0-.52*h)/(.62*h));hd=ss(1.15,.86,d)
    o=cv2.resize(cv2.GaussianBlur(fused(v),(0,0),.55),(2560,1920),interpolation=cv2.INTER_CUBIC)/255;o=cn(o+.9*(o-G(o,5.)),0,1);w=(hd*.85*ss(505,518,float(v)))[...,None];x=x*(1-w)+o*w
    k=int(.34*h)|1;s=cv2.getStructuringElement(2,(k,k));top=hd*ss(y0+.62*h,y0+.45*h,y);a=np.maximum(a,cv2.morphologyEx(np.float32(b),cv2.MORPH_CLOSE,s)*top);a=ss(.45,.92,G(a,1.6)*(1-top)+G(a,6.)*top)
    L=x@A(.12,.38,.5);g=cn((L-.03)/.90,0,1)**.9*.965;t2=ss(y0+.72*h,y0+.5*h,y)*hd;g=g*(1-t2)+t2*np.minimum(g,.60+.18*cn((g-.60)/.36,0,1));a[1880:]=a[1879:1880];return np.dstack([np.repeat((g*a)[...,None],3,2),a]).astype(f32)
def hallman(t):
    c=hallcut(near(t));s,x,y=cam(t);dx,dy=jolt(t);k=1+.013*hit(t,BT);x=960+(x-960)*k;y=540+(y-540)*k;s*=k;return cv2.warpAffine(c,A((s,0,(x+dx)*K),(0,s,(y+dy)*K)),(W,H),flags=cv2.INTER_CUBIC,borderMode=0)
# *: the page is slit, red below it
SL=((36.30,(-80,1170),(1000,610)),(36.52,(1560,1240),(2660,670)),(36.74,(1330,1560),(2660,890)))
def slits(Q,t):
    for t0,a,b in SL:
        e=t-t0
        if e<0:continue
        a,b=np.array(a,float),np.array(b,float);g=min(1,e/.07);d=b-a;n=np.array([-d[1],d[0]])/np.linalg.norm(d);wd_=62*(1-math.exp(-e*11))+10*min(1,e*20);q=np.linspace(0,g,40);sh=np.sin(np.pi*np.clip(q/g,0,1))**.62;up=[a+d*u-n*wd_*s for u,s in zip(q,sh)];dn_=[a+d*u+n*wd_*s for u,s in zip(q,sh)]
        z=sheet();poly(z,[p-n*13*s for p,s in zip(up,sh)]+[p+n*11*s for p,s in zip(dn_,sh)][::-1],A(1,1,1));under(z,16,4,12,.35);poly(z,up+dn_[::-1],R_);i=np.zeros((H,W),np.uint8);cv2.fillPoly(i,[np.int32(np.array(up+dn_[::-1])*16)],255,cv2.LINE_AA,4);i=i.astype(f32)/255;s=G4(cv2.warpAffine(1-i,A((1,0,6),(0,1,20)),(W,H),borderValue=1.),14.)*i;z[...,:3]*=(1-.55*s)[...,None];Q[:]=Q*(1-z[...,3:])+z
# *: the line goes flat; *: the queen is torn in two
@lru_cache(None)
def queen(k):
    c=np.ones((CH,CW,3),f32)*A(.965,.975,.985);z=np.zeros((CH,CW),np.uint8);X=lambda x,y:(390+x*1.05,545+y*1.05);P_=[X(-215,150),X(-250,-130),X(-120,10),X(0,-200),X(120,10),X(250,-130),X(215,150)];cv2.fillPoly(z,[np.int32(np.array(P_)*16)],255,cv2.LINE_AA,4);cv2.fillPoly(z,[np.int32(np.array([X(-215,180),X(215,180),X(215,235),X(-215,235)])*16)],255,cv2.LINE_AA,4)
    for x,y,r in((-250,-160,30),(0,-235,36),(250,-160,30)):p=X(x,y);cv2.circle(z,(int(p[0]*16),int(p[1]*16)),int(r*16),255,-1,cv2.LINE_AA,4)
    o=(z.astype(f32)/255)[...,None];c=c*(1-o)+R_*o;c=corner(c,'Q','h');y,x=np.mgrid[0:CH,0:CW].astype(f32);e=np.minimum(np.minimum(x,CW-1-x),np.minimum(y,CH-1-y));c=c*(1-.22*ss(9,3,e))[...,None];a=shape()
    if k:
        r=np.random.default_rng(9);j=np.interp(np.arange(CH),np.linspace(0,CH,26),390+np.cumsum(r.uniform(-30,30,26))*.6+r.uniform(-22,22,26))[:,None]+G(r.normal(0,1,(CH,1)).astype(f32),1.2)*5;d=(x-j)*(-1 if k==1 else 1);c=c*(1-ss(22,18,d)[...,None])+A(1,1,1)*.97*ss(22,18,d)[...,None];a=a*ss(-1,1,d)
    return np.dstack([c*a[...,None],a]).astype(f32)
def put_(Q,q,x,y,kx,ky,a):z=cv2.warpAffine(q,np.float64(mat(x,y,kx,ky,a,CW,CH)),(W,H),flags=cv2.INTER_AREA);Q[:]=Q*(1-z[...,3:])+z
T3=37.72
@lru_cache(None)
def broken():
    c,T_,rn=shards();a=_bj(37.70);r=np.random.default_rng(12);L=[]
    for q,z in zip(T_,rn):
        q=np.clip(q,(-60,-60),(W+60,H+60));m=q.mean(0)
        if abs((q[1]-q[0])[0]*(q[2]-q[0])[1]-(q[1]-q[0])[1]*(q[2]-q[0])[0])<900:continue
        d=(m-c)/max(float(np.hypot(*(m-c))),60.);v=np.array([d[0]*(330+420*abs(z[4]))+90*z[1],-430-260*r.random()+d[1]*160]);v=v+np.array([(1 if m[0]>690 else -1)*1150*float(ss(620,150,abs(m[0]-690))*ss(1250,900,m[1])),0.]);yf=r.uniform(1250,1424);b=yf-m[1];g=2350.;T=(-v[1]+math.sqrt(max(v[1]**2+2*g*max(b,10.),1.)))/g;L.append((q,z,m,v,yf,T,r.uniform(.72,.86),float(np.hypot(*(m-c)))/2300*.10))
    return a,sorted(L,key=lambda l:l[4])
def floor(t,front):
    "the picture that broke comes down in pieces and stays on the ground: those further back first"
    a,L=broken();Q=sheet()
    for q,z,m,v,yf,T,sc,dl in L:
        e=max(0.,t-T3-dl);u=cl(e/T);land=u>=1
        if front!=(not land or yf>1372):continue
        e_=min(e,T);k=mix(1.,sc,u);x=m[0]+v[0]*e_+(v[0]*.16*(1-math.exp(-(e-T)*7)) if land else 0);y=m[1]+v[1]*e_+.5*2350*e_*e_
        if land:h=e-T;y=yf-max(0.,46*math.sin(math.pi*h/.16))*(h<.16)
        rx=u*u*1.24+z[1]*5*u*(1-u);ry=z[2]*5*u*(1-u)*1.2;rz=z[3]*1.3*u
        Rx=np.array([[1,0,0],[0,math.cos(rx),-math.sin(rx)],[0,math.sin(rx),math.cos(rx)]]);Ry=np.array([[math.cos(ry),0,math.sin(ry)],[0,1,0],[-math.sin(ry),0,math.cos(ry)]]);Rz=np.array([[math.cos(rz),-math.sin(rz),0],[math.sin(rz),math.cos(rz),0],[0,0,1]])
        p=np.hstack([q-m,np.zeros((3,1))])@(Rx@Ry@Rz).T*k;w=1700./np.maximum(1700.-p[:,2],500);o=(np.array([x,y])+p[:,:2]*w[:,None]).astype(f32)
        x0,y0=np.maximum(np.floor(o.min(0)-30).astype(int),0);x1,y1=np.minimum(np.ceil(o.max(0)+30).astype(int),[W,H])
        if x1-x0<3 or y1-y0<3:continue
        S=(slice(y0,y1),slice(x0,x1));o2=o-A(x0,y0);im=cv2.warpAffine(a.astype(f32),cv2.getAffineTransform(q.astype(f32),o2),(int(x1-x0),int(y1-y0)),flags=cv2.INTER_LINEAR,borderMode=1);kk=np.zeros(im.shape[:2],np.uint8);cv2.fillPoly(kk,[np.int32(o2*8)],255,cv2.LINE_AA,3);kk=kk.astype(f32)[...,None]/255
        on=min(1.,.45+e*8);sh=(.30*on*G(cv2.warpAffine(kk,A((1,0,8),(0,1,mix(16,7,u))),(im.shape[1],im.shape[0])),mix(9.,5.,u)))[...,None];q_=Q[S];q_[...,:3]*=1-sh;q_[...,3:]=q_[...,3:]+(1-q_[...,3:])*sh
        li=np.zeros(im.shape[:2],np.uint8);cv2.polylines(li,[np.int32(o2*8)],True,255,2,cv2.LINE_AA,3);l=li.astype(f32)[...,None]/255*kk;sn=.5+.5*math.sin(rx*1.3+ry);im=im*(1-.20*sn*on);lo=.6+.3*math.exp(-(t-T3)*9);im=im*(1-lo*l)+lo*l*(.55 if land else 1.);Q[S]=q_*(1-kk)+np.dstack([cn(im,0,1),np.ones(im.shape[:2],f32)])*kk
    return Q
def fallen(Q,t):
    "the word drops dead"
    if t<37.80:return
    if t<38.90:   # above the falling pieces
        a=np.zeros((H,W,3),f32);b=np.ones((H,W,3),f32)
        for F in(a,b):wd(F,t,((37.84,'*'),(38.22,'*')),1610,250,260,560,38.88)
        m=1-cn(b-a,0,1)[...,:1];Q[:]=Q*(1-m)+np.dstack([a,m])
    if t<38.31:return
    h=max(0.,t-38.62);u=cl(h/.30);y=mix(640,985,u*u);an=.62*u*u*(1-.55*u);k=1
    if h>.30:g=h-.30;an=.279*math.exp(-g*9)*math.cos(g*17)*1.-.035;y=1000-26*abs(math.sin(min(g,.26)/.26*math.pi))*math.exp(-g*6)
    a=np.zeros((H,W,3),f32);b=np.ones((H,W,3),f32);e=max(0,t-38.34);z=1+.30*math.exp(-e*15);s=min(340,720/width('*',1.))
    for F in(a,b):put(F,'*',mix(1480,1385,u)*K,y*K,s*K*z,R_,'r',an)
    m=1-cn(b-a,0,1)[...,:1];Q[:]=Q*(1-m)+np.dstack([a,m])
def singer(t,dx=0,dy=0):
    q=fig('M',max(t,37.73),float(np.interp(t-T3,(0,.45,.85,1.1,1.45,1.9),(.80,.79,.735,.76,.73,.72))),700,1398);return shift(q,dx,dy)
def qcard(F,t,dx=0,dy=0):
    e=t-38.84
    if e<=0:return
    u=1-math.exp(-e*11)*math.cos(e*9);fl=math.pi*(1-float(ss(39.08,39.34,t)));x,y=1330+dx*K,mix(-700,640,u)+dy*K;k=.60+.03*math.exp(-max(t-39.30,0)*9)*(t>39.3);r=4.+3*math.sin(e*3);w=rod(np.array([0,0,1.]),math.radians(r))@rod(np.array([0,1.,0]),fl);z=abs(math.cos(fl))
    a=cv2.warpAffine(shape(),np.float64(mat(x+16,y+30,k*max(z,.05),k,math.radians(r),CW,CH)),(W,H));F[:]=F*(1-.30*G4(a,26.)[...,None]);cardpose(F,scene(20.05+(t-39.1)*.8,2),back(),np.array([x,y,0.]),w,k)
def kim(Q,t):
    if t>=T3:Q[:]=floor(t,False)
def strokes(Q,t):
    "two strokes of a brush under the last word"
    for t0,y,x0,x1 in((33.42,1010,300,1120),(33.54,1062,420,1060)):
        g=eo(t0,t0+.13,t)
        if g>0:
            q=np.linspace(0,g,40);w=13*np.sin(np.pi*np.clip(q*.9+.07,0,1))**.5;x=x0+(x1-x0)*q;yy=y-26*q+10*np.sin(q*5);poly(Q,list(zip(x,yy-w))+list(zip(x,yy+w))[::-1],R_)
# *: one great letter; * pulls it away
def ugly(Q,t):
    badge(Q,t);e=t-41.52
    if 0<=e<.42:q=np.zeros((H,W,3),f32);blast(q,1960,930,e,760,A(1,1,1));add(Q,q[...,0],INK)
def badge(Q,t):
    e=t-40.40
    if e<0 or t>41.75:return
    k=1-math.exp(-e*13)*math.cos(e*17) if e<1 else 1.;k*=1+.07*math.exp(-max(0,t-40.68)*12)*(t>40.68);x,y,a=1290,1010,.5*e;n=1
    if t>41.32:q=t-41.32;x-=9500*q*q+1000*q;a-=3*q;n=15
    for i in range(n):
        dx=((19000*max(0,t-41.32)+1000)/FPS*.55*(i/max(1,n-1)-.5)) if n>1 else 0;z=sheet() if i==0 else z;P_=[(x+dx+(575 if j%2 else 500)*k*math.cos(a+j*math.pi/26),y+(575 if j%2 else 500)*k*math.sin(a+j*math.pi/26)) for j in range(52)];m=sheet();poly(m,P_,R_);poly(m,[(x+dx+440*k*math.cos(j*.05),y+440*k*math.sin(j*.05)) for j in range(126)],W_);poly(m,[(x+dx+424*k*math.cos(j*.05),y+424*k*math.sin(j*.05)) for j in range(126)],R_);z=z+m/n
    Q[:]=under(z)
# the street
@lru_cache(None)
def houses(k):
    r=np.random.default_rng(70+k);Q=np.zeros((1200,W,4),f32);x=-60;c=A(.80,.815,.83) if k==0 else A(.62,.635,.65)
    while x<W:
        w=int(r.uniform(170,330));h=int(r.uniform(420,980) if k==0 else r.uniform(260,560));x0,x1=max(0,x),min(W,x+w)
        if x1>x0:
            Q[1200-h:,x0:x1,:3]=c*r.uniform(.94,1.05);Q[1200-h:,x0:x1,3]=1
            if r.random()<.5:a,b=x+int(w*.2),x+int(w*.55);Q[1200-h-40:1200-h,max(0,a):max(0,min(b,W)),:3]=c;Q[1200-h-40:1200-h,max(0,a):max(0,min(b,W)),3]=1
            for yy in range(1200-h+36,1180,64):
                for xx in range(x+26,x+w-44,54):
                    if xx>0 and xx+26<W and r.random()<.72:Q[yy:yy+36,xx:xx+26,:3]=(A(.97,.97,.965) if r.random()<.86 else R_)
        x+=w+int(r.uniform(-4,14))
    return Q
def street(Q,t):
    for k,t0,y in((0,42.16,H-1010),(1,42.22,H-930)):
        e=t-t0
        if e>0:o=1300*math.exp(-e*12)*math.cos(e*6);z=cv2.warpAffine(houses(k),A((1,0,-40*e*(k+1)),(0,1,y+o)),(W,H));Q[:]=Q*(1-z[...,3:])+z
# the sign of peace, it breaks
PX,PY,PR=960,710,450
@lru_cache(4)
def peace(n):
    Q=sheet();q=np.zeros((H,W),np.uint8);p=lambda x,y:(int(x*16),int(y*16));w=74;cv2.circle(q,p(PX,PY),PR*16,255,w,cv2.LINE_AA,4);cv2.line(q,p(PX,PY-PR),p(PX,PY+PR),255,w,cv2.LINE_AA,4)
    for sd in(-1,1):cv2.line(q,p(PX,PY),p(PX+sd*PR*.707,PY+PR*.707),255,w,cv2.LINE_AA,4)
    a=q.astype(f32)/255
    if n:   # cracks
        r=np.random.default_rng(14);c=np.zeros((H,W),np.uint8)
        for a0 in np.linspace(0,6.28,11,endpoint=False):
            x,y=PX-60.,PY-90.;an=a0+r.uniform(-.2,.2);P_=[(x,y)]
            for _ in range(12):an+=r.uniform(-.5,.5);x+=62*math.cos(an);y+=62*math.sin(an);P_.append((x,y))
            cv2.polylines(c,[np.int32(np.array(P_)*16)],False,255,7,cv2.LINE_AA,4)
        a=a*(1-c.astype(f32)/255)
    add(Q,a,R_);return Q
def sign_(Q,t):
    e=t-42.88
    if e<0:return
    if t<43.50:
        k=(1-math.exp(-e*16)*math.cos(e*20))*(1+(.05*math.exp(-(t-43.24)*14) if t>43.24 else 0));j=9*math.exp(-(t-43.24)*9)*math.sin((t-43.24)*120) if t>43.24 else 0;Q[:]=under(cv2.warpAffine(peace(2 if t>=43.24 else 0),np.float64(mat(PX+j,PY,k,k,.03*math.sin(t*5),2*PX,2*PY)),(W,H),flags=cv2.INTER_LINEAR))
    else:fall(Q,'peace',PX,PY,t-43.50,1.2)
# the word goes out in rings
def rings(Q,t):
    d=np.hypot(X_-1160,(Y_-560));free=1-np.maximum(ss(930,850,X_)*ss(250,330,Y_)*ss(930,850,Y_),ss(1560,1640,X_)*ss(390,460,Y_)*ss(790,720,Y_))
    for i,h in enumerate((44.0,44.26,44.54,44.68,44.82,45.0)):
        e=t-h
        if 0<e<.75:R0=120+2300*e;w=mix(34,6,e/.75);o=(1-e/.75)**.8*float(ss(45.32,45.08,t));add(Q,ss(w/2+1.5,w/2-1.5,np.abs(d-R0))*o*free,R_ if i%2==0 else INK)
# ------------------------------------------------ all of it together
BACK=((28.36,30.656,track),(30.656,33.08,target),(33.08,33.736,strokes),(33.736,35.95,temple),(35.95,37.72,slits),(37.72,39.60,kim),(39.60,42.10,ugly),(42.10,42.834,street),(42.834,43.961,sign_),(43.961,45.14,rings),(45.14,45.32,rings))
@lru_cache(4)
def backs(t):
    for a,b,f in BACK:
        if a<=t<b:Q=sheet();f(Q,t);return Q if Q[...,3].max()>0 else None
def fronts(t):
    if not T3<=t<39.60:return None
    Q=floor(t,True);fallen(Q,t);return Q
_shot=shot
PM={}
def pmask(n):
    if n not in PM:
        if n=='f':a=ss(.35,.95,G(np.load('h5/p/fa.npy').astype(f32),1.2))
        else:
            x=photo('t');a=np.load('h6/p/ts.npy').astype(f32);b=np.uint8(a>0);b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));c,l,q,_=cv2.connectedComponentsWithStats(b);b=np.uint8(l==1+q[1:,4].argmax());i=1-b;c,l,q,_=cv2.connectedComponentsWithStats(i,connectivity=4)
            for j in range(1,c):
                if q[j,4]<900:b[l==j]=1
            a=cn(a*.35+.5,0,1)*cv2.dilate(b,np.ones((3,3),np.uint8));a=np.maximum(a,cv2.erode(b,np.ones((5,5),np.uint8)));a=cv2.resize(a,(x.shape[1],x.shape[0]),interpolation=2);a=ss(.42,.92,G(a,5.))
        PM[n]=a
    return PM[n]
def still2(F,n,t,dx,dy):
    "as still(), but nothing behind him shows through"
    s,x,y,ax,ay,t0,t1,gh,hits=PH[n];u=(t-t0)/(t1-t0);k=(1+.05*u)*(1+.016*hit(t,BT))
    for h in hits:
        if t>h-.02:k*=1+.055*eo(h-.02,h+.12,t)+.03*math.exp(-max(t-h,0)*11)
    M=rs(k,.55*math.sin((t-t0)*2.6),ax,ay,dx*K+10*math.sin((t-t0)*3.1),dy*K)@np.array([[s,0,x],[0,s,y],[0,0,1]],f32);a=cv2.warpAffine(pmask(n),M[:2],(W,H),flags=cv2.INTER_LINEAR)[...,None];w=still(np.ones((H,W,3),f32),n,t,dx,dy);return F*(1-a)*w+w*a
def shot(F,t,dx=0,dy=0,z=1.,blur=False):
    if 33.735<=t<35.95:ov(F,cn(shift(hallman(t),dx,dy),0,1));return F
    if 30.655<=t<31.70:ov(F,cn(shift(steady(t),dx,dy),0,1));return F
    if 31.70<=t<31.94:   # he drops out of the picture, the next shot falls in behind him
        S=cn(steady(min(t,31.82)),0,1);M=men(None,max(t,31.78));n=17;O=0
        for i in range(n):
            q=t+(i/(n-1)-.5)/FPS*.8;u=cl((q-31.70)/.20);v=u*u*(3-2*u);E=F.copy()
            if v<.98:ov(E,shift(S,0,1150*v))
            if v>.02:ov(E,shift(M,0,-1150*(1-v)))
            O=O+E/n
        return O
    if 35.95<=t<37.72:return still2(F,'t',t,dx,dy)
    if 37.72<=t<39.60:qcard(F,t,dx,dy);ov(F,singer(t,dx,dy));return F
    if not blur and 28.36<=t<29.45:   # a figure that is only half there lets the track through
        m=_shot(F.copy(),t,dx,dy,z);men(F,t);v=ss(1000,1150,X_);v=(v*ss(28.75,29.05,t)+(1-v)*ss(29.40,29.15,t))[...,None].astype(f32);return m*(1-v)+F*v
    if not blur and (28.36<=t<30.655 or 31.94<=t<33.08 or 39.60<=t<46.28):men(F,t);return F
    return _shot(F,t,dx,dy,z)
def set_(F,t,dx=0,dy=0,blur=False):
    "what lies behind, the men, what falls in front"
    q=backs(round(t,3))
    if q is not None:ov(F,shift(q,dx,dy))
    return F
def base(t0):
    t=film(t0)
    if not 28.1<=t0<46.6:return _base(t0)
    for tc,dx,dy in RUN:
        if tc-.13<=t<tc+.17:
            n=25;O=0;A1=backs(round(min(t,tc-.002),3));B1=backs(round(max(t,tc+.002),3));fa,fb=fronts(round(min(t,tc-.002),3)),fronts(round(max(t,tc+.002),3))
            for i in range(n):
                q=t+(i/(n-1)-.5)/FPS*.8;F=page();u=(q-(tc-.13))/.30;v=u*u*(3-2*u)
                for on,tt,d,bk,fk in((v<.97,min(t,tc-.002),v,A1,fa),(v>.03,max(t,tc+.002),v-1,B1,fb)):
                    if on:
                        if bk is not None:ov(F,shift(bk,dx*d*2000,dy*d*1500))
                        F=shot(F,tt,dx*d*2000,dy*d*1500,blur=True)
                        if fk is not None:ov(F,shift(fk,dx*d*2000,dy*d*1500))
                O=O+F/n
            words(O,t0);return O
    F=page();set_(F,t);words(F,t0);F=shot(F,t);q=fronts(round(t,3))
    if q is not None:ov(F,q)
    return F

# *: the medallion on his chest, and through it into the next shot
@lru_cache(None)
def medal():
    "the mask of the photograph, its shoulders drawn after the brightened original (pixels as sent)"
    def curve(P,n=14):
        P=np.array(P,float);P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);L=[]
        for a,b,c,d in zip(P,P[1:],P[2:],P[3:]):
            for u in np.linspace(0,1,n,endpoint=False):L.append(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
        return [tuple(q) for q in L]+[tuple(P[-2])]
    a=alpha('z').copy();k=a.shape[1]/852
    def area(p,q=3.2):z=np.zeros(a.shape,np.uint8);cv2.fillPoly(z,[np.int32(np.array(p)*k*16)],255,cv2.LINE_AA,4);return ss(.30,.70,G(z.astype(f32)/255,q))
    lf=curve([(357,336),(346,338),(322,347),(290,358),(258,368),(232,379),(214,392),(203,407),(194,423),(186,443),(179.5,465)])
    rt=curve([(588,363),(612,362),(640,365),(664,372),(684,385),(697,404),(703,428),(704,455),(703,482),(703,505),(707,526),(716,548)])
    hd=curve([(545,266),(550,280),(555,300),(560,318),(566,334),(575,350),(588,363)])
    a=a*(1-area(lf+[(120,465),(120,300),(357,300)]))*(1-area(hd+rt+[(800,548),(800,240),(545,240)]))*(1-area([(609.5,607),(601.5,622),(592.5,637),(588.5,645),(622,645),(618.5,636),(614.5,628),(611.8,619)],1.8))
    for p in(lf+[(300,470),(420,470),(420,346),(380,340)],rt+[(690,540),(640,450),(622,405),(612,384)],[(436,278),(492,274),(508,312),(502,360),(522,400),(560,470),(538,462),(470,392),(440,345)],[(216,612),(226,640),(200,690),(184,740),(166,800),(156,830),(120,830),(135,785),(156,738),(176,698),(194,650),(206,620)]):a=np.maximum(a,area(p))
    a=cn(a,0,1);x=cv2.imread('h7/p/z2.png').astype(f32)/255;x=cn(warm(x**.80,.9)*1.06,0,1);sh=area([(357,338),(290,356),(232,376),(205,400),(212,440),(300,440),(352,420)],14.)*(1-ss(.10,.30,G(x.mean(2),3.)));y_=G(cv2.resize(x.mean(2),None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA),5.);y_=cv2.resize(y_,(x.shape[1],x.shape[0]),interpolation=cv2.INTER_LINEAR);x=np.maximum(x,(sh*(.150+.012*np.random.default_rng(3).standard_normal(sh.shape).astype(f32)))[...,None]);q=np.dstack([x*a[...,None],a]).astype(f32)[:3300];return cv2.resize(q,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),q
MX2,MY2=1652,1972
J0,J1=30.44,31.32
def jz(t):
    "scale of the photograph and the place of the medallion on the page"
    u=cl((t-J0)/(J1-J0));e=.30*u+.70*u**2.2;return .485*math.exp(math.log(10.4/.485)*e)*(1+.02*(min(t,J0)-30.2)),mix(790,1280,e),mix(868,720,e)
def jpic(t):
    s,x,y=jz(t);j=int(s>.62);d=(2,1)[j]
    return cn(cv2.warpAffine(medal()[j],np.float64([[s*d,0,x-MX2*s],[0,s*d,y-MY2*s]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=0),0,1)
def jw(t):
    F=page();n=1 if t<30.46 else 9 if t<30.66 else 19;c=0
    for i in range(n):c=c+jpic(t+((i/(n-1)-.5)/FPS*.6 if n>1 else 0))/n
    h=cv2.warpAffine(c[...,3],A((1,0,16),(0,1,26)),(W,H));F=F*(1-.22*G4(h,30.)[...,None]);ov(F,c)
    s,x,y=jz(t);s0,x0,y0=jz(J0);k=s/s0
    if k<3.2:   # the words stay on the page of the photograph and leave with it
        Q=np.zeros((H,W,3),f32);Q2=np.ones((H,W,3),f32)
        for q in(Q,Q2):wd(q,t,((30.32,'*'),(30.42,'*')),1580,270,240,560);wd(q,t,((30.60,'*',R_),),1580,500,310,600)
        a=1-cn(Q2-Q,0,1);kk=1+(k-1)*.55;M=A((kk,0,x-x0*kk),(0,kk,y-y0*kk));w=lambda q:cv2.warpAffine(q,M,(W,H),flags=cv2.INTER_LINEAR);Q,a=w(Q),w(a);F=F*(1-a)+Q
    return F
def about(q,x,y,s):return cv2.warpAffine(q,A((s,0,x-x*s),(0,s,y-y*s)),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def jewel(t):
    if t<30.40:
        a=_bj(min(t,30.24));b=jw(t);O=0;n=23
        for i in range(n):
            q=t+(i/(n-1)-.5)/FPS*.85;u=cl((q-30.16)/.24);v=u**2.4/(u**2.4+(1-u)**2.4);e=int(round(v*W));g=np.empty_like(a);g[:, :W-e]=a[:,e:];g[:,W-e:]=b[:, :e];O=O+g
        return O/n
    F=jw(t);o=float(ss(30.70,30.92,t))
    if o>0:   # the next shot stands inside the medallion and grows with it
        s,x,y=jz(t);r=187*.86*s;k=min(1.,max(.16,r/1180));v=(k-.16)/.84;cx,cy=mix(1010,1280,v),mix(800,720,v);B=cv2.warpAffine(_bj(t).astype(f32),A((k,0,x-cx*k),(0,k,y-cy*k)),(W,H),flags=cv2.INTER_AREA if k>.9 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) if k<.999 else _bj(t)
        d=np.hypot(X_-x,Y_-y);q=np.maximum(3.,r*.035);m=ss(r+q,r-q,d)*o;e=ss(r*.80,r*1.0,d)*.30*(1-v);F=F*(1-m[...,None])+B*(1-e[...,None])*m[...,None]
    return F
_bj=base
def base(t0):
    if 30.16<=t0<31.33:return jewel(t0)
    F=_bj(t0)
    if 31.2<t0<33.0:
        x=sum((18 if i%2 else -18)*math.exp(-(t0-h[0])*20)*math.cos((t0-h[0])*70) for i,h in enumerate(HOLES) if t0>=h[0]);y=sum(12*math.exp(-(t0-h[0])*20)*math.cos((t0-h[0])*60) for h in HOLES if t0>=h[0])
        if abs(x)+abs(y)>.3:F=cv2.warpAffine(F.astype(f32),A((1,0,x),(0,1,y)),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return F
