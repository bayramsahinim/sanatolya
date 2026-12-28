# ------------------------------------------------ the big changes of scene: each one comes out of a word
def zoomed(F,z,ex,ey,tx,ty,bv=(0,0,0),bm=0):
    return cv2.warpAffine(F,A((z,0,tx-z*ex),(0,z,ty-z*ey)),(W,H),flags=cv2.INTER_CUBIC,borderMode=bm,borderValue=bv)
def roll(tc,dx,dy,w=.15):
    "one page pushes the other away"
    def f(t):
        a=fr(min(t,tc-.055));b=fr(max(t,tc+.003));O=0;n=23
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
        v=[cl((t+z/FPS*.42-(tc-w))/(2*w)) for z in(-1,1)];v=[u**2.4/(u**2.4+(1-u)**2.4) for u in v];k=int((v[1]-v[0])*(W if dx else H)/n)+1
        return cv2.blur(cv2.blur(O,(k,1) if dx else (1,k)),(k,1) if dx else (1,k)) if k>1 else O
    return f
# "see": into the eye
@lru_cache(None)
def eyepic():return cv2.imread('h6/p/eye.png').astype(f32)/255
EYE=(23.94,24.78)
def eye(t):
    a0,a1=EYE;tA=min(t,24.575);u=cl((t-a0)/(a1-a0));Z=math.exp(4.62*(u**1.7*(.55+.45*u)));O=0
    s,x,y,ax,ay,t0,t1,_,hits=PH['d'];q=(tA-t0)/(t1-t0);k=(1+.05*q)*(1+.016*hit(tA,BT))
    for h in hits:
        if tA>h-.02:k*=1+.055*eo(h-.02,h+.12,tA)+.03*math.exp(-max(tA-h,0)*11)
    M=rs(k,.55*math.sin((tA-t0)*2.6),ax,ay,10*math.sin((tA-t0)*3.1),0)@np.array([[s,0,x],[0,s,y],[0,0,1]],f32);p=M@A(623,1175,1);ex,ey=float(p[0]),float(p[1]);sc=s*k
    v=ss(0,.75,u);tx,ty=mix(ex,W/2,v),mix(ey,H/2,v);F=zoomed(base(tA),Z,ex,ey,tx,ty)
    if Z>1.6:
        e=eyepic();h,w=e.shape[:2];g=Z*sc/4;m=A((g,0,tx-g*(623-493)*4),(0,g,ty-g*(1175-1085)*4));al=ss(0,70,np.minimum(np.minimum(np.arange(w)[None],np.arange(w)[None,::-1]),np.minimum(np.arange(h)[:,None],np.arange(h)[::-1,None])).astype(f32))*float(ss(1.6,3.,Z))
        c=cn((e-A(.05,.012,.02))/A(.90,.95,.94),0,1);c=cn(warm(c,.9)*1.06,0,1);paste(F,c,al,m.astype(np.float64))
    if Z>1.5:   # rush: the picture streaks towards the eye
        for z in(1.03,1.06,1.09):F=F+zoomed(F if 0 else F,1,0,0,0,0)*0
        S=F
        for j in(1,2,4):S=.5*S+.5*zoomed(S,1+.012*j*float(ss(.2,.7,u)),tx,ty,tx,ty,bm=1)
        F=S
    r0=24*sc*Z   # the pupil opens onto the next picture
    o=float(ss(5,16,Z))
    if o>0:
        d=np.hypot(X_-tx,(Y_-ty)*1.02);m=(ss(r0*1.0,r0*.86,d)*o)[...,None];b=mix(.42,1.,ss(.45,1.,u));B=zoomed(fr(max(t,24.645)),b,W/2,H/2,tx,ty,(float(PG[0]),float(PG[1]),float(PG[2])),0);B=B*(1-.75*(ss(r0*.5,r0*.95,d)*float(ss(1.,.75,u)))[...,None]);F=F*(1-m)+B*m
    if t<24.63:words(F,t,1)   # the words stay where they are, the camera passes under them
    return F
