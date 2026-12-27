import sys;sys.path[:0]=['h']
from eng import *
# ================================================================ pieces
@lru_cache(None)
def photo(n):
    if n=='hands':x=cv2.imread('h/hands.png').astype(f32)/255;g=x@A(.2,.4,.4);g=cn((g-.05)/.88,0,1);g[-14:]=0;return g,np.ones_like(g)
    if n=='hood':x=cv2.imread('h/hood.png').astype(f32)/255;g=x@A(.2,.4,.4);return cn((g-.04)/.86,0,1)**.95,np.ones_like(g)
    p=cv2.imread(f'g5/{n}.png')[...,:3].astype(f32)/255;a=np.load(f'g5/{n}_a.npy').astype(f32);g=p@A(.18,.50,.32)
    if a.shape!=g.shape:a=cv2.resize(a,(g.shape[1],g.shape[0]))
    lo,hi=np.percentile(g[a>.8],[1.,99.4]);g=cn((g-lo)/(hi-lo),0,1)**.62;g=.55*g+.45*g*g*(3-2*g);g=cn(g+.4*(g-G(g,2.2)),0,1);return g.astype(f32),a
def sun(F,x,y,r,glow=.22,col=RED):
    d=np.hypot(X_-x,Y_-y)
    if glow:F*=(1-glow*np.exp(-cn(d-r,0,None)/70))[...,None]*A(1,1,.15)+(glow*np.exp(-cn(d-r,0,None)/70))[...,None]*A(0,0,.85)*0+(glow*.0) if 0 else 1
    a=cn(r-d+.5,0,1)[...,None];F*=1-a;F+=a*col*(1-.10*cn((Y_-y)/r,0,1))[...,None]
def star4(x,y,r,op=1.,rot=0.):
    c,s=math.cos(rot),math.sin(rot);dx,dy=np.abs((X_-x)*c+(Y_-y)*s),np.abs(-(X_-x)*s+(Y_-y)*c);d=np.hypot(dx,dy)
    return op*(np.exp(-d/(r*.16))+.9*np.exp(-dy/(r*.016))*np.exp(-dx/(r*.55))+.9*np.exp(-dx/(r*.016))*np.exp(-dy/(r*.55)))
def flashw(F,k):return F+(WHT*1.08-F)*k if k>.003 else F
@lru_cache(None)
def king(kind='king',h=1100):
    "a turned chess piece, lit from the left; grey + matte"
    P=[(0,.30),(.02,.31),(.05,.31),(.06,.285),(.10,.275),(.12,.22),(.16,.19),(.18,.20),(.20,.165),(.26,.13),(.36,.105),(.48,.092),(.58,.088),(.62,.10),(.635,.17),(.655,.175),(.67,.125),(.685,.15),(.70,.155),(.715,.115),(.74,.115),(.80,.14),(.85,.165)]
    P+=[(.862,.17),(.872,.13),(.895,.05),(.905,.045)] if kind=='king' else [(.875,.185),(.885,.16),(.90,.11),(.925,.06),(.935,.05)]
    w=int(h*.72);y,x=np.mgrid[0:h,0:w].astype(f32);u=1-y/h;x=(x-w/2)/h;r=np.interp(u,[p[0] for p in P],[p[1] for p in P]).astype(f32);r=G(r,1.6);top=P[-1][0]
    dr=np.gradient(r,axis=0)*h;n=cn(x/np.maximum(r,1e-4),-1,1);nz=np.sqrt(1-n*n);l=1/np.sqrt(1+dr*dr);nx,ny,nz=n*l,dr*l,nz*l;ny=-(-ny)
    a=cn((r-np.abs(x))*h+.5,0,1)*(u<top);L=A(-.62,.45,.55);L/=np.linalg.norm(L);df=cn(nx*L[0]+ny*L[1]+nz*L[2],0,1);hx=A(L[0],L[1],L[2]+1);hx/=np.linalg.norm(hx);sp=cn(nx*hx[0]+ny*hx[1]+nz*hx[2],0,1)**60;rim=cn(nx,0,1)**5
    g=.035+.16*df+.95*sp+.40*rim*(1-nz)**.6+.18*np.exp(-((nx+.80)/.07)**2)
    im=Image.new('L',(w*2,h*2));d=ImageDraw.Draw(im);q=lambda *p:[((w/2+a_*h)*2,(1-b_)*h*2) for a_,b_ in p]
    if kind=='king':d.polygon(q((-.020,.89),(-.028,.935),(-.062,.925),(-.062,.972),(-.026,.966),(-.030,1.),(.030,1.),(.026,.966),(.062,.972),(.062,.925),(.028,.935),(.020,.89)),fill=255)
    else:
        for i in range(9):b=(i-4)*.040;d.ellipse([(w/2+(b-.017)*h)*2,(1-.905-.003*0+.0)*h*2,(w/2+(b+.017)*h)*2,(1-.868)*h*2],fill=255)
        d.ellipse([(w/2-.024*h)*2,(1-.983)*h*2,(w/2+.024*h)*2,(1-.930)*h*2],fill=255)
    c=np.asarray(im.resize((w,h),Image.LANCZOS)).astype(f32)/255;e=cn(c-np.roll(c,(5,5),(0,1)),0,1);cg=.08+.55*G(e,1.5)+.10*cn(1-(x+.06)*8,0,1);g=np.where(c>a,cg,g);a=np.maximum(a,c);return cn(g,0,1).astype(f32),a.astype(f32)
@lru_cache(None)
def shards(n=34,seed=4,w=1920,h=1080,cx=.5,cy=.5,conc=.33):
    "how a pane breaks: label of the piece for each pixel and the pieces' middles"
    r=np.random.default_rng(seed);P=np.stack([cx*w+r.normal(size=n)*w*conc,cy*h+r.normal(size=n)*h*conc],1).astype(f32);y,x=np.mgrid[0:h:2,0:w:2].astype(f32);b=np.full(x.shape,1e12,f32);L=np.zeros(x.shape,np.int32)
    j=cv2.resize(r.normal(size=(14,24)).astype(f32),(x.shape[1],x.shape[0]),interpolation=2)*13
    for i,(u,v) in enumerate(P):
        d=(x+j-u)**2+(y-j-v)**2;m=d<b;b[m]=d[m];L[m]=i
    L=cv2.resize(L.astype(np.uint8),(w,h),interpolation=0);C=np.array([[x_.mean() for x_ in np.nonzero(L==i)[::-1]] if (L==i).any() else [-9999,-9999] for i in range(n)],f32);return L,C,r.uniform(-1,1,(n,4))
def shatter(F,im,al,u,m=None,seed=4,n=34,cx=.5,cy=.5,spd=900.,grav=1500.,conc=.33,back=False):
    "pieces of the layer im (premult not needed) fly; u seconds since the blow"
    L,C,R=shards(n,seed,im.shape[1],im.shape[0],cx,cy,conc);h,w=L.shape;o=np.array([cx*w,cy*h])
    for i in range(n):
        if C[i][0]<-999:continue
        y0,y1,x0,x1=bbox(n,seed,w,h,cx,cy,conc)[i];k=(L[y0:y1,x0:x1]==i).astype(f32);k=cv2.GaussianBlur(k,(3,3),0)*al[y0:y1,x0:x1]
        if k.max()<.05:continue
        d=C[i]-o;nn=np.linalg.norm(d)+40;v=d/nn*spd*(.55+.9*abs(R[i][0]))*(1+90/nn);z=1+u*(.9*R[i][1]+.25);ax=C[i][0]+v[0]*u+R[i][2]*160*u;ay=C[i][1]+v[1]*u-260*u*abs(R[i][3])+grav*u*u/2
        if z<.15:continue
        q=math.cos(R[i][2]*6*u);M=mat(0,0,z*(.25+.75*abs(q)),z,R[i][3]*4.*u,x1-x0,y1-y0);mx=np.array([C[i][0]-x0,C[i][1]-y0]);M[:,2]+=np.array([ax,ay])-(M[:,:2]@mx+M[:,2]);p=im[y0:y1,x0:x1]
        if m is not None:B=np.vstack([m,[0,0,1]]);M=(B@np.vstack([M,[0,0,1]]))[:2]
        paste(F,p*(1-.35*abs(R[i][1])*min(1,u*3)) if p.ndim==3 else p[...,None].repeat(3,2),k,M)
