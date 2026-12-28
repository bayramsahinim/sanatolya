# ------------------------------------------------ the first lines get their pictures too
def solid(c,cs=17,hole_=26000):
    "the men as a cut-out: colour times matte, matte"
    w=c.min(2);a=cn((.955-w)/.20,0,1);b=cv2.morphologyEx(np.uint8(a>.45),cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(cs,cs)));n,l,q,_=cv2.connectedComponentsWithStats(1-b,connectivity=4);z=np.zeros(n,bool);z[1:]=q[1:,4]<hole_;f=np.uint8(b|z[l]);f=G(cv2.erode(f,np.ones((5,5),np.uint8)).astype(f32),1.2)*ss(.975,.93,G(w,9.));a=np.maximum(a,f)
    return np.dstack([cn(c-(1-a[...,None]),0,1),a]).astype(f32)
@lru_cache(3)
def mlay(t):return solid(layer(t)[0])
def men(F,t,crop=None):
    c=mlay(round(t,4));s,x,y=cam(t);dx,dy=jolt(t);k=1+.013*hit(t,BT);x=960+(x-960)*k;y=540+(y-540)*k;s*=k;q=cv2.warpAffine(c,A((s,0,(x+dx)*K),(0,s,(y+dy)*K)),(W,H),flags=cv2.INTER_CUBIC,borderMode=0);a=cn(q[...,3:],0,1)
    if F is None:return q
    F[:]=F*(1-a)+cn(q[...,:3],0,1)
def ov(F,q):F[:]=F*(1-q[...,3:])+q[...,:3]
# *: his cards stand in a row like dominoes and go down one after another
ND=7;CDH=690.;CDW=CDH*780/1090;WD=np.array([.80,0,-.60]);NN=np.array([.60,0,.80])
def where(i):q=i/(ND-1);return np.array([mix(-1010,2010,q),0,mix(2000,3750,q)])
def flat3(p):p=np.asarray(p,np.float64);z=np.maximum(p[...,2],300);return np.stack([1280+2000*p[...,0]/z,730+2000*(690+p[...,1])/z],-1)
@lru_cache(None)
def biggy(kind='b'):
    "the photographs on the cards, a man on each"
    n,cx,y0,h,v=dict(b=('h4/p/b0.jpg',622,0,1455,'J'),l=('h7/p/ug.png',700,0,1872,'9'),r=('h7/p/ug.png',1475,0,1872,'8'),J=('h7/p/Jg.png',885,0,1628,'5'),K=('h7/p/Kg.png',1885,330,1298,'7'),I=('h7/p/Ig.png',616,60,1488,'6'))[kind];p=cv2.imread(n).astype(f32)/255;p=cn(p/(.985 if kind=='b' else 1),0,1);k=(CH-2*QY)/h
    M=np.array([[k,0,CW/2-cx*k],[0,k,QY-y0*k]]);o=cn(cv2.warpAffine(p,M,(CW,CH),flags=cv2.INTER_AREA,borderMode=0,borderValue=(1,1,1)),0,1);d=np.ones((CH,CW,3),f32)*A(.965,.975,.985);y,x=np.mgrid[0:CH,0:CW].astype(f32);e=np.minimum(np.minimum(x-QX,CW-1-QX-x),np.minimum(y-QY,CH-1-QY-y));m=ss(-.5,.5,e)[...,None];d=d*(1-m+m*o);l=(ss(-7,-6,e)*ss(1,0,e))[...,None];d=corner(d*(1-l)+INK*l,v,'c');e=np.minimum(np.minimum(x,CW-1-x),np.minimum(y,CH-1-y));d=d*(1-.22*ss(9,3,e))[...,None];return np.dstack([d*shape()[...,None],shape()]).astype(f32)
DROW='JbKlIrK'
T0F,STEP=15.14,.066
def lean(i,t):
    "how far a card has gone over: slow at first, then it falls and comes to rest on the next"
    e=t-T0F-i*STEP
    if e<=0:return 0.
    end=math.radians(77 if i<ND-1 else 89);a=.04*min(1,e/.05)+.5*42.*e*e
    if a<end:return a
    f=e-math.sqrt(max(0,(end-.04)/21.));return end-.07*math.exp(-f*14)*abs(math.sin(f*30))