# "rip": the page tears
@lru_cache(None)
def edge(seed,n=1440,a=1.):
    r=np.random.default_rng(seed);y=np.arange(n,dtype=f32);o=0
    for s,k in((260,46),(90,20),(26,9),(7,3.5),(2,1.4)):o=o+np.interp(y,np.arange(0,n+s,s),r.normal(size=len(np.arange(0,n+s,s))))*k*a
    return o.astype(f32)
def tear(t):
    a=fr(min(t,25.68));B=fr(max(t,25.745));e=(1290+edge(5)-(np.arange(H)-720)*.16)[:,None];e2=e+16+np.abs(edge(9))[:,None]*.5;go=cl((t-25.50)/.17)*1.12*H;v=cl((t-25.60)/.40);v=v*v*(1.9-.9*v);open_=ss(go+20,go-420,Y_)
    F=B.copy();yy=np.arange(H,dtype=f32);op=95*cn((go-yy)/H,0,1.2)**1.25*(1+2*cl((t-25.58)/.1))
    for sd in(-1,1):
        m=rs(1.,sd*8*v,W/2+sd*700,H+300,sd*1500*v,90*v)
        if sd<0:al=ss(.8,-.8,X_-e);pa=ss(.8,-.8,X_-e2)
        else:al=ss(-.8,.8,X_-e2);pa=ss(-.8,.8,X_-e)
        lay=np.dstack([a*al[...,None]+(1-al[...,None])*A(.93,.94,.95)*(.96+.04*grain(3)[...,None]),pa]);lay=cv2.remap(lay,X_-sd*op[:,None],Y_,cv2.INTER_LINEAR,borderMode=1);q=cv2.warpAffine(lay,m[:2],(W,H),flags=cv2.INTER_LINEAR,borderMode=1);z=q[...,3:4]
        d=cv2.warpAffine(cv2.resize(G(cv2.resize(q[...,3],(640,360)),9.),(W,H)),A((1,0,-sd*16),(0,1,14)),(W,H),borderMode=1);F=F*(1-.42*d[...,None]*(1-z))
        F=F*(1-z)+q[...,:3]*z
    if go<H:   # not torn yet further down
        k=ss(go-40,go+4,Y_)[...,None];F=F*(1-k)+a*k
    return F
# "cut": one stroke across the page
def cut(t):
    a=fr(min(t,35.866));P0=np.array([-40.,1130.]);P1=np.array([2600.,250.]);d=(P1-P0)/np.linalg.norm(P1-P0);n=np.array([-d[1],d[0]]);D=(X_-P0[0])*n[0]+(Y_-P0[1])*n[1];S=(X_-P0[0])*d[0]+(Y_-P0[1])*d[1];g=cl((t-35.88)/.085)*2900
    v=cl((t-35.955)/.27);v=v*v*(2-v)*1.0
    if v>0:
        F=fr(max(t,35.975))
        for sd in(-1,1):
            x,y=n*sd*1500*v+d*sd*(26+900*v);q=cv2.warpAffine(np.dstack([a,ss(-.8,.8,D*sd)]),A((1,0,x),(0,1,y)),(W,H),flags=cv2.INTER_LINEAR,borderMode=1);z=q[...,3:4];sh=cv2.resize(G(cv2.resize(q[...,3],(640,360)),8.),(W,H))[...,None];F=F*(1-.35*sh*(1-z));F=F*(1-z)+q[...,:3]*z
    else:F=a.copy()
    if t<36.06:
        w=(7*ss(0,500,S)*ss(g+10,g-700,S) if v==0 else 9*(1-cl((t-35.955)/.10)));m=(ss(1.,-1.,np.abs(D)-w)*(S<g))[...,None];F=F*(1-m)+m*A(1,1,1);gl=np.exp(-np.abs(D)/60)*(S<g)*(1-cl((t-35.955)/.10));F=F+(R_*1.1-F)*(gl*.55*(1-m[...,0]))[...,None]
    return cn(F,0,1)