@lru_cache(None)
def bbox(n,seed,w,h,cx,cy,conc):
    L=shards(n,seed,w,h,cx,cy,conc)[0];o=[]
    for i in range(n):
        y,x=np.nonzero(L==i);o.append((max(0,y.min()-3),y.max()+4,max(0,x.min()-3),x.max()+4) if len(y) else (0,1,0,1))
    return o
import types
_w=open('west10.py').read();_i=_w.index("def palm(seed");_j=_w.index("def palms(")
_n=dict(np=np,math=math,Image=Image,ImageDraw=ImageDraw,G=G,A=np.asarray,f32=f32,RED=A(.1,.07,1.),mix=mix);exec(_w[_i:_j],_n)
@lru_cache(None)
def palm(k):return _n['palm'](k)[...,3]
_g=open('g5/mtest.py').read();_i=_g.index("def city()");_j=_g.index("def stars(");exec(_g[_i:_j],_n)
@lru_cache(None)
def city():return _n['city']()
def palms(F,t,L,col,rise=1.,dx=0.):
    for i,(x,h,y,k) in enumerate(L):a=palm(k);s=h/a.shape[0];stamp(F,a,mat(x-dx,y-h/2+(1-rise)*h*1.2,s,s,0,a.shape[1],a.shape[0],.012*math.sin(t*1.7+i)),col)
# ================================================================ scenes
C_='C%s'
HOT=A(.12,.10,1.)
def cam(F,z,x=0.,y=0.,ox=960,oy=540,ang=0.):
    c,n=math.cos(ang)*z,math.sin(ang)*z;return cv2.warpAffine(F,A((c,-n,ox+x-c*ox+n*oy),(n,c,oy+y-n*ox-c*oy)),(W,H),flags=1,borderMode=cv2.BORDER_REFLECT)
def clones(t):
    F=pap(WHT);q=t-T0;k=hit(t);sun(F,960,470,355*(1+.035*k)+30*q);O=[]
    v=.62;z0=lambda i:i
    for i,(x,z) in enumerate(((0,1.16),(-1.15,1.85),(1.15,2.0),(-2.2,2.7),(0.05,2.9),(2.25,2.9),(-1.1,4.2),(1.2,4.4),(-3.2,4.3),(3.3,4.5),(0,5.4),(-2.2,5.5),(2.3,5.6))):
        zz=z-(v if i else .50)*q-(0 if i else .30*max(0,(q-1.05))**2)
        if i and zz<.9:zz=.9+(zz-.9)*.3
        O.append((max(zz,.11),x,i))
    for z,x,i in sorted(O,reverse=True):
        n=(int(q*FPS)+i*5)%32;n=n if n<16 else 32-n;g,a=ink(f_(421+n));s=1.02/z*.98;hor=430;foot=hor+610/z;cx=960+x*330/z*1.25;oy,ox=1262,975
        if i==0:w_=ss(.62,.20,z);foot=mix(foot,540,w_);oy=mix(1262,700,w_);cx=mix(cx,960,w_);ox=mix(975,1010,w_)
        man(F,g,a,cx,foot,s,ox,oy,lift=cl((z-1.6)*.13,0,.62),dots_=.6 if z<2.4 else 0)
    return F
def s1(t):
    F=clones(t)
    if t<29.60:line(F,t,((28.30,'*'),(28.62,'*'),(28.98,'*'),(29.20,'*',HOT)),900,945,215,WHT,wid=1450,out=BLK)
    else:line(F,t,((29.60,'*'),(29.80,'*'),(29.96,'*',HOT)),900,945,215,WHT,wid=1450,out=BLK)
    return F
def s2(t):
    g,_=photo('hands');u=eo(30.06,30.50,t);k=ei(30.60,30.98,t);s=mix(1.25,.92,u)*(1+9*k);px,py=1160,1592;x=mix(700,960,k);y=mix(1010,540,k);px0,py0=mix(1450,px,.0),1150
    ox,oy=mix(1500,px,ss(0,.6,k)),mix(1010,py,ss(0,.6,k));cx,cy=mix(690,960,ss(0,.6,k)),mix(570,540,ss(0,.6,k));m=A((s,0,cx-s*ox),(0,s,cy-s*oy));v=cv2.warpAffine(g,m,(W,H),flags=1,borderMode=cv2.BORDER_CONSTANT,borderValue=.02);F=tone(v,.5)[...,None]*A(.97,.99,1.)
    for i,(a,b,ti) in enumerate(((1090,1345,30.30),(1150,1115,30.38),(1625,1500,30.46),(1160,1592,30.56))):
        if t>ti:
            e=math.exp(-(t-ti)*5) if i<3 else .55+1.6*k;F+=star4(s*a+m[0,2],s*b+m[1,2],(230 if i<3 else 330)*(1+k*4),e)[...,None]
    if t<30.80:line(F,t,((30.42,'*'),),1370,300,130,WHT)
    line(F,t,((30.56,'*'),),1370,510,300*(1+2.2*k),RED,wid=(960*(1+2.2*k)))
    return F
def s3(t):
    n=min(171,fi(t));z=1.04+.03*hit(t,KICK);x,y=shake(t,1.4)
    F=tri(tone(fit(fire(f_(n)),960+x,540+y,z,960,mix(740,640,ss(31.6,32.7,t))),1.,9.))
    if t<32.88:
        F*=(1-.45*np.exp(-((Y_-250)/260)**2))[...,None]
        line(F,t,((30.90,'*'),(31.26,'*',HOT)),960,150,220,WHT,wid=1500,out=BLK)
        line(F,t,((31.64,'*'),(31.76,'*'),(31.90,'*',HOT)),960,390,250,WHT,wid=1720,out=BLK)
        if t>32.24:line(F,t,((32.26,'*'),(32.38,'*'),(32.52,'*',HOT)),960,900,240,WHT,wid=1600,out=BLK)
    else:
        line(F,t,((32.76,'*'),(33.12,'*')),960,900,170,WHT,wid=1500,out=BLK) if t<33.28 else line(F,t,((33.28,'*'),(33.42,'*',HOT)),960,900,250,WHT,wid=1500,out=BLK)
    return F
VP=(950,462)
def wallq(side,u0,u1,v0,v1):
    "part of a side wall in the 1920 x 1440 picture: u from the lens to the back, v from the top down"
    def P(u,v):
        d=1/(1+u*1.55);xb=(755-VP[0]) if side<0 else (1146-VP[0]);k=2.55*d;return VP[0]+xb*k*1.92,VP[1]+(mix(-222,223,v))*k*1.92
    a=[P(u0,v0),P(u1,v0),P(u1,v1),P(u0,v1)];return a if side<0 else [a[1],a[0],a[3],a[2]]
def onwall(F,al,txt,side,q,col,m,fn='r',op=1.):
    a=T(' '.join(tc(x) for x in txt.split()),fn,300,1)[0][20:-20,18:-18];Q=[(m[0,0]*x+m[0,1]*y+m[0,2],m[1,0]*x+m[1,1]*y+m[1,2]) for x,y in q];k=persp(a,Q)*al*op;F*=1-k[...,None];F+=k[...,None]*col
def s4(t):
    n=min(223,max(172,fi(t)));g,al=room(f_(n));z=1.05+.03*hit(t,KICK)+.05*ss(34,36,t);x,y=shake(t,1.);cy=mix(560,600,ss(34,35.8,t));m=A((z,0,960+x-z*960),(0,z,540+y-z*cy));F=cv2.warpAffine(g,m,(W,H),flags=2,borderMode=1);a=1-cv2.warpAffine(al,m,(W,H),borderMode=1)
    a=G(a,1.)
    E=((34.10,'*',-1,(.02,.32,.30,.74)),(34.18,'*',-1,(.36,1.35,.28,.74)),(34.50,'*',1,(.36,1.35,.18,.50)),(34.92,'*',1,(.13,1.35,.54,.88)))
    for ti,w_,sd,q in E:
        if t>=ti and t<35.94:
            p=math.exp(-(t-ti)*16)*.12;onwall(F,a,w_,sd,wallq(sd,max(0,q[0]-p),q[1]+p,q[2]-p,q[3]+p),WHT if w_ not in('*',) else BLK,m)
    if t>35.34:line(F,t,((35.36,'*'),(35.52,'*'),(35.70,'*',RED),(35.86,'*')),960,950,190,WHT,wid=1600,out=BLK)
    return F