def chain(F,t):
    if not 14.70<=t<16.0:return
    sink=26000*max(0,t-15.80)**2;sh=np.zeros((H//4,W//4),f32);L=[]
    for i in range(ND):
        e=t-14.70-i*.045
        if e<0:continue
        u=min(1,e/.15);up=-(1-u*u)*1500;b=abs(math.sin((e-.15)*26))*math.exp(-(e-.15)*17)*46 if e>.15 else 0;c=where(i)+np.array([0,up-b,0]);a=lean(i,t);V=np.array([0,-math.cos(a),0])+NN*math.sin(a)
        P3=np.array([c-WD*CDW/2+V*CDH,c+WD*CDW/2+V*CDH,c+WD*CDW/2,c-WD*CDW/2]);L.append((P3,np.array([0,-math.sin(a),0])*0+NN*math.cos(a)+np.array([0,math.sin(a),0]),a,DROW[i]))
        g=P3.copy();h=-g[:,1];g[:,0]+=.34*h;g[:,2]+=.30*h;g[:,1]=0
        if up>-700:z=np.zeros(sh.shape,np.uint8);cv2.fillPoly(z,[np.int32((flat3(g)+[0,sink])/4*8)],255,cv2.LINE_AA,3);sh=np.maximum(sh,z.astype(f32)/255)
    F[:]=F*(1-.26*cv2.resize(cv2.GaussianBlur(sh,(0,0),6.),(W,H),interpolation=cv2.INTER_LINEAR)[...,None])
    for P3,n,a,kd in L[::-1]:
        q=biggy(kd)
        s3=[flat3(P3+n*d)+[0,sink] for d in(16,8,0)]
        for k,p in enumerate(s3):
            if (p[:,1]<0).all() or (p[:,1]>H).all():continue
            if k<2:
                z=np.zeros((H,W),np.uint8);cv2.fillConvexPoly(z,np.int32(p*8),255,cv2.LINE_AA,3);x0,x1=int(cl(p[:,0].min()-2,0,W)),int(cl(p[:,0].max()+3,0,W));y0,y1=int(cl(p[:,1].min()-2,0,H)),int(cl(p[:,1].max()+3,0,H));S=(slice(y0,y1),slice(x0,x1));m=z[S].astype(f32)[...,None]/255;F[S]=F[S]*(1-m)+m*A(.60,.61,.62)
            else:
                w=int(np.hypot(*(p[2]-p[3])));qq,(hh,ww)=q,q.shape[:2]
                if w<330:qq=half_(kd);hh,ww=qq.shape[:2]
                M=cv2.getPerspectiveTransform(A((0,0),(ww,0),(ww,hh),(0,hh)),p.astype(f32));o=cv2.warpPerspective(qq,M,(W,H),flags=cv2.INTER_LINEAR);l=1-.10*math.sin(a)**2;F[:]=F*(1-o[...,3:])+o[...,:3]*l
@lru_cache(None)
def half_(kd):return cv2.resize(biggy(kd),(CW//2,CH//2),interpolation=cv2.INTER_AREA)
# *: the sun goes down behind palms, on * they rush past
@lru_cache(None)
def palm(seed):
    r=np.random.default_rng(seed);k=2;w,h=900,1500;im=Image.new('L',(w*k,h*k));d=ImageDraw.Draw(im);b=r.uniform(60,130)*r.choice([-1,1]);P_=[];tx=lambda q:450+b*(q**2-1)
    for q in np.linspace(0,1,40):P_.append((tx(q),1500-1130*q,15-7*q+1.6*math.sin(q*150)))
    d.polygon([((x-s)*k,y*k) for x,y,s in P_]+[((x+s)*k,y*k) for x,y,s in P_[::-1]],fill=255);ox,oy=450,372
    for a0 in np.linspace(-200,20,13):
        a=math.radians(a0+r.uniform(-7,7));L=r.uniform(300,395);x,y=ox,oy;dr=r.uniform(.9,1.5);last=None
        for q in np.linspace(0,1,54):
            an=a+(dr if math.cos(a)>0 else -dr)*q*q*1.05;x+=L/54*math.cos(an);y+=L/54*math.sin(an)
            for sd in(-1,1):
                l=78*math.sin(math.pi*min(1,q*.93+.10))**.75;bn=an+sd*(1.0-.35*q);e=(x+l*math.cos(bn)*.9,y+l*math.sin(bn)+l*.33);d.polygon([((x-3.6*math.cos(an))*k,(y-3.6*math.sin(an))*k),((x+3.6*math.cos(an))*k,(y+3.6*math.sin(an))*k),(e[0]*k,e[1]*k)],fill=255)
            if last:d.line([(last[0]*k,last[1]*k),(x*k,y*k)],fill=255,width=int(k*(7-5*q)))
            last=(x,y)
    return np.asarray(im.resize((w,h),Image.LANCZOS)).astype(f32)/255
@lru_cache(None)
def sign():
    "the man with the W, clean at the edge"
    x=cv2.imread('h4/p/w2.png').astype(f32)/255;x=cn(warm(x,.86)*1.06,0,1);a=G(np.load('h6/p/wa.npy').astype(f32),1.);a=cv2.resize(a,(x.shape[1],x.shape[0])) if a.shape!=x.shape[:2] else a;i=ss(.90,.99,cv2.erode(a,np.ones((9,9),np.uint8)));q=G(x*i[...,None],5.)/np.maximum(G(i,5.),.02)[...,None];x=x*i[...,None]+q*(1-i[...,None]);a=ss(.52,.97,a)[...,None];return np.dstack([x*a,a]).astype(f32)
def west(F,t):
    if not 15.76<=t<17.4:return
    up=eo(15.76,16.12,t);cy=1010+(1-up)*1000;d=np.hypot(X_-1280,Y_-cy);m=ss(603,600,d);g=(Y_-cy)/600
    for i in range(6):
        y=cy+70+i*88-(t*38)%88*0;m=m*(1-ss(3+i*5.5,1+i*5.5,np.abs(Y_-y)))
    c=R_*(1.06-.22*cn(g*.5+.5,0,1))[...,None];F[:]=F*(1-m[...,None])+c*m[...,None]
    z=ss(16.62,16.95,t);tr=0 if t<16.62 else 2100*((t-16.62)-.16*(1-math.exp(-(t-16.62)/.16)));hold=3400
    for i,(x,s,sd,par) in enumerate(((170,.70,3,1.),(2380,.73,8,1.),(610,.52,15,.62),(1960,.55,21,.62),(2900,.72,3,1.),(3300,.54,15,.62),(3700,.73,8,1.),(4500,.70,21,1.))):
        xx=x-tr*par;up=eo(15.90+.05*(i%4),16.26+.05*(i%4),t);p=palm(sd)
        if not -600<xx<W+600:continue
        a=.022*math.sin(t*3+i);n=5 if z>0 else 1;o=0
        for j in range(n):o=o+cv2.warpAffine(p,np.float64(mat(xx-2100*par*float(z)*(j/(max(1,n-1))-.5)/FPS*.5,1460-750*s+(1-up)*1500,s,s,a,900,1500)),(W,H),flags=cv2.INTER_AREA if s<.8 else cv2.INTER_LINEAR)/n
        o=o[...,None]*(1. if par==1. else .82);F[:]=F*(1-o)+INK*o
    e=t-15.98
    if e>0:   # he comes up in front of the sun
        k=.88*(1+.035*e)*(1+.016*hit(t,BT));u=1-math.exp(-e*13)*math.cos(e*13);k*=1+sum(.045*math.exp(-(t-h)*10) for h in(16.24,16.80) if t>h);dg=math.radians(.7*math.sin(e*3.2)+(1-u)*7+(1.2*math.sin(t*17)*math.exp(-abs(t-16.95)*5) if t>16.62 else 0));q=sign();m=np.float64(mat(1270+6*math.sin(t*4),1466+max((1-u)*1300,-8.)-(5*abs(math.sin(t*15)) if t>16.62 else 0),k,k,dg,2*622,2*q.shape[0]));z=cv2.warpAffine(q,m,(W,H),flags=cv2.INTER_AREA if k<.8 else cv2.INTER_CUBIC);sh=G4(z[...,3],22.);F[:]=F*(1-.22*sh[...,None]);ov(F,cn(z,0,1))
# cards
def suit(k,n=400):
    q=3;N=n*q;im=Image.new('L',(N,N));d=ImageDraw.Draw(im);E=lambda x,y,r:d.ellipse([(x-r)*N,(y-r)*N,(x+r)*N,(y+r)*N],fill=255);L=lambda P_:d.polygon([(x*N,y*N) for x,y in P_],fill=255)
    def heart(f):
        g=[(.5+.0285*16*math.sin(a)**3,.47-f*.0285*(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))) for a in np.linspace(0,2*math.pi,200)];L(g)
    if k=='h':heart(1)
    elif k=='d':L([(.5,.05),(.84,.5),(.5,.95),(.16,.5)])
    else:
        if k=='s':heart(-1)
        else:E(.5,.27,.20);E(.28,.55,.20);E(.72,.55,.20);E(.5,.5,.12)
        L([(.47,.5),(.53,.5),(.56,.80),(.68,.93),(.32,.93),(.44,.80)])
    return np.asarray(im.resize((n,n),Image.LANCZOS)).astype(f32)/255
CW,CH=780,1090
@lru_cache(None)
def shape():
    im=Image.new('L',(CW*2,CH*2));ImageDraw.Draw(im).rounded_rectangle([2,2,CW*2-3,CH*2-3],84,fill=255);return np.asarray(im.resize((CW,CH),Image.LANCZOS)).astype(f32)/255
def corner(c,v,k):
    col=R_ if k in'hd' else INK;q=np.zeros((CH,CW,3),f32);a,l,h,b=T(v,'r');z=100/a.shape[0]*1.15;m=mat(62,92,z*.92,z,0,a.shape[1],a.shape[0]);o=cv2.warpAffine(a,np.float64(m),(CW,CH),flags=cv2.INTER_AREA);s=suit(k);o=np.maximum(o,cv2.warpAffine(s,np.float64(mat(62,186,.18,.18,0,400,400)),(CW,CH),flags=cv2.INTER_AREA));o=np.maximum(o,o[::-1,::-1])[...,None];return c*(1-o)+col*o
@lru_cache(None)
def pip(v,k):
    c=np.ones((CH,CW,3),f32)*A(.965,.975,.985);o=cv2.warpAffine(suit(k,800),np.float64(mat(CW/2,CH/2,.58,.58,0,800,800)),(CW,CH),flags=cv2.INTER_AREA)[...,None];c=c*(1-o)+(R_ if k in'hd' else INK)*o;c=corner(c,v,k);return np.dstack([c*shape()[...,None],shape()]).astype(f32)
@lru_cache(None)
def back():
    y,x=np.mgrid[0:CH,0:CW].astype(f32);c=np.ones((CH,CW,3),f32)*A(.965,.975,.985);d=np.minimum(np.minimum(x,CW-1-x),np.minimum(y,CH-1-y));m=ss(37,39,d);u,v=(x+y)/46,(x-y)/46;g=ss(.40,.30,np.abs((u%1)-.5))*ss(.40,.30,np.abs((v%1)-.5));p=R_*(.72+.34*g)[...,None];p=p*(1-(ss(48,50,d)*ss(58,56,d))[...,None])+W_*(ss(48,50,d)*ss(58,56,d))[...,None];c=c*(1-m[...,None])+p*m[...,None]
    r=np.hypot(x-CW/2,y-CH/2);o=ss(152,149,r)[...,None];c=c*(1-o)+R_*o;o=(ss(149,147,r)*ss(138,140,r))[...,None];c=c*(1-o)+W_*o;put(c,'godrap.tv',CW/2,CH/2,58,W_,'r');return np.dstack([c*shape()[...,None],shape()]).astype(f32)
@lru_cache(None)
def mini(i):
    q=pip(*(('A','s'),('K','h'),('Q','d'),('J','s'),('10','h'),('A','d'),('K','s'),('Q','h'),('A','h'),('9','c'))[i]) if i>=0 else back();return cv2.resize(q,(390,545),interpolation=cv2.INTER_AREA)
@lru_cache(None)
def deck():
    r=np.random.default_rng(6);L=[]
    for tb,n in((17.34,16),(17.86,20)):
        for i in range(n):
            ax=r.normal(size=3)*np.array([1,1,.5]);ax/=np.linalg.norm(ax);x=r.uniform(-1,1);L.append((tb+r.uniform(0,.10),1280+x*330,np.array([x*1500+r.uniform(-500,500),-r.uniform(2300,3500),r.uniform(-900,1100)]),ax,r.uniform(5,11)*r.choice([-1,1]),r.uniform(0,6.28),int(r.integers(0,10)),r.uniform(.62,.86)))
    return L
def cardpose(F,q,b,c,w,s):
    "a card in the air: q its face, b its back, c the middle, w the turn"
    E=w[:,:2]*s;f0=2300.;h,g=q.shape[:2];C=np.array([(-g/2,-h/2),(g/2,-h/2),(g/2,h/2),(-g/2,h/2)]);p=(E@C.T).T+c;z=1-p[:,2]/f0
    if z.min()<.25:return
    x=1280+(p[:,0]-1280)/z;y=720+(p[:,1]-720)/z;x0,x1,y0,y1=int(cl(x.min()-2,0,W)),int(cl(x.max()+3,0,W)),int(cl(y.min()-2,0,H)),int(cl(y.max()+3,0,H))
    if x1-x0<3 or y1-y0<3:return
    fr_=(x[1]-x[0])*(y[2]-y[0])-(y[1]-y[0])*(x[2]-x[0])>0;t_=q if fr_ else b[:,::-1];M=cv2.getPerspectiveTransform(C.astype(f32)+A(g/2,h/2),np.stack([x-x0,y-y0],1).astype(f32));o=cv2.warpPerspective(t_,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR);l=.80+.22*abs(float(w[2,2]));S=(slice(y0,y1),slice(x0,x1));F[S]=F[S]*(1-o[...,3:])+o[...,:3]*l
def spray(F,t,front):
    for tb,x,v,ax,om,ph,i,s in deck():
        e=t-tb
        if e<0 or e>1.7 or (v[2]>250 and abs(v[0])>1050)!=front:continue
        c=np.array([x,1330.,0])+v*e+np.array([0,.5*5400*e*e,0]);cardpose(F,mini(i),mini(-1),c,rod(ax,ph+om*e),s)
# three cards: the jack, the king and the queen
HAND=((-1,'J','c',(448,888),-4.,18.26,(560,1000)),(0,'K','s',(1280,880),1.2,18.44,(1285,800)),(1,'Q','h',(2112,888),4.2,18.70,(1880,760)))
QX,QY=122,62
def scene(t,i):
    "his part of the picture, in the frame of a court card"
    q=men(None,t);x0,cw=((390,600),(885,610),(1520,720))[i];k=(CW-2*QX)/cw;M=np.array([[k,0,QX-k*x0],[0,k,CH-QY-k*1440]]);o=cv2.warpAffine(q,M,(CW,CH),flags=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC,borderMode=1);d=np.ones((CH,CW,3),f32)*A(.965,.975,.985)
    y_,x_=np.mgrid[0:CH,0:CW].astype(f32);e=np.minimum(np.minimum(x_-QX,CW-1-QX-x_),np.minimum(y_-QY,CH-1-QY-y_));m=ss(-.5,.5,e)[...,None];o=o*m;d=d*(1-cn(o[...,3:],0,1))+cn(o[...,:3],0,1);_,v,s,*__=HAND[i];l=(ss(-7,-6,e)*ss(1,0,e))[...,None];d=d*(1-l)+(R_ if s in'hd' else INK)*l;d=corner(d,v,s)
    e=np.minimum(np.minimum(x_,CW-1-x_),np.minimum(y_,CH-1-y_));d=d*(1-.16*ss(7,2,e))[...,None];return np.dstack([d*shape()[...,None],shape()]).astype(f32)
def hand(F,t):
    sw=float(ss(19.52,19.92,t));pr=float(ss(19.80,20.30,t));L=[]
    for i,(sd,v,s,(cx,cy),dg,t0,_) in enumerate(HAND):
        e=t-(t0-.22)
        if e<0:continue
        u=eo(0,.22,e);y=cy+(1-u)*1500;x=cx;flip=math.pi*(1-float(ss(t0,t0+.20,t)));k=1+.035*math.exp(-max(t-t0-.12,0)*9)*(t>t0+.1)+.012*hit(t,BT);r=dg+1.0*math.sin(t*2.1+i*2)
        if i==0:
            for h in(18.50,19.30):k+=.05*math.exp(-(t-h)*8) if t>h else 0
            q=float(ss(19.72,20.14,t));flip+=math.pi*q;q=float(ss(19.80,20.45,t));y+=q*190;x-=q*170;r-=q*13
        if i==1:x+=sw*300-pr*130;r+=sw*4-pr*7;y+=sw*10+pr*70;k+=.05*sw+.10*pr+(.05*math.exp(-(t-19.90)*7) if t>19.9 else 0)
        if i==2:x+=sw*20-pr*40;r+=sw*3+pr*2;y+=sw*6+pr*70;k+=.13*pr+(.05*math.exp(-(t-20.38)*7) if t>20.38 else 0)
        L.append((i,x,y,k,r,flip))
    for i,x,y,k,r,flip in sorted(L,key=lambda l:(0,2,1)[l[0]]):
        w=rod(np.array([0,0,1.]),math.radians(r))@rod(np.array([0,1.,0]),flip);z=abs(math.cos(flip));a=cv2.warpAffine(shape(),np.float64(mat(x+16,y+30,k*max(z,.05),k,math.radians(r),CW,CH)),(W,H));F[:]=F*(1-.30*G4(a,26.)[...,None]);cardpose(F,scene(t,i),back(),np.array([x,y,0.]),w,k)
    h=t-20.00
    if h>0:   # a heart between the two, it beats with the words
        z=(1-math.exp(-h*13)*math.cos(h*16))*.92*(1+sum(.20*math.exp(-(t-b)*9) for b in(20.16,20.38) if t>b));x,y=1790,560
        m=np.float64(mat(x,y,z,z,.10,400,400));o=cv2.warpAffine(suit('h'),m,(W,H),flags=cv2.INTER_AREA)[...,None];q=G4(cv2.warpAffine(suit('h'),m+np.array([[0,0,10],[0,0,20]]),(W,H)),16.)[...,None];F[:]=F*(1-.35*q);F[:]=F*(1-o)+R_*o
# words that burst
@lru_cache(None)
def glass(txt,seed,n=46):
    "a word in pieces: small pictures of the letters, each with its middle"
    a=T(txt,'r',600)[0];h,w=a.shape;r=np.random.default_rng(seed);ys,xs=np.where(a>.5);j=r.choice(len(ys),n,replace=False);C=np.stack([xs[j],ys[j]],1).astype(f32);y,x=np.mgrid[0:h,0:w].astype(f32);l=np.argmin((x[...,None]-C[:,0])**2+(y[...,None]-C[:,1])**2,2);L=[]
    for i in range(n):
        m=a*(l==i)
        if m.sum()<30:continue
        yy,xx=np.where(m>.02);y0,y1,x0,x1=yy.min(),yy.max()+1,xx.min(),xx.max()+1;L.append((np.pad(m[y0:y1,x0:x1],3),(x0+x1)/2,(y0+y1)/2,r.uniform(-1,1,4)))
    return L,w,h
def burst(F,txt,cx,cy,size,col,e,seed,pw=1.,g=3600,bias=0):
    L,w,h=glass(txt,seed);s=size/600
    for m,x,y,r in L:
        dx,dy=(x-w/2)*s,(y-h/2)*s;d=math.hypot(dx,dy)+60;v=pw*(1500+900*r[0]);q=1-math.exp(-e*5.);X=cx+dx+dx/d*v*q*.62+r[1]*260*q+bias*e;Y=cy+dy+dy/d*v*q*.42-300*q*pw+.5*g*e*e;z=s*(1+.9*max(0,r[2])*q);a=r[3]*7*e;c=max(.12,abs(math.cos(r[1]*6*e)));stamp(F,m,mat(X,Y,z*c,z,a,m.shape[1],m.shape[0]),col*(1-.25*(1-c)) if col is not INK else INK+.10*(1-c))
def blast(F,x,y,e,R=620,col=None):
    "short lines thrown out of a stroke"
    if not 0<=e<.30:return
    r=np.random.default_rng(int(x));q=1-math.exp(-e*14)
    for i in range(22):
        a=i*2*math.pi/22+r.uniform(-.1,.1);l=r.uniform(.55,1.);p0,p1=R*l*(.35+.65*q),R*l*(.35+.65*q)*(.55+.45*min(1,e*5));w=max(1,int(11*(1-e/.30)));cv2.line(F,(int(x+p1*math.cos(a)),int(y+.7*p1*math.sin(a))),(int(x+p0*math.cos(a)),int(y+.7*p0*math.sin(a))),tuple(float(v) for v in (R_ if col is None else col)),w,cv2.LINE_AA)
BB=1240
def bust(F,t):
    s=lambda z:z*K;cx=1480*K
    wd(F,t,((20.76,'*'),),1130,262,220,240,21.24)
    if t<21.20:wd(F,t,((21.00,'*'),),1590,250,330,580)
    blast(F,1590*K,250*K,t-21.0,760)
    if 21.20<=t<22.0:burst(F,'*',1590*K,262*K,300*K*1.16,INK,t-21.20,5,1.,7500,500)
    wd(F,t,((21.28,'*'),),1600,250,250,400,21.46)
    if t<21.75:boys(F,t)
    blast(F,1510*K,590*K,t-21.70,900,INK)
def boys(F,t):
    j=0 if t<21.70 else 10*math.sin((t-21.7)*150);wd(F,t,((21.48,'*',R_),),1510+j,240,400,640);wd(F,t,((21.70,'*',R_),),1510-j,590,400,720)
def shards2(F,t):
    if 21.75<=t<21.90:boys(F,t)
    elif 21.90<=t<22.45:burst(F,'*',1510*K,250*K,400*K*1.16,R_,t-21.90,7,1.2,12500,1500);burst(F,'*',1510*K,600*K,400*K*1.16,R_,t-21.90,9,1.2,12500,1500)
CUTW=17.11
def early(t):
    F=page()
    if t<16.2:
        chain(F,t);wd(F,t,((13.82,'*',R_),(14.08,'*'),(14.24,'*')),1510,330,250,720,14.54)
        wd(F,t,((14.52,'*'),(14.74,'*'),(14.84,'*',R_)),1490,190,270,720,15.88);wd(F,t,((15.14,'*'),(15.34,'*')),1490,425,270,640,15.88)
        q=men(None,t if t<15.5 else 15.5+.22*(1-math.exp(-(t-15.5)/.22)));e=t-15.80
        if e>0:   # he goes down behind the rising sun
            q=cv2.warpAffine(q,A((1,0,0),(0,1,26000*e*e)),(W,H),flags=cv2.INTER_LINEAR,borderMode=0);q=q*ss(1012+(1-eo(15.76,16.12,t))*1000,1008+(1-eo(15.76,16.12,t))*1000,Y_)[...,None]
        ov(F,q)
    if t<CUTW:
        west(F,t);wd(F,t,((16.00,'*',R_),(16.24,'*',R_)),960,165,300,1500,16.46);wd(F,t,((16.48,'*'),(16.64,'*'),(16.80,'*',R_)),960,165,280,1500);return F
    if t<18.45:
        spray(F,t,False);wd(F,t,((17.14,'*'),(17.38,'*',R_),(17.68,'*'),(17.88,'*')),960,150,230,1650,18.24)
        o=1-float(ss(18.16,18.34,t))
        if o>0:ov(F,men(None,t)*o)
    if t>=18.02:hand(F,t)
    if t>=18.24:wd(F,t,((18.28,'*'),(18.50,'*'),(18.76,'*'),(18.96,'*'),(19.12,'*'),(19.30,'*',R_)),960,112,200,1650,19.56);wd(F,t,((19.60,'*'),(19.78,'*'),(19.90,'*',R_),(20.16,'*'),(20.38,'*')),960,112,200,1650)
    if t>17.3:spray(F,t,True)
    return F
def busted(t):
    F=page();bust(F,t);men(F,t);return F
# behind the eye: he goes on rapping, the heart at his back breaks
EYT=[None]
@lru_cache(3)
def inner(i):return solid(clean(grade(pic(f'y{i:04d}'))),7,900)
@lru_cache(None)
def heart2():
    "the two halves of a heart along a jagged line"
    a=suit('h',1200);y,x=np.mgrid[0:1200,0:1200].astype(f32);r=np.random.default_rng(4);k=np.arange(0,1201,92);e=np.interp(np.arange(1200),k,600+np.where(np.arange(len(k))%2,1,-1)*r.uniform(38,74,len(k)))[:,None].astype(f32);l=a*ss(.8,-.8,x-e);return l,a*ss(-.8,.8,x-e),e
def soul(t):
    F=page();c=EYT[0] if EYT[0] is not None else t;e=t-24.92;q=0
    if e>-.02:
        up=1-math.exp(-(e+.02)*26);sz=.98*up*(1+.10*math.exp(-max(e,0)*9)*math.cos(e*30));b=max(0,t-25.17);v=b*b;L,Rr,_=heart2()
        for sd,h in((-1,L),(1,Rr)):
            o=0;a=sd*(.9*(1-math.exp(-b*9))*.16+1.7*v);m=np.float64(mat(1000+sd*(70*(1-math.exp(-b*12))+520*v),760+1500*v,sz,sz,a,1200,1200));z=cv2.warpAffine(h,m,(W,H),flags=cv2.INTER_AREA)
            sh=G4(cv2.warpAffine(h,m+np.array([[0,0,12],[0,0,22]]),(W,H)),16.);F=F*(1-.20*sh[...,None]);F=F*(1-z[...,None])+R_*z[...,None]
    words(F,t);i=int(cl(3+round((c-24.48)*FPS),3,33));u=cl((c-24.48)/1.27);s=mix(.95,1.17,u);hy=float(np.interp(i,(3,8,14,20,26,33),(180,215,330,400,360,340)));k=1+.013*hit(t,BT)+sum(.035*math.exp(-(t-h)*11) for h in(24.66,24.92) if t>h);s*=k
    z=cv2.warpAffine(inner(i),A((s,0,mix(1290,930,float(ss(24.56,24.86,t)) if EYT[0] is None else float(ss(24.56,24.86,EYT[0])))-1590*s),(0,s,150-hy*s)),(W,H),flags=cv2.INTER_CUBIC,borderMode=0);ov(F,cn(z,0,1));words(F,t,1);return F
_f3=fr
def fr(t):
    if 14.66<=t<20.646:return early(t)
    if 20.646<=t<21.897:return busted(t)
    if 24.64<=t<25.74:return soul(t)
    return _f3(t)
def down(t,g=roll(21.897,0,1)):
    F=g(t);shards2(F,t);return F
def after(t):F=fr(t);shards2(F,t);return F
TR=TR+[(16.96,17.26,roll(CUTW,1,0)),(20.50,20.80,roll(20.646,-1,0)),(21.75,22.05,down),(22.05,22.45,after)]
def eye2(t):
    EYT[0]=t;F=eye(t);EYT[0]=None;return F
TR=[(a,b,eye2 if f is eye else f) for a,b,f in TR]