# "pieces": the picture breaks like glass
@lru_cache(None)
def shards():
    r=np.random.default_rng(21);c=np.array([1240.,560.]);P=[c+r.normal(size=2)*14]
    for i,R in enumerate((150,330,580,900,1330,1900)):
        n=(7,9,11,13,14,14)[i]
        for j in range(n):q=(j+r.uniform(-.28,.28)+.5*(i%2))/n*2*np.pi;P.append(c+np.array([math.cos(q)*1.25,math.sin(q)])*R*r.uniform(.86,1.14))
    P=np.array(P,f32);s=cv2.Subdiv2D((-4000,-4000,9000,9000));[s.insert((float(x),float(y))) for x,y in P];T_=[]
    for q in s.getTriangleList():
        q=q.reshape(3,2)
        if np.abs(q).max()<3900 and not((q[:,0]<0).all() or (q[:,0]>W).all() or (q[:,1]<0).all() or (q[:,1]>H).all()):T_.append(q)
    return c,T_,r.uniform(-1,1,(len(T_),5))
def pieces(t):
    tb=37.72;a=fr(min(t,37.665));c,T_,rn=shards()
    if t<tb:
        F=a.copy();g=cl((t-37.64)/.07)*2300;o=np.zeros((H,W),f32);q8=np.zeros((H,W),np.uint8)
        for q in T_:
            if np.hypot(*(q.mean(0)-c))<g:cv2.polylines(q8,[np.int32(q*8)],True,255,2,cv2.LINE_AA,3)
        o=q8.astype(f32)/255;d=cv2.warpAffine(o,A((1,0,3),(0,1,3)),(W,H));return cn(F*(1-.45*d[...,None])+.8*o[...,None]*(1-F*.2),0,1)
    F=fr(max(t,37.725));e=t-tb;L=[]
    for q,z in zip(T_,rn):
        m=q.mean(0);r=np.hypot(*(m-c));dl=max(0.,e-r/2300*.07);dl*=1+1.6*dl;L.append((q,z,m,r,dl))
    for q,z,m,r,dl in sorted(L,key=lambda l:-l[3]):
        dr=(m-c)/max(r,60.);dep=1+dl*(.5+.9*abs(z[0]));f0=1600.;rx,ry,rz=dl*z[1]*6,dl*z[2]*6,dl*z[3]*2.6;pos=m+dr*(dl*(2500+800*z[4]))+np.array([0,900*dl*dl]);v=np.hstack([q-m,np.zeros((3,1))])
        Rx=np.array([[1,0,0],[0,math.cos(rx),-math.sin(rx)],[0,math.sin(rx),math.cos(rx)]]);Ry=np.array([[math.cos(ry),0,math.sin(ry)],[0,1,0],[-math.sin(ry),0,math.cos(ry)]]);Rz=np.array([[math.cos(rz),-math.sin(rz),0],[math.sin(rz),math.cos(rz),0],[0,0,1]]);p=v@(Rz@Ry@Rx).T
        w=f0/np.maximum(f0-p[:,2],300);o=(np.array([W/2,H/2])+(pos-np.array([W/2,H/2]))*1.+p[:,:2]*w[:,None]*dep).astype(f32)
        x0,y0=np.maximum(np.floor(o.min(0)-34).astype(int),0);x1,y1=np.minimum(np.ceil(o.max(0)+34).astype(int),[W,H])
        if x1-x0<3 or y1-y0<3:continue
        M=cv2.getAffineTransform(q.astype(f32),o-A(x0,y0));im=cv2.warpAffine(a,M,(int(x1-x0),int(y1-y0)),flags=cv2.INTER_LINEAR,borderMode=1);k=np.zeros(im.shape[:2],np.uint8);cv2.fillPoly(k,[np.int32((o-A(x0,y0))*8)],255,cv2.LINE_AA,3);k=k.astype(f32)[...,None]/255;S=(slice(y0,y1),slice(x0,x1))
        sh=G(cv2.warpAffine(k,A((1,0,12),(0,1,16)),(im.shape[1],im.shape[0])),9.)[...,None];F[S]=F[S]*(1-.30*sh*min(1,dl*14)*(1-k))
        li=np.zeros(im.shape[:2],np.uint8);cv2.polylines(li,[np.int32((o-A(x0,y0))*8)],True,255,2,cv2.LINE_AA,3);sn=.5+.5*math.sin(rx*1.3+ry);im=im*(1-.22*sn*min(1,dl*9))+.16*max(0,math.sin(ry*2+z[0]*3))*min(1,dl*9)
        F[S]=F[S]*(1-k)+cn(im,0,1)*k;l=li.astype(f32)[...,None]/255*k;F[S]=F[S]*(1-.55*l)+.55*l
    return F