def board(F,y0,t,col=BLK,op=1.):
    "chess board running to the horizon"
    m=Y_>y0;z=1/np.maximum(Y_-y0,1.);u=(X_-960)*z*2.3;v=600*z*2.3+0;c=cn(np.sin(u*np.pi)*np.sin(v*np.pi)*(18/(1+z*300)),-.5,.5)+.5;f=cn((Y_-y0)/60,0,1);a=(m*c*f*op*.92)[...,None];F*=1-a;F+=a*col
def s5(t):
    F=pap(WHT);k=hit(t);sun(F,960,430,372*(1+.03*k));board(F,820,t)
    g,a=king();s=.92;u=t-37.56;d=ss(37.86,38.10,t)
    if d>0:F=F*(1-d)+BLK*.5*d
    if u<0:
        j=ss(37.0,37.56,t)*math.sin(t*140)*5;sh=G4(cv2.warpAffine(a,mat(975,1020,s*1.1,.12,0,a.shape[1],a.shape[0]),(W,H)),14);F*=(1-.55*sh)[...,None];paste(F,(g*.95)[...,None]*A(.97,.98,1.),a,mat(960+j,520,s,s,j*.002,a.shape[1],a.shape[0]))
    elif u<1.4:
        m=mat(960,520,s,s,0,a.shape[1],a.shape[0]);uu=u if u<.13 else .13+(u-.13)*.62;shatter(F,(g[...,None]*A(.97,.98,1.)*(1+d*.7)).astype(f32),a,uu,m,n=40,seed=7,cy=.42,spd=850,grav=1500);
        if u<.12:F=flashw(F,.75*(1-u/.12))
    if u<0:
        r=np.random.default_rng(21)
        for ti in(36.50,36.82,37.14,37.30,37.46):
            x,y=960+r.normal()*70,330+r.uniform(0,420)
            for k_ in range(4):
                p=[(x,y)];an=r.uniform(0,6.28);n_=9
                for m_ in range(n_):an+=r.normal()*.55;L_=r.uniform(16,34);p.append((p[-1][0]+math.cos(an)*L_*.75,p[-1][1]+math.sin(an)*L_))
                e=eo(ti,ti+.12,t)
                if e>.05:
                    am=np.zeros((H,W),f32);cv2.polylines(am,[np.int32(np.array(p[:2+int(e*(n_-1))])*16)],False,1.,4,cv2.LINE_AA,4);am*=cv2.warpAffine(a,mat(960,520,s,s,0,a.shape[1],a.shape[0]),(W,H));F=F*(1-am[...,None])+am[...,None]*WHT
        F=cam(F,1+.16*ss(36.2,37.56,t)+.02*hit(t,KICK),*shake(t,.8),oy=130)
    elif u<.4:F=cam(F,1.16-.16*eo(0,.35,u),*[v*math.exp(-u*9) for v in(16*math.sin(t*120),14*math.cos(t*97))],oy=130)
    if t<37.0:line(F,t,((35.98,'*'),(36.10,'*'),(36.30,'*'),(36.50,'*',RED),(36.72,'UP')),960,945,200,WHT,wid=1700,out=BLK)
    elif t<37.84:
        line(F,t,((37.02,'*'),(37.22,'*')),420,520,230,BLK,wid=640,out=WHT);line(F,t,((37.38,'*'),),1420,300,200,BLK,out=WHT);line(F,t,((37.56,'*'),),1470,520,270,BLK,wid=760,out=WHT)
    else:
        line(F,t,((37.84,'*'),(38.20,'*')),960,300,180,WHT);line(F,t,((38.32,'*'),),960,600,400*(1+.06*(t-38.3)),RED,wid=1650)
    return F
def dis(n):
    "how far the dissolve is: his jacket is black"
    x=raw(n)[1000:1300,820:1080].astype(f32)/255;return cl(1-float(np.percentile(x.mean(2),8))/.965,.12,1.)
@lru_cache(None)
def disk(n):return dis(n)
def s6(t):
    F=pap(RED,k=1.6);n=min(60,18+int((t-38.9)*FPS));g,a=ink(f'g{n:04d}');x,y=shake(t,1.);z=.80+.02*hit(t,KICK);gz=1+16*ei(40.52,40.92,t);q=ss(40.42,40.90,t)
    if t>40.02:p=1+.4*math.exp(-(t-40.02)*14);gc=mix(1330,960,ss(40.46,40.74,t));put(F,'G',gc-10*(gz-1),mix(420,540,ss(40.46,40.74,t))+34*(gz-1),900*p*gz,BLK)
    man(F,g,a,mix(960,690,ss(39.70,40.05,t))+x,1100+y+1100*ei(40.40,40.74,t),z,np.interp(n,[18,25,40,58],[1000,1010,790,950]),1440,op=ss(38.98,39.14,t))
    if t<39.52:line(F,t,((38.90,'*'),(39.18,'*',HOT)),960,930,260,WHT,wid=1200,out=BLK)
    elif t<40.12:line(F,t,((39.54,'*'),(39.78,'*',HOT),(39.98,'*')),960,940,220,WHT,wid=1650,out=BLK)
    elif t<40.75:line(F,t,((40.14,'*'),(40.30,'*'),(40.46,'*',HOT)),960,940,220*(1+.5*q),WHT,wid=1500,out=BLK)
    return F
@lru_cache(None)
def asphalt():
    r=np.random.default_rng(6);n=r.normal(size=(1400,1000)).astype(f32);n=n*.6+cv2.resize(r.normal(size=(350,250)).astype(f32),(1000,1400))*.6+cv2.resize(r.normal(size=(20,14)).astype(f32),(1000,1400),interpolation=2)*.6;return cn(.10+.030*n,0,1)
def road(F,t,v=2.6):
    "a street that runs at us; the last word is painted on it"
    hy=400.;z=560/np.maximum(Y_-hy,1.);xw=(X_-960)*z/560;zw=z*1.6+t*v;m=(Y_>hy+1)
    tx=cv2.remap(asphalt(),((xw*230)%998).astype(f32),((zw*300)%1398).astype(f32),1);c=tx*cn((Y_-hy)/160,.15,1)
    da=((zw*.5)%1<.52)&(np.abs(xw)<.045);ed=np.abs(np.abs(xw)-1.55)<.04;c=np.where(da|ed,.78*cn((Y_-hy)/220,.1,1)+tx,c);side=np.abs(xw)>1.9;c=np.where(side,.05+tx*.5,c);F[m]=(c[...,None]*A(.98,.99,1.))[m];return hy
def s7(t):
    F=full(BLK*.7);u=ss(40.85,42.8,t);F+=(cn(1-(400-Y_)/420,0,1)**2*(Y_<402)*.55)[...,None]*RED
    a,l=city();stamp(F,a,mat(960,300,1.05,1.0,0,a.shape[1],a.shape[0]),BLK*.35);stamp(F,l,mat(960,300,1.05,1.0,0,l.shape[1],l.shape[0]),WHT*.8,.8)
    hy=road(F,t);g,al=king('queen');z=1.;T_=41.34
    if t<T_+.35:
        k=max(0,t-T_);y=700-2600*k*k*3.2-900*k;s=.62;b=1+k*3
        if k==0:sh=G4(cv2.warpAffine(al,mat(1000,1000,s*1.1,.09,0,al.shape[1],al.shape[0]),(W,H)),12);F*=(1-.6*sh)[...,None]
        for j in range(5 if k>0 else 1):paste(F,(cn(g*1.6+.02,0,1))[...,None]*WHT,al,mat(960,y+j*90*min(1,k*8)-0,s,s*(1+k*1.2),0,al.shape[1],al.shape[0]),1. if j==0 else .16)
    if T_<t<T_+.6:
        k=t-T_
        for i in range(26):
            r=np.random.default_rng(i);x=960+r.normal()*150;yy=1000-r.uniform(300,1500)*k*3;cv2.line(F,(int(x),int(yy)),(int(x),int(yy+r.uniform(60,260)*(1-k/.6))),tuple(float(v) for v in WHT*(1-k/.6)),2,cv2.LINE_AA)
    if t<41.86:line(F,t,((40.98,'*'),(41.18,'*'),(41.32,'*',RED)),960,150,220,WHT,wid=1500,out=BLK)
    else:line(F,t,((41.52-.0,'*'),(41.72,'*'),(41.92,'*',RED)),960,150,220,WHT,wid=1500,out=BLK)
    if 41.50<=t<41.86:line(F,t,((41.52,'*'),(41.72,'*')),960,860,200,WHT,wid=1000,out=BLK)
    for ti,w_,z0,z1 in((42.20,'*',2.45,3.35),(42.56,'*',1.12,2.25)):
        if t>ti:
            P=lambda x,z:(960+x*560/z,hy+560/z);p=.0+.25*math.exp(-(t-ti)*14);d=(t-ti)*.35;a=T(' '.join(tc(x) for x in w_.split()),'r',300,1)[0][20:-20,18:-18];Q=[P(-1.35,z1+p-d),P(1.35,z1+p-d),P(1.35,z0-p*.3-d),P(-1.35,z0-p*.3-d)];k=(persp(a,Q)*(Y_>hy+20))[...,None];F=F*(1-k)+k*(WHT if w_!='*' else RED*1.05)
    return F