# through the hole of a letter
@lru_cache(None)
def hole(word,which):
    "glyphs, a soft mask of one closed hole, its middle and radius"
    a,_,h,_b=T(word,'r',600);b=np.uint8(a<.5);n,l,q,_=cv2.connectedComponentsWithStats(b,connectivity=4);c=[j for j in range(1,n) if q[j,0]>0 and q[j,1]>0 and q[j,0]+q[j,2]<a.shape[1] and q[j,1]+q[j,3]<a.shape[0] and q[j,4]>300];c.sort(key=lambda j:q[j,0]);j=c[which];m=np.uint8(l==j);d=cv2.distanceTransform(m,2,5);y,x=np.unravel_index(d.argmax(),d.shape);w=cv2.dilate(m,np.ones((9,9),np.uint8));return a,((1-a)*w).astype(f32),int(x),int(y),float(d.max())
def through(t,span,Af,Bf,word,which,pos):
    u=cl((t-span[0])/(span[1]-span[0]));a,m,lx,ly,lr=hole(word,which);x0,y0,g=pos;ex,ey=x0+lx*g,y0+ly*g;Z=math.exp(math.log(2300/(lr*g))*(u**1.5*(.7+.3*u)));v=float(ss(0,.8,u));tx,ty=mix(ex,W/2,v),mix(ey,H/2,v);P_=tuple(float(q) for q in PG)
    F=zoomed(Af,Z,ex,ey,tx,ty,P_,1);S=F
    for j in(1,2,4):S=.5*S+.5*zoomed(S,1+.010*j*float(ss(.1,.6,u)),tx,ty,tx,ty,bm=1)
    q=Z*g;M=A((q,0,tx-q*lx),(0,q,ty-q*ly));k=cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=0);w=max(.06,min(.40,.62/q));k=ss(.5-w,.5+w,k)[...,None]
    if q>1.6:   # the letter itself stays sharp
        z=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=0);z=ss(.5-w,.5+w,z)[...,None];S=S*(1-z)+INK*z
    b=min(1.,max(.05,lr*q*3.1/720));b=mix(b,1.,float(ss(.75,1.,u)));B=zoomed(Bf,b,W/2,H/2,mix(tx,W/2,float(ss(.75,1.,u))),mix(ty,H/2,float(ss(.75,1.,u))),P_,0)
    return S*(1-k)+B*k
def spot(ws,word_i,cx,cy,size,wid,t,t0,tw):
    "left, top and scale of a word as line() sets it"
    size=size*K*(1+.02*(t-t0))*1.16;L=[width(x,size*z,f) for x,z,f in ws];g=.20*size;tot=sum(L)+g*(len(ws)-1)
    if tot>wid*K:q=wid*K/tot;size*=q;L=[l*q for l in L];g*=q;tot=wid*K
    x=cx*K-tot/2+sum(L[:word_i])+g*word_i+L[word_i]/2;z=1+.18*math.exp(-max(t-tw,0)*17);a,l,h,b=T(ws[word_i][0],'r');cap=T('H','r')[3];s=size*z/600;y=cy*K+((b[1]+b[3])/2-(cap[1]+cap[3])/2)*s;return x-s*a.shape[1]/2,y-s*a.shape[0]/2,s
NT=(47.56,48.22)
def night(t):
    tA=min(t,47.60);return through(t,NT,fr(tA),fr(max(t,47.665)),'*',0,spot((('*',1.,'r'),('*',.74,'k'),('*',1.,'r')),2,960,190,330,1650,tA,47.04,47.52))