@lru_cache(None)
def peace():
    n=1500;im=Image.new('L',(n,n));d=ImageDraw.Draw(im);c=n/2;R=620;d.ellipse([c-R,c-R,c+R,c+R],outline=255,width=104);w=100
    d.line([(c,c-R+20),(c,c+R-20)],fill=255,width=w)
    for s in(-1,1):d.line([(c,c),(c+s*R*.70,c+R*.70)],fill=255,width=w)
    a=np.asarray(im).astype(f32)/255;r=np.random.default_rng(2);a=G(a,7);nz=cv2.resize(r.normal(size=(180,180)).astype(f32),(n,n),interpolation=2);e=cn((a+.10*nz-.42)/.2,0,1);sp=(r.random((n,n))<.012*G(a,46)*3).astype(f32);sp=cv2.dilate(sp,np.ones((3,3)));e=np.maximum(e,G(sp,1.));
    for i in range(16):
        x=int(c+r.uniform(-R,R));y0=int(c+math.sqrt(max(0,R*R-(x-c)**2))) if i%2 else int(c+r.uniform(0,.6)*R)
        if a[min(n-1,y0),x]>.3 or i%2:L=r.uniform(50,190);cv2.line(e,(x,y0-10),(x,int(min(n-1,y0+L))),1.,int(r.uniform(7,13)),cv2.LINE_AA)
    return e*grit()[:1400,:1500].repeat(2,0)[:n,:n] if 0 else e
def s8(t):
    n=min(415,max(390,fi(t)));z=1.02+.03*hit(t,KICK)+.10*ss(42.9,44,t);x,y=shake(t,1.2);F=tone(fit(star(f_(n)),960+x,560+y,z,960,700),.6)[...,None]*A(.98,.99,1.);p=peace()
    if t>43.46:
        s=.66*(1+.5*math.exp(-(t-43.46)*15));stamp(F,p,mat(960,540,s,s,-.06,1500,1500),RED,.94)
    line(F,t,((42.90,'*'),(43.18,'*',RED)),960 if t<43.46 else 330,900 if t<43.46 else 200,230,WHT,wid=1200 if t<43.46 else 520,out=BLK)
    line(F,t,((43.46,'*'),),960,905,300,WHT,out=BLK);return F
def ecg(x):
    x=x%1.;return 1.9*np.exp(-((x-.42)/.012)**2)-.55*np.exp(-((x-.455)/.014)**2)-.3*np.exp(-((x-.39)/.012)**2)+.22*np.exp(-((x-.62)/.04)**2)+.12*np.exp(-((x-.25)/.03)**2)
def s9(t):
    F=pap(RED,k=1.6);x,y=shake(t,1.);n=min(446,max(416,fi(t)));u=cl((t-44.0)/1.35)
    xs=np.arange(0,int(W*eo(43.9,45.2,t)),3);ys=640-ecg(xs/960+.02)*230;pts=np.stack([xs,ys],1)
    if len(xs)>3:
        for w_,c in((26,RED*.55),(11,WHT)):cv2.polylines(F,[np.int32(pts*16)],False,tuple(float(v) for v in c),w_,cv2.LINE_AA,4)
        cv2.circle(F,(int(pts[-1][0]),int(pts[-1][1])),17,tuple(float(v) for v in WHT),-1,cv2.LINE_AA)
    g,a=ink(f_(n));h_=np.interp(n,[420,430,440,446],[1.0,1.0,1.2,1.4]);man(F,g,a,960+x,1050+y,.93*h_,np.interp(n,[420,430,440],[1005,975,1010]),1262 if n<436 else np.interp(n,[436,446],[1240,1180]),op=1-ss(45.02,45.22,t))
    if t<45.16:
        line(F,t,((43.96,'*'),(44.24,'*'),(44.36,'*')),430,190,190,WHT,wid=740,out=BLK);line(F,t,((44.52,'*',BLK),),1500,190,230,WHT,wid=700);line(F,t,((44.80,'*'),(45.00,'*')),430,930,170,WHT,wid=700,out=BLK)
    line(F,t,((45.18,'*'),(45.34,'*'),(45.50,'*',BLK)),960,300,330,WHT,wid=1500);return F
SKY=((-0,1),)
def s10(t):
    d=ss(46.95,47.35,t);u=ss(45.5,47.7,t);F=pap(WHT)*(1-d)+d*A(.055,.025,.20);sy=mix(470,600,u);sun(F,960,sy,430*(1+.03*hit(t))*(1-.0*d));c=BLK*(1-.6*d)
    e=eb(45.62,46.25,t);palms(F,t,((190,980,1130,3),(1730,1060,1140,8)),c,e);palms(F,t,((470,620,1080,14),(1480,560,1080,21)),mix(1,1,0)*(c*(1-.3)+.3*mix(WHT,c,.6)),eb(45.75,46.4,t))
    a,l=city();stamp(F,a,mat(960,965,1.0,.85,0,a.shape[1],a.shape[0]),c*.9);stamp(F,l,mat(960,965,1.,.85,0,l.shape[1],l.shape[0]),WHT,.9*d);F[1050:]=F[1050:]*0+c
    n=min(500,max(452,fi(t)));k=1.
    if n<458:k=max(disk(f_(n)),.2)
    g,al=ink(f_(n),k);x,y=shake(t,1.);man(F,g,al,960+x,1100+y,.86,1000 if n<479 else 960,1440,op=ss(45.55,45.68,t)*(1-ss(47.52,47.66,t)))
    if t<46.36:line(F,t,((45.78,'*'),(46.10,'*'),(46.26,'*')),960,120,170,BLK,wid=1300,out=WHT)
    elif t<47.16:line(F,t,((46.38,'*'),(46.62,'*')),900,905,300,BLK,wid=1480,out=WHT)
    else:line(F,t,((47.0,'RIDE'),(47.28,'*',HOT)),900,910,240,WHT,wid=1450,out=BLK)
    return F
@lru_cache(None)
def deck():
    x=cv2.imread('st/vinyl8.png').astype(f32)/255;g=x.mean(2);y,xx=np.mgrid[0:g.shape[0],0:g.shape[1]].astype(f32);r=np.hypot(xx-DX,y-DY);th=np.arctan2(y-DY,xx-DX)
    rng=np.random.default_rng(1);gr=cv2.resize(rng.normal(size=(1,240)).astype(f32),(800,1),interpolation=1)[0];gv=gr[np.clip(r,0,799).astype(int)]*cn((700-r)/30,0,1)*cn((r-240)/20,0,1)
    return cn(g*.95+gv*.022,0,1).astype(f32),r,th
DX,DY,DR,LR=746.,731.,712.,226.
def s11(t):
    g,r,th=deck();w=(t-47.7)*3.49;e=ei(47.62,47.95,t);z=mix(1.75,1.22,eo(47.70,48.3,t))+.10*(t-48.2)*(t>48.2);cx,cy=mix(960,1240,eo(47.8,48.35,t)),mix(540,560,eo(47.8,48.35,t));x,y=shake(t,1.)
    m=A((z,0,cx+x-z*DX),(0,z,cy+y-z*DY));q=np.cos(th-w)*.5+np.cos(2*(th-w)+1)*.5;c=g+(r<DR)*(r>LR)*(.035*cn(q,0,1)+.02*cn(np.cos(3*(th-w)),0,1)**8)
    F=cv2.warpAffine(c.astype(f32),m,(W,H),flags=1,borderMode=1)[...,None]*A(.98,.99,1.);R=np.hypot(X_-cx-x,Y_-cy-y)
    # label
    n=max(540,min(583,fi(t)));v=fire(f_(n));ls=LR*z;s=ls*2.3/1440;L=tri(tone(fit(v,cx+x,cy+y+20,s,960,760),.8))
    if t<49.0:k=1-ss(48.55,48.95,t);L=L*(1-k)+k*RED*(1+.10*np.cos(np.arctan2(Y_-cy-y,X_-cx-x)-w))[...,None]
    a=cn(ls-R+.5,0,1)
    ar=cv2.warpAffine(((g>.30)&(r<LR+20)&(r>LR*.0)&(np.hypot(np.mgrid[0:1477,0:1920][1]-DX,np.mgrid[0:1477,0:1920][0]-DY)<1)).astype(f32),m,(W,H)) if 0 else 0
    a=a[...,None];F=F*(1-a)+L*a;ring=np.exp(-((R-ls+7)/2.2)**2)[...,None];F+=ring*(WHT-F)*.8
    if t<49.0:
        tq=T('godrap.tv','r',300,0)[0];zz=ls*1.36/tq.shape[1];op=1-ss(48.5,48.85,t)
        stamp(F,tq,mat(cx+x+math.sin(w)*ls*.50,cy+y-math.cos(w)*ls*.50,zz,zz,w,tq.shape[1],tq.shape[0]),BLK,op);b2=T('2Pac','r',300,0)[0];z2=ls*.72/b2.shape[1];stamp(F,b2,mat(cx+x-math.sin(w)*ls*.48,cy+y+math.cos(w)*ls*.48,z2,z2,w,b2.shape[1],b2.shape[0]),WHT,op)
    if t<48.9:disc(F,cx+x,cy+y,13*z,BLK)
    F*=(1-.72*cn((760-X_)/500,0,1)*ss(47.9,48.3,t))[...,None]
    line(F,t,((47.76,'*'),(48.40,'*')),420,230,250,WHT,wid=700);line(F,t,((49.40,'*',RED),),420,470,300,WHT,wid=740,out=BLK);line(F,t,((49.86,'*'),(50.04,'*')),420,720,250,WHT,wid=700)
    line(F,t,((50.38,'*'),(50.64,'*',RED)),420,930,200,WHT,wid=720,out=None);return F
x_curve=lambda g:cn(g*1.05-.02,0,1)
def s12(t):
    n=min(626,max(588,fi(t)));z=1.05+.05*ss(50.9,52.6,t);x,y=shake(t,1.);X=raw(f_(n)).astype(f32)/255;w=X.min(2);g=X@A(.10,.35,.55);g=cn((g-.03)/.88,0,1)**.85
    yy=np.mgrid[0:1440,0:1920][0].astype(f32);g=x_curve(g);c=(g[...,None]*WHT*1.02).astype(f32);c[:12]=c[12:13];c[:,:26]=c[:,26:27];c[:,-22:]=c[:,-23:-22]
    # words on the screen
    scr=np.zeros((560,1150),f32)
    def tx(s,cx,cy,sz,op=1.):a_=T(' '.join(tc(x) for x in s.split()))[0];k=sz*1.1/300;scr[:]=np.maximum(scr,cv2.warpAffine(a_,mat(cx,cy,k,k,0,a_.shape[1],a_.shape[0]).astype(f32),(1150,560)))
    if t<51.72:
        if t>50.90:tx('*',575,150,250)
        if t>51.28:tx('*',575,410,250)
    else:
        if t>51.72:tx('*',575,150,215)
        if t>52.08:tx('*',575,400,290)
    yy=np.mgrid[0:1440,0:1920][0].astype(f32);q=[(325,62),(1572,62),(1487,532),(470,532)];M=cv2.getPerspectiveTransform(A((0,0),(1150,0),(1150,560),(0,560)),A(*q));k=cv2.warpPerspective(scr,M,(1920,1440));pn=np.zeros((1440,1920),np.uint8);cv2.fillConvexPoly(pn,np.int32(q),255);pn=(pn/255.).astype(f32)*np.maximum(cn((.55-w)*20,0,1),(yy<470))
    p=pn[...,None];c=c*(1-p)+p*RED*(.80+.35*g[...,None]*0+.10*np.sin(yy*.05-t*30)[...,None])*(1+.25*hit(t));k=(k*np.maximum(pn,0))[...,None];c=c*(1-k)+k*WHT*(1.0-.10*(yy%8<3))[...,None]
    m=A((z,0,960+x-z*960),(0,z,mix(500,540,ss(51,52.6,t))+y-z*mix(545,600,ss(51,52.6,t))));F=cv2.warpAffine(c.astype(f32),m,(W,H),flags=2,borderMode=1);return F*(1+(paper()[80:80+H,100:100+W]-1)*.8)[...,None]
@lru_cache(None)
def poster(k):
    g=photo(k)[0];g=g[60:1400,60:1010] if k=='hood' else g[10:1560,640:1740];g=cv2.resize(g,(500,705),interpolation=3);g=cn(g+(np.tile(dots()[:705,:500],(1,1))-.5)*.16*cn(1-np.abs(g-.42)/.4,0,1),0,1);P=np.ones((729,524,3),f32)*WHT*1.04;P[12:-12,12:-12]=g[...,None]*A(.97,.99,1.);return P.astype(f32)
def s13(t):
    g,a=photo('pacB');h,w=g.shape;q=h/1200.;F=full(BLK*.8);k=0.
    for ti,o in((52.60,46),(53.12,74),(53.52,130),(53.96,170),(54.36,205),(54.60,240),(54.88,275),(55.06,305),(55.20,335)):
        if t>=ti:k=mix(k,o,1-math.exp(-(t-ti)*18))
    s=mix(2.15,1.90,ss(53.5,55.4,t))/q*1.0;ex,ey=402*q,636*q;O=eo(55.40,55.62,t);s=mix(s,1.16/q,O);cx,cy=960,mix(540,478,O);x,y=shake(t,1.3)
    if t<55.40:
        m=A((s,0,cx+x-s*ex),(0,s,cy+y-s*ey));v=cv2.warpAffine(np.dstack([g*a,a]),m,(W,H),flags=1);I=tone(v[...,0],.8)[...,None]*A(.98,.99,1)+(1-v[...,1:])*RED;sl=cn((k-np.abs(Y_-540-.05*(X_-960)))/1.5,0,1)[...,None];F=F*(1-sl)+I*sl
        b=np.exp(-((np.abs(Y_-540-.05*(X_-960))-k)/3)**2)[...,None]*(k>5);F=F*(1-b)+b*WHT
        if t<53.90:line(F,t,((52.76,'*'),(53.12,'*'),(53.52,'*',RED)),960,190,250,WHT,wid=1500)
        else:
            line(F,t,((53.96,'*'),(54.36,'*'),(54.58,'*',RED)),960,mix(150,95,ss(54.85,55.05,t)),mix(215,150,ss(54.9,55.1,t)),WHT,wid=1600);line(F,t,((54.86,'*'),(55.06,'*'),(55.20,'*')),960,985,150,WHT,wid=1500)
    else:
        F=pap(WHT);dt=t-55.42;
        for ti,k_,px,an in((55.74,'hood',262,-.05),(56.04,'hands',1658,.045)):
            if t>=ti:
                P,z=poster(k_),(1+.5*math.exp(-(t-ti)*15))*(1+.03*(t-ti));al=np.ones(P.shape[:2],f32);sh=warp(G(np.pad(al,60),16),mat(px+14,520+20,z,z,an,P.shape[1]+120,P.shape[0]+120));F[sh[1]]*=(1-.45*sh[0])[...,None];paste(F,P,al,mat(px,520,z,z,an,P.shape[1],P.shape[0]))
        s*=1+.05*dt;l_,r_=cx+x-ex*s+3,cx+x+(w-ex)*s-3;tp=46.;b=12;F[int(tp-b):,int(l_-b):int(r_+b)]*=0;F[int(tp-b):,int(l_-b):int(r_+b)]+=WHT;F[int(tp):,int(l_):int(r_)]*=0;F[int(tp):,int(l_):int(r_)]+=RED;man_photo(F,g,a,cx+x,cy+y,s,ex,ey)
        line(F,t,((55.42,'*'),),960,920,270,RED,out=WHT);F=flashw(F,.8*math.exp(-dt*14))
    return F