# the opening: the name of the song, he stands before it; then through its last letter
TT=((11.849,'*'),(12.164,'*',R_),(12.479,'*'));OP=(12.62,13.20)
def opening(t):
    F=page();e=sum(math.exp(-(t-q)*12)*math.sin((t-q)*60) for q,*_ in TT if t>=q)
    line(F,t,TT,(960+3*e)*K,(190+7*e)*K,430*K*(1+.02*(t-11.849)),INK,wid=1760*K,pop=.55)
    s,x,y,ax,ay,t0,t1,_,hits=PH['c'];u=(t-t0)/(t1-t0);k=1+.05*u
    for h in hits:
        if t>h-.02:k*=1+.05*eo(h-.02,h+.12,t)+.03*math.exp(-max(t-h,0)*11)
    up=(1-eo(11.36,11.80,t))*900;m=(rs(k,.9*math.sin((t-t0)*4),ax,1440,0,up-6*e)@np.array([[s,0,x],[0,s,y],[0,0,1]],f32))[:2];paste(F,photo('c'),alpha('c'),m.astype(np.float64));return F
def start(t):
    tA=min(t,12.80);return through(t,OP,opening(tA),fr(max(t,13.092)),'Up',0,spot((('Hit',1.,'r'),("'Em",1.,'r'),('Up',1.,'r')),2,960,190,430*(1+.02*(tA-11.849)),1760,tA,tA,12.479))
# "wax": a record rolls across and takes the page with it
WX=(49.94,50.46)
def disc_(F,cx,cy,R,rot):
    x0,x1,y0,y1=[int(cl(v,0,m)) for v,m in((cx-R-4,W),(cx+R+4,W),(cy-R-4,H),(cy+R+4,H))]
    if x1-x0<2:return F
    s=(slice(y0,y1),slice(x0,x1));x,y=X_[s]-cx,Y_[s]-cy;r=np.hypot(x,y);th=np.arctan2(y,x);g=.055+.018*np.sin(r*1.15)+.02*np.sin(r*.071)+.012*np.sin(r*.31);sh=np.maximum(0,np.cos(2*(th-.6)))**14*.30+np.maximum(0,np.cos(2*(th+.95)))**30*.16;c=(g*(1+0*r)+sh*(.6+.4*np.sin(r*.62)))[...,None]*A(1,1,1);wb=ss(-1.2,1.2,R*.36-r)[...,None];c=c*(1-wb)+wb*R_*(.98-.10*ss(R*.30,R*.36,r))[...,None];ho=ss(-1.2,1.2,R*.028-r)[...,None];c=c*(1-ho)+PG*ho;a=ss(-1.2,1.2,R-r)[...,None];F[s]=F[s]*(1-a)+c*a
    for sg in(0,math.pi):put(F,'godrap.tv',cx+R*.19*math.sin(rot+sg),cy-R*.19*math.cos(rot+sg),R*.10,W_,'r',ang=rot+sg)
    return F
def wax(t):
    a=fr(min(t,50.06));b=fr(max(t,50.125));O=0;n=17;R=880.
    for i in range(n):
        q=t+(i/(n-1)-.5)/FPS*.42;u=cl((q-WX[0])/(WX[1]-WX[0]));u=u*.55+.45*u*u*(3-2*u);cx=mix(-R-40,W+R+40,u);G_=b.copy();e=int(cl(cx,0,W));G_[:,e:]=a[:,e:];d=G4x(cx,R);G_=G_*(1-.35*d);O=O+disc_(G_,cx,730.,R,cx/R)/n
    return O
def G4x(cx,R):return ss(R+90,R-60,np.hypot(X_-cx-10,Y_-760.))[...,None]
TR=[(OP[0],OP[1],start),(22.955,23.255,roll(23.0985,-1,0)),(EYE[0],EYE[1],eye),(25.50,26.02,tear),(35.88,36.24,cut),(37.64,38.45,pieces),(NT[0],NT[1],night),(48.95,49.25,roll(49.0907,0,-1)),(WX[0],WX[1],wax)]