def man_photo(F,g,a,cx,cy,s,ox,oy,op=1.):
    m=np.array([[s,0,cx-s*ox],[0,s,cy-s*oy]]);r=warp(np.dstack([g*a,a]),m)
    if r is None:return
    q,z=r;al=q[...,1:]*op;v=q[...,:1]*op;d=dots()[z][...,None];v=v+al*(d-.5)*.16*cn(1-np.abs(v-.42)/.4,0,1);F[z]=F[z]*(1-al)+v*A(.97,.99,1.)
def s14(t):
    F=full(A(.05,.03,.05));q=t-56.30;w=2*math.pi*q/(BT*2);a,l=city()
    for s_,px,c in((1,300,RED*1.0),(-1,1620,WHT*.75)):
        an=np.arctan2(Y_-1010,X_-px);an0=w*s_+(0 if s_>0 else math.pi)
        for o in(0,math.pi):
            d=np.angle(np.exp(1j*(an-an0-o))).astype(f32) if 0 else ((an-an0-o+math.pi)%(2*math.pi)-math.pi);R=np.hypot(X_-px,Y_-1010);F+=(np.exp(-(d/.20)**2)*np.exp(-R/1500)*.95)[...,None]*c
        gl=np.exp(-np.hypot(X_-px,(Y_-1000)*1.4)/150)*(0.6+.4*math.cos(w*2*s_));F+=gl[...,None]*c*1.3
    stamp(F,a,mat(960,900,1.0,1.75,0,a.shape[1],a.shape[0]),BLK*.5);stamp(F,l,mat(960,900,1.,1.75,0,l.shape[1],l.shape[0]),WHT,.55);F[1078:]=BLK
    u=ss(56.6,57.86,t)
    if t>56.45:
        sx=960+math.sin((t-56.45)*4.0)*330*(1-ss(57.4,57.88,t));sy=470+math.cos((t-56.45)*3.1)*120+40*(1-ss(57.4,57.88,t));R=mix(225,250,u)+ (330)*eo(57.88,58.06,t);x,y=shake(t,1.3)
        g,al=photo('pacW');h_,w_=g.shape;s=1.0*1.06*1200/h_*.95;m=A((s,0,960-s*w_*.60),(0,s,560-s*h_*.42));v=cv2.warpAffine(np.dstack([g*al,al]),m,(W,H),flags=1);I=pap(WHT*.98)*(1-v[...,1:])+tone(v[...,0],.8)[...,None]*A(.98,.99,1)
        # the beam from above
        bx=mix(960,sx,.0);d=np.abs((X_-bx)-(sx-bx)*(Y_+60)/(sy+60));wd=R*(Y_+60)/(sy+60);b=cn(1-(d/np.maximum(wd,1))**3,0,1)*(Y_<sy)*.30;F=F*(1-b[...,None])+b[...,None]*WHT
        e=cn((R-np.hypot(X_-sx-x,Y_-sy-y))/3+.5,0,1)[...,None];F=F*(1-e)+I*e
    if t<57.9:line(F,t,((56.80-.0,'*'),(57.10,'*'),(57.32,'*',RED)),960,930,230,WHT,wid=1400,out=BLK) if t<57.56 else line(F,t,((57.56-.0,'*'),(57.70-.04,'*'),(57.72+.04,'*')),960,930,200,WHT,wid=1500,out=BLK)
    else:line(F,t,((57.90,'*'),),960,925,380,RED,out=WHT)
    return F
HOL=((58.98,560,330,1.),(59.29,1395,300,.8),(59.60,1240,800,1.1),(59.92,690,770,.9))
@lru_cache(None)
def hole(i):
    r=np.random.default_rng(40+i);n=420;y,x=np.mgrid[0:n,0:n].astype(f32);x-=n/2;y-=n/2;th=np.arctan2(y,x);R=np.hypot(x,y);q=r.uniform(.72,1.35,28);k=np.interp(th,np.linspace(-np.pi,np.pi,29),np.r_[q,q[0]]).astype(f32);h=cn((38*k-R)/1.6+.5,0,1);t_=cn((62*k**1.6+6*np.sin(th*9)-R)/2+.5,0,1);c=np.zeros((n,n),f32)
    for j in range(9):
        a=r.uniform(0,2*np.pi);L=r.uniform(80,195);p=[(n/2+math.cos(a+r.normal()*.10*u)*L*u,n/2+math.sin(a+r.normal()*.10*u)*L*u) for u in np.linspace(.2,1,6)];cv2.polylines(c,[np.int32(np.array(p)*16)],False,1.,2,cv2.LINE_AA,4)
    return h,t_,c
sh_=lambda n,L:float(np.interp(n,[102,112,125,140],L))
standx=lambda n:sh_(n,[1055,990,1004,1010]);standy=lambda n:sh_(n,[1262,1225,1195,1162])
def stand(n,h):g,a=ink(f'e{n:04d}',1.,900);return g,a,h/sh_(n,[972,832,738,644])
def s15(t):
    F=pap(WHT);k=hit(t);R=np.hypot(X_-960,Y_-540);z=1+.02*k
    for r,c in((520,BLK),(438,WHT),(356,RED),(274,WHT),(192,RED),(110,BLK),(40,WHT)):a=cn(r*z-R+.5,0,1)[...,None];F=F*(1-a)+a*c
    F*=(.97+.06*(paper()[80:80+H,100:100+W]-1)*6)[...,None].clip(.7,1.2)
    if t>60.26:
        n=min(140,104+int((t-60.26)*FPS));g,a,s_=stand(n,940);man(F,g,a,960,1040+1150*(1-eb(60.26,60.56,t)),s_,standx(n),standy(n))
    for i,(ti,x,y,s) in enumerate(HOL):
        if t>=ti-.02:
            h,w_,c=hole(i);p=eo(ti-.03,ti+.06,t);m=mat(x,y,s*p+.01,s*p+.01,i*1.3,420,420);stamp(F,c,m,BLK*1.5,.55);stamp(F,w_,m,WHT*1.03);stamp(F,h,m,BLK*.3)
            if t-ti<.09:F+=star4(x,y,340,1.3*(1-(t-ti)/.09))[...,None]
    q=max([math.exp(-(t-h_[0])*13) for h_ in HOL if t>=h_[0]-.01] or [0]);F=cam(F,1.02+.055*(t-58.5)*(1-ss(60.2,60.5,t))+.05*ss(60.2,60.5,t)+.05*q,14*q*math.sin(t*130),12*q*math.cos(t*110),ang=.022*math.sin((t-58.5)*2.1)+.012*q)
    if t<59.86:line(F,t,((58.56,'*'),(58.96,'*',RED),(59.66,'*')),960,945,250,WHT,wid=1500,out=BLK)
    elif t<60.50:line(F,t,((59.88,'*'),(60.06,'*'),(60.24,'*',HOT)),960,945,230,WHT,wid=1500,out=BLK)
    else:line(F,t,((60.50,'*'),(60.86,'*',HOT)),960,945,240,WHT,wid=1600,out=BLK)
    return F
def s16(t):
    q=t-61.02;n=min(745,700+int(q*FPS*.98));g,al=room(f'e{n:04d}');z=1.02+.05*ss(61,63,t)+.02*hit(t,KICK);x,y=shake(t,1.6);m=A((z,0,960+x-z*960),(0,z,540+y-z*505));F=cv2.warpAffine(g,m,(W,H),flags=2,borderMode=1);a=1-cv2.warpAffine(al,m,(W,H),borderMode=1);a=G(a,1.)
    d=ss(61.6,62.9,t);F*=(1-a*.62*d)[...,None]
    for ti in(62.18,62.80):
        if t>ti:F=F*(1+1.0*math.exp(-(t-ti)*9))
    if t<62.12:line(F,t,((61.12,'*'),(61.32,'*'),(61.50,'*'),(61.70,'*'),(61.80,'*',RED)),960,950,190,WHT,wid=1700,out=BLK)
    else:
        line(F,t,((62.02,'*'),(62.18,'*',RED),(62.42,'*'),(62.60,'*')),960,950 if t<62.76 else 775,200 if t<62.76 else 130,WHT,wid=1500,out=BLK)
        line(F,t,((62.76,'*'),),960,960,250,WHT,wid=1500,out=RED*.6)
    return F
TITLE=((63.72,'HIT'),(63.93,"'EM"),(64.10,'UP'))
def title(F,t):line(F,t,TITLE,960,640,540,BLK,wid=1740,pop=.8,ang=-.035,side=RED,dep=16,out=WHT)
def tcam(t):return 1+.05*max(0,t-64.1)/1.33+.018*hit(t),(1.5*math.sin(t*31))*(t>64.15)
def s17(t):
    F=pap(WHT);k=hit(t);x,y=shake(t,1.4);sun(F,960,500,430*(1+.03*k));n=min(920,max(875,fi(t)))
    if t<65.0:g,a=ink(f_(n));man(F,g,a,960+x+1750*ei(64.42,64.95,t),1062+y,.87,np.interp(n,[875,890,900,910,920],[1000,1000,1010,1180,1500]),1395)
    if t<63.54:line(F,t,((63.10,'*'),),410,330,250,BLK,wid=640,out=WHT)
    elif t<63.72:line(F,t,((63.54,'*'),),1530,330,330,RED,out=WHT)
    if t>63.69:
        title(F,t);F=cam(F,*tcam(t),oy=600)
    for ti,_ in TITLE:
        if 0<=t-ti<.2:F=flashw(F,.45*math.exp(-(t-ti)*22))
    return F
@lru_cache(None)
def tlayer():
    F=np.zeros((H,W,3),f32);title(F,65.40);M=full(A(1,1,1));title(M,65.40);d=(M-F).max(2);return F,cn(1-d,0,1)
def logo(F,cx,cy,size,col,op,shade=None):
    a,b,c=width('godrap',size,'r'),size*.17,width('tv',size,'r');x=cx-(a+b*2+c)/2;put(F,'godrap',x+a/2,cy,size,col,'r',op=op);put(F,'.',x+a+b,cy,size,RED,'r',op=op);put(F,'tv',x+a+b*2+c/2,cy,size,col,'r',op=op)
def brand(F,col=WHT,op=.62):logo(F,1752,1034,46,col,op)
def s18(t):
    F=pap(WHT);e=ss(65.43,66.05,t);sun(F,960,mix(500,430,e),mix(430,335,e)*(1+.02*hit(t)*(1-ss(66.5,67.5,t))));i=cl((t-65.43)*FPS/2,0,36.5);n=104+int(i);hf=i-int(i)>.25
    u=t-65.43
    if u<.72:T_,al=tlayer();shatter(F,T_/np.maximum(al,.02)[...,None],al*(1-ss(.42,.72,u)),u,A((1.05,0,960-1.05*960),(0,1.05,600-1.05*600)),n=60,seed=11,cx=.5,cy=.59,spd=1000,grav=2600,conc=.30)
    g,a=ink(f'e{n:04d}'+('h' if hf else ''),1.,900);nn=n+.5*hf;man(F,g,a,960,846+(1-eo(65.43,65.9,t))*90,(690+14*(t-65.4))/sh_(nn,[972,832,738,644]),standx(nn),standy(nn),op=ss(65.43,65.55,t))
    if t>=66.03:
        k=eo(66.03,66.25,t);z=1+.5*math.exp(-max(0,t-66.05)*14);logo(F,960,966,126*z,BLK,k)
    F=flashw(F,.5*math.exp(-(t-65.43)*18))
    return F
# ================================================================ ways from one to the next
def cross(fa,fb,t,a,b):u=ss(a,b,t);return fa(t)*(1-u)+fb(t)*u
def spark(fa,fb,t,a,b):
    u=cl((t-a)/(b-a));F=fa(t);B=fb(t);r=1500*u**2.2;dx,dy=np.abs(X_-960),np.abs(Y_-540);k=cn((r-(np.sqrt(dx+1)+np.sqrt(dy+1))**2*.62)/30+.5,0,1)[...,None];F=F*(1-k)+B*k;e=np.exp(-((r-(np.sqrt(dx+1)+np.sqrt(dy+1))**2*.62)/60)**2)*(1-u);return F+e[...,None]*WHT*1.1+star4(960,540,900,1-u)[...,None]
def burn(fa,fb,t,a,b):
    "the flames eat the picture"
    u=cl((t-a)/(b-a));F=fa(t);v=G4(F.mean(2),12)*.8+.25*G4(np.abs(grain(3)),10)+(Y_/H)*.35;v=(v-v.min())/(v.max()-v.min());k=v-(1-u*1.25);m=cn(k/.03,0,1)[...,None];e=np.exp(-(k/.045)**2)[...,None];return F*(1-m)+fb(t)*m+e*A(.35,.65,1.1)*(1-u*.5)
def slash(fa,fb,t,a,b):
    "one cut, the halves slide apart"
    u=cl((t-a)/(b-a));F=fa(t);B=fb(t);n=A(.36,.93);d=(X_-960)*n[0]+(Y_-540)*n[1];s=1150*ei(a+.10,b,t)
    if u<.35:
        l=eo(a,a+.07,t);m=(np.exp(-(d/5)**2)*((X_-960)*.93-(Y_-540)*.36<mix(-1100,1100,l)))[...,None];return F*(1-m)+m*WHT*1.15
    O=B
    for sg in(1,-1):
        M=A((1,0,sg*s*n[0]*.55+sg*s*.8*.93),(0,1,sg*s*n[1]*.55-sg*s*.8*.36));P=cv2.warpAffine(F,M,(W,H));mk=cv2.warpAffine(cn(sg*d+.5,0,1).astype(f32),M,(W,H));sh=G4(cv2.warpAffine(mk,A((1,0,-sg*14),(0,1,18)),(W,H)),14);O=O*(1-.45*sh*(1-mk))[...,None];O=O*(1-mk[...,None])+P*mk[...,None]
    return O
def tear(fa,fb,t,a,b):
    "the dark is torn open like paper"
    u=ei(a,b,t)*.5+.5*cl((t-a)/(b-a))**2;r=np.random.default_rng(12);ys=np.arange(0,H+40,14);j=np.cumsum(r.normal(size=len(ys)))*9+r.normal(size=len(ys))*7;c=np.interp(Y_[:,0],ys,j)[:,None]+960+.12*(Y_-540);F=fa(t);O=fb(t)
    for sg in(1,-1):
        s=sg*1250*u;M=A((1,0,s),(0,1,0));e=(X_-c)*sg;mk=cv2.warpAffine(cn(e+.5,0,1).astype(f32),M,(W,H));if_=cv2.warpAffine(cn(e+16+6*np.sin(Y_*.09)+.5,0,1).astype(f32),M,(W,H));P=cv2.warpAffine(F,M,(W,H),borderMode=1);sh=G4(if_,16);O=O*(1-.4*sh*(1-if_))[...,None];O=O*(1-if_[...,None])+WHT*if_[...,None];O=O*(1-mk[...,None])+P*mk[...,None]
    return O
def whip(dx,dy):
    def f(fa,fb,t,a,b):
        u=ss(a,b,t);v=math.sin(math.pi*u);O=0;n=17
        A_=fa(t);B_=fb(t)
        for i in range(n):
            q=cl(u+(i/(n-1)-.5)*.16*v);P=np.zeros((H,W,3),f32)
            for I,o in((A_,q),(B_,q-1)):
                x,y=-o*dx*W,-o*dy*H;P+=cv2.warpAffine(I,A((1,0,x),(0,1,y)),(W,H),borderMode=0)
            O=O+P/n
        return O
    return f
def splash(fa,fb,t,a,b):
    "red paint thrown over the picture"
    u=cl((t-a)/(b-a));r=np.random.default_rng(5);k=np.zeros((H//2,W//2),np.uint8);n=46
    for i in range(n):
        x,y=r.uniform(-.05,1.05),r.uniform(-.05,1.05);t0=r.uniform(0,.55);R=r.uniform(90,330)*max(0,1-math.exp(-(u-t0)*7)) if u>t0 else 0
        if R>2:
            m=18;z=r.uniform(.6,1.25,m);p=[(x*W/2+math.cos(q)*R*rr/1.4,y*H/2+math.sin(q)*R*rr/1.4) for q,rr in zip(np.linspace(0,2*np.pi,m*4),np.interp(np.linspace(0,m,m*4),np.arange(m+1),np.r_[z,z[0]]))];cv2.fillPoly(k,[np.int32(p)],255,cv2.LINE_AA)
            for j in range(5):q=r.uniform(0,6.28);d=R*r.uniform(.9,1.5);cv2.circle(k,(int(x*W/2+math.cos(q)*d),int(y*H/2+math.sin(q)*d)),int(R*r.uniform(.03,.12)),255,-1,cv2.LINE_AA)
    k=G(cv2.resize(k,(W,H),interpolation=1).astype(f32)/255,2.);k=cn((k-.4)/.2,0,1);k=np.maximum(k,ss(.82,1,u))[...,None];return fa(t)*(1-k)+fb(t)*k
def shrink(fa,fb,t,a,b):
    "the whole red becomes the sun"
    u=ss(a,b,t);r=mix(1180,430,u);cy=mix(540,470,u);B=fb(t);A_=fa(t);k=cn(r-np.hypot(X_-960,Y_-cy)+.5,0,1)[...,None]*(1-ss(.8,1,u));return B*(1-k)+A_*k
def grow(fa,fb,t,a,b):
    "the sun is the label of the record"
    u=ss(a,b,t);F=fa(t);B=fb(t);r=mix(430,LR*1.75,ss(0,.6,u));cy=mix(600,540,ss(0,.6,u));o=mix(r,1300,ss(.15,1,u));R=np.hypot(X_-960,Y_-cy);k=(cn(o-R+.5,0,1))[...,None];F=F*(1-k)+B*k;return F
def spin(fa,fb,t,a,b):
    u=cl((t-a)/(b-a));first=u<.5;I=fa(t) if first else fb(t);w=(u if first else 1-u)*2;O=0;n=17
    for i in range(n):
        q=w+(i/(n-1)-.5)*.22;an=(1 if first else -1)*q*q*1.5;z=1+.9*q*q;c,s=math.cos(an)*z,math.sin(an)*z;O=O+cv2.warpAffine(I,A((c,-s,960-c*960+s*540),(s,c,540-s*960-c*540)),(W,H),borderMode=cv2.BORDER_REFLECT)/n
    return flashw(O,.35*w**4)
def peel(fa,fb,t,a,b):
    "the poster is pulled off the wall"
    u=ss(a,b,t)*.35+.65*ei(a,b,t);F=fa(t);O=fb(t);n=A(.80,-.60);d=(X_-0)*n[0]+(Y_-H)*n[1];L=W*n[0]+H*.6;R=150.;p=L*(1-u*1.22);x=d-p
    m=(x<0)[...,None];sh=cn(np.exp(-cn(x-R*.9,0,None)/70)*.5,0,1)[...,None];O=O*(1-sh);O=np.where(m,F,O)
    k=cn(x/R,0,1);th=np.arcsin(k);th2=np.pi-th;front=(x>=0)&(x<R)
    for q,bk in((th,False),(th2,True)):
        src=p+R*q;ok=front&(src<L+2);dx=(src-d);mx=(X_+dx*n[0]).astype(f32);my=(Y_+dx*n[1]).astype(f32);ins=ok&(mx>=0)&(mx<W-1)&(my>=0)&(my<H-1)
        P=cv2.remap(F,mx,my,1);c=(P*(.55+.45*np.cos(th))[...,None]) if not bk else (WHT*.86*(.45+.6*np.abs(np.cos(q))**.6)[...,None]*(1-.10*(1-P.mean(2,keepdims=True))));O=np.where(ins[...,None],c,O)
    # the part already lying over
    src=p+np.pi*R-(x);ok=(x<0)&(src<L)&(src>p+np.pi*R-1e-3);dx=src-d;mx=(X_+dx*n[0]).astype(f32);my=(Y_+dx*n[1]).astype(f32);ins=ok&(mx>=0)&(mx<W-1)&(my>=0)&(my<H-1);P=cv2.remap(F,mx,my,1);c=WHT*.88*(1-.10*(1-P.mean(2,keepdims=True)));return np.where(ins[...,None],c,O).astype(f32)
def beam(fa,fb,t,a,b):
    "the lamp sweeps over us"
    u=ss(a,b,t);c=mix(-500,W+500,u);k=cn((c-(X_+.25*(Y_-540)))/8,0,1)[...,None];l=np.exp(-((X_+.25*(Y_-540)-c)/210)**2)[...,None];F=fa(t)*(1-k)+fb(t)*k;return F+l*(A(.75,.75,1.05)-F*.4)
def light(fa,fb,t,a,b):
    u=cl((t-a)/(b-a));F=flashw(fa(t),.8*ss(0,.5,u)) if u<.5 else flashw(fb(t),.8*(1-ss(.5,1,u)));return F
def bore(fa,fb,t,a,b):
    "through the hole a bullet left"
    u=cl((t-a)/(b-a));z=math.exp(math.log(34)*u**1.35);x0,y0=1240,800;cx,cy=mix(x0,960,ss(0,.6,u)),mix(y0,540,ss(0,.6,u));F=cv2.warpAffine(fa(t),A((z,0,cx-z*x0),(0,z,cy-z*y0)),(W,H),flags=1,borderMode=1);h=hole(2)[0];k=cv2.warpAffine(h,mat(cx,cy,1.1*z,1.1*z,2*1.3,420,420).astype(f32),(W,H))[...,None];s=mix(.42,1,ss(.2,1,u));B=fb(t);B=cv2.warpAffine(B,A((s,0,cx-s*960),(0,s,cy-s*540)),(W,H),flags=1,borderMode=1);return F*(1-k)+B*k
def cut(fa,fb,t,a,b):return fb(t)
S=[(T0,s1),(30.10,s2,cross,30.02,30.16),(30.90,s3,spark,30.80,31.02),(34.04,s4,burn,33.86,34.20),(35.98,s5,slash,35.96,36.34),(38.98,s6,tear,38.84,39.12),(40.85,s7,lambda fa,fb,t,a,b:gate(fa,fb,t),40.52,40.93),(42.85,s8,whip(0,-1),42.72,42.96),(43.95,s9,splash,43.84,44.12),(45.60,s10,shrink,45.56,45.80),(47.75,s11,grow,47.56,47.90),(50.88,s12,spin,50.74,51.04),(52.70,s13,peel,52.36,52.84),(56.40,s14,beam,56.30,56.60),(58.50,s15,light,58.43,58.60),(61.10,s16,bore,60.98,61.30),(63.02,s17,light,62.94,63.10),(65.43,s18)]
def gate(fa,fb,t):
    "through the open mouth of the letter G"
    F=fa(t);u=cl((t-40.52)/.41);p=ss(.55,1,u);k=ss(.55,.95,u)*cn((.12-F.mean(2))/.08,0,1)[...,None] if 0 else None;r=1500*ei(40.62,40.93,t);dk=cn((.16-F.mean(2))/.1,0,1);m=cn((r-np.hypot(X_-960,Y_-540))/60,0,1)*np.maximum(dk,p);return F*(1-m[...,None])+fb(t)*m[...,None]
END=68.20
def frame(t):
    i=max(j for j,s in enumerate(S) if t>=(s[3] if len(s)>2 else s[0])-1e-6);s=S[i]
    if len(s)>2 and t<s[4]:F=s[2](S[i-1][1],s[1],t,s[3],s[4])
    else:F=s[1](t)
    return F
def post(F,t):
    n=int((t-T0)*FPS+.5);F=np.asarray(F,f32)
    if t<65.43:brand(F,WHT if F[1005:1060,1640:1840].mean()<.55 else BLK)
    F=F+(G4(cn(F-.80,0,1),18)*.30);l=F.mean(2);F=F*(1-.16*(np.hypot((X_-960)/1100,(Y_-540)/700)**2).clip(0,1.3)*.75)[...,None];F+=(grain(n%9)*.022*cn(1.25-l,0,1))[...,None]
    k=ss(67.2,68.1,t)
    if k>0:F=F*(1-k)
    if t<28.30 and 0:F=F
    return np.uint8(cn(F,0,1)*255+.5)
if __name__=='__main__':
    m=sys.argv[1]
    if m=='s':
        for a in sys.argv[2:]:cv2.imwrite(f'h/st/{float(a):.2f}.jpg',cv2.resize(post(frame(float(a)),float(a)),(960,540),interpolation=3),[1,92])
    else:
        import subprocess;a,b=int(sys.argv[2]),int(sys.argv[3]);o=f'h/r/r{a:04d}.mp4';p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24000/1001','-i','-','-c:v','libx264','-preset','faster','-crf','12','-pix_fmt','yuv444p',f'h/r/x{a:04d}.mp4'],stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(post(frame(T0+i/FPS),T0+i/FPS).tobytes())
        p.stdin.close()
        if p.wait()==0:os.replace(f'h/r/x{a:04d}.mp4',o)
