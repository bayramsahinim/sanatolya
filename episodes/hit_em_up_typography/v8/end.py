# ------------------------------------------------ the last lines: every picture is what the line says
# he leans out of the car and points; the camera goes where he points; the moon comes up behind the motorcycle;
# into its lamp; the lamp is a record; he stands on it and it breaks under him
CAR=(46.42,47.50);NGT=(47.50,49.08);REC=(49.08,50.967);BRK=50.77
def wd(F,t,ws,cx,cy,size,wid,t1=99.,two=False):
    if t>=t1 or t<ws[0][0]-.03:return
    a=dict(wid=wid*K,op=1-ss(t1-.05,t1,t),pop=.18);z=size*K*(1+.02*(t-ws[0][0]))
    if not two:line(F,t,ws,cx*K,cy*K,z,INK,**a);return
    d=ss(.72,.52,cv2.GaussianBlur(cv2.resize(cn(F,0,1).mean(2),(320,180),interpolation=3),(0,0),4)).astype(f32);d=cv2.resize(d,(W,H),interpolation=1)[...,None];Q=F.copy()
    line(F,t,ws,cx*K,cy*K,z,INK,**a);line(Q,t,ws,cx*K,cy*K,z,W_,**a);F[:]=F*(1-d)+Q*d
@lru_cache(None)
def small(n,s):
    "photo and matte, sized once with a good filter"
    p,a=photo(n),alpha(n);h,w=a.shape;d=(int(w*s),int(h*s));p=cv2.resize(p,d,interpolation=cv2.INTER_AREA);a=cv2.resize(a,d,interpolation=cv2.INTER_AREA);return np.dstack([p*a[...,None],a]).astype(f32)
def lay(F,q,m):
    q=cv2.warpAffine(q,np.float64(m),(W,H),flags=cv2.INTER_CUBIC,borderMode=0);a=cn(q[...,3:],0,1);F[:]=F*(1-a)+cn(q[...,:3],0,1)
def ride(t):
    F=page();r=np.random.default_rng(4)
    for i in range(12):   # air rushing past
        y,l,v,x0=r.uniform(20,700),r.uniform(300,900),r.uniform(5200,9000),r.uniform(0,4200);x=W+600-((x0+v*(t-46.2))%4200);o=ss(0,l*.5,X_-x)*ss(x+l,x+l*.5,X_)*np.exp(-((Y_-y)/r.uniform(1.5,3.5))**2)*.20;F=F*(1-o[...,None])+INK*o[...,None]
    wd(F,t,((46.42,'*'),(46.70,'*')),328,200,300,610,47.06);wd(F,t,((47.04,'*',R_),),322,190,400,560);wd(F,t,((47.28,'*'),),1330,118,250,400)
    e=t-46.42;k=1+.045*e/1.08+.035*math.exp(-max(t-47.04,0)*9)*(t>47.03);b=3.2*math.sin(e*61)+2.*math.sin(e*97+1)
    M=rs(k,.25*math.sin(e*9),1500,900,-60+45*e,b)@np.array([[1,0,-60],[0,1,-176],[0,0,1]],f32);lay(F,small('r',.64),M[:2]);return F
BS=.43;LAMPS=((325,470,76),(180,405,47),(450,555,46))
@lru_cache(None)
def moon():
    n=1100;y,x=np.mgrid[0:n,0:n].astype(f32);r=np.hypot(x-n/2,y-n/2)/(n/2-20);g=np.random.default_rng(8);z=0
    for s,a in((150,1.),(70,.6),(28,.3)):z=z+a*cv2.resize(g.normal(size=(n//s+3,n//s+3)).astype(f32),(n,n),interpolation=2)
    c=R_*(1.04-.20*ss(.25,1.1,z)-.10*ss(.75,1.,r))[...,None];return np.dstack([c*ss(1.,.992,r)[...,None],ss(1.,.992,r)]).astype(f32)
def bike(t,glow=1.):
    F=page();u=eo(47.52,48.12,t);my=mix(1980,585,u)-26*(t-47.5);m=moon();lay(F,m,[[1,0,905-550],[0,1,my-550]])
    for i,(y,l,h,v) in enumerate(((330,560,15,150),(445,420,10,-110),(800,640,17,120))):   # thin cloud before the moon
        cx=905+(-1)**i*180+v*(t-48.);d=((X_-cx)/l)**2+((Y_-y-10*np.sin(X_/140+i))/h)**2;o=np.exp(-d*1.4)*.55*u*ss(640,250,np.hypot(X_-905,Y_-my)-0*X_);F=F*(1-o[...,None])+INK*o[...,None]
    wd(F,t,((47.04,'*'),(47.28,'*')),1490,300,270,720);wd(F,t,((47.52,'*'),),1490,610,440,800)
    e=t-47.5;k=(1+.03*e)*(1+.014*hit(t,BT));b=2.2*math.sin(e*73)+1.4*math.sin(e*117);M=rs(k,.22*math.sin(e*7),0,1440,-8+b*.4,b)@np.array([[1,0,0],[0,1,-112],[0,0,1]],f32);lay(F,small('m',BS),M[:2])
    on=0 if t<48.09 else(.8 if t<48.14 else .15 if t<48.19 else 1.);on*=glow
    if on:
        for x,y,r in LAMPS:
            q=M@A(x*4*BS,y*4*BS,1);R=r*4*BS*k;d=np.hypot(X_-q[0],Y_-q[1]);o=np.maximum(.86*ss(R*.98,R*.72,d),.62*np.exp(-(d/(R*1.55))**2));o=np.maximum(o,.55*np.exp(-np.abs(X_-q[0])/(R*4.2))*np.exp(-((Y_-q[1])/(R*.075))**2));o=(o*on*(1+.12*hit(t,BT)))[...,None].clip(0,1);F=F*(1-o)+A(.97,.985,1.)*o
    q=M@A(LAMPS[0][0]*4*BS,LAMPS[0][1]*4*BS,1);return F,float(q[0]),float(q[1]),LAMPS[0][2]*4*BS*k
# the record
N_=2400
@lru_cache(None)
def face():
    y,x=np.mgrid[0:N_,0:N_].astype(f32);u,v=(x+.5)*2/N_-1,(y+.5)*2/N_-1;r=np.hypot(u,v);g=.050+.011*np.sin(r*N_*.5*.40)+.010*np.sin(r*61)+.008*np.sin(r*23+1)
    for q in(.46,.585,.70,.83):g=g-.028*np.exp(-((r-q)/.0045)**2)
    g=g+.05*np.exp(-((r-.985)/.006)**2);c=(g[...,None]*A(1.,1.,1.)).astype(f32);L=ss(.352,.349,r)[...,None];c=c*(1-L)+R_*L
    for q,w in((.335,.003),(.115,.0025)):o=np.exp(-((r-q)/w)**2)[...,None]*.9;c=c*(1-o)+W_*o
    for s in(1,-1):
        a,l,h,b=T('Bad Boy','r');z=.50*N_/2/l;m=mat(N_/2,N_/2-s*.215*N_/2,z,z,0 if s>0 else math.pi,a.shape[1],a.shape[0]);o=cv2.warpAffine(a,m,(N_,N_),flags=cv2.INTER_AREA)[...,None];c=c*(1-o)+W_*o
    o=ss(.026,.023,r)[...,None];c=c*(1-o)+PG*o;return c.astype(f32),ss(1.,.9985,r).astype(f32)
@lru_cache(None)
def sheen():
    n=800;y,x=np.mgrid[0:n,0:n].astype(f32);u,v=(x+.5)*2/n-1,(y+.5)*2/n-1;r=np.hypot(u,v);a=np.arctan2(v,u);return ((np.maximum(0,np.cos(a-.55))**26+np.maximum(0,np.cos(a-.55+math.pi))**26)*.34+(np.maximum(0,np.cos(a+1.05))**60+np.maximum(0,np.cos(a+1.05-math.pi))**60)*.20).astype(f32)*ss(.35,.40,r)*ss(1.,.99,r)*(.8+.2*np.sin(r*190))
PP=.22
def hom(cx,cy,R,th,n):
    "texture pixels of a disc, tipped back by th, to the screen"
    c,s=math.cos(th),math.sin(th);P_=np.array([[R,-PP*s*cx,cx],[0,R*c-PP*s*cy,cy],[0,-PP*s,1]],np.float64);return P_@np.array([[2/n,0,-1],[0,2/n,-1],[0,0,1]],np.float64)
def turn(a,n):c,s=math.cos(a),math.sin(a);h=n/2;return np.array([[c,-s,h-c*h+s*h],[s,c,h-s*h-c*h],[0,0,1]],np.float64)
def spin(t):a=max(0,min(t,BRK)-49.53);return 3.4*(min(t,49.53)-48.6)+1.5*a-.45*a*a
@lru_cache(None)
def cracks():
    r=np.random.default_rng(12);L=[]
    for i in range(11):
        a=i*2*math.pi/11+r.uniform(-.2,.2);p=[(.03*math.cos(a),.03*math.sin(a))];q=.03
        while q<1.02:q+=r.uniform(.05,.11);a+=r.normal()*.085;p.append((q*math.cos(a),q*math.sin(a)))
        L.append((i,0.,p))
        for j in range(2,len(p)-2,3):
            b=a+r.choice([-1,1])*r.uniform(.5,1.);x,y=p[j];z=[(x,y)]
            for _ in range(3):x+=.07*math.cos(b);y+=.07*math.sin(b);b+=r.normal()*.3;z.append((x,y))
            L.append((i,math.hypot(*p[j]),z))
    return L
def grow(t):return .50*eo(49.52,49.62,t)+.30*eo(50.19,50.29,t)+.30*eo(50.50,50.62,t)
def crackmap(t):
    g=grow(t)
    if g<=0:return None
    m=np.zeros((N_,N_),np.uint8)
    for i,b,p in cracks():
        q=g*(1+.25*math.sin(i*2.4));n=[z for z in p if math.hypot(*z)<=q and q>b]
        if len(n)>1:cv2.polylines(m,[np.int32((np.array(n)+1)*N_/2*8)],False,255,9 if b==0 else 5,cv2.LINE_AA,3)
    return (G(m.astype(f32)/255,1.3))[...,None]
def record(F,t,cx,cy,R,th,op=1.):
    c,a=face();k=crackmap(t)
    if k is not None:c=c*(1-k)+A(.93,.95,.96)*k
    B=hom(cx,cy,R,th,N_);S=math.sin(th);O=0;f=np.dstack([c*a[...,None],a])
    if S>.02:
        e=cv2.warpPerspective(cv2.resize(a,(600,600),interpolation=3),hom(cx,cy+R*.030*S,R*1.0,th,600),(W,H));q=cv2.warpPerspective(cv2.resize(a,(600,600),interpolation=3),hom(cx,cy+R*.10*S,R*1.0,th,600),(W,H));q=G4(q,34.)*.34*S*op;F=F*(1-q[...,None]);F=F*(1-e[...,None]*op)+A(.16,.16,.17)*e[...,None]*op
    n=7
    for i in range(n):O=O+cv2.warpPerspective(f,B@turn(spin(t+(i/(n-1)-.5)/FPS*.4),N_),(W,H),flags=cv2.INTER_LINEAR)/n
    s=cv2.warpPerspective(sheen(),hom(cx,cy,R,th,800),(W,H))[...,None];al=O[...,3:]*op;return F*(1-al)+(O[...,:3]+s*(.75+.25*S))*op
@lru_cache(6)
def pac(i):
    c=clean(grade(pic(f'v{i:04d}')));w=c.min(2);a=ss(.94,.80,w);b=np.uint8(a<.5);n,l,q,_=cv2.connectedComponentsWithStats(b,connectivity=4);z=np.zeros(n,bool);z[1:]=q[1:,4]<9000;a=np.maximum(a,z[l].astype(f32));a[:30]=0;a[:, :60]=0;a[:,-60:]=0
    b=np.uint8(a>.5);n,l,q,_=cv2.connectedComponentsWithStats(b);j=1+q[1:,4].argmax();a=a*G(cv2.dilate(np.uint8(l==j),np.ones((9,9),np.uint8)).astype(f32),1.);return np.dstack([cn((c-(1-a[...,None]))/np.maximum(a[...,None],.05),0,1)*a[...,None],a]).astype(f32)
MS=.60;FY=1812
def pose(t):
    "how far the page has tipped back: middle, radius, angle"
    u=float(ss(49.10,49.46,t));j=22*math.exp(-max(t-49.32,0)*11)*math.sin(max(t-49.32,0)*46)+(16*math.exp(-(t-49.53)*10)*math.sin((t-49.53)*50) if t>49.53 else 0)+(12*math.exp(-(t-50.20)*10)*math.sin((t-50.2)*50) if t>50.2 else 0);return 1280,mix(720,1128,u)+j,mix(980,1160,u),mix(0,1.27,u)
def stand(F,t,extra=0.):
    if t<49.14:return
    i=min(max(int((t-49.13)*FPS),0),45);y=-1500*(1-cl((t-49.14)/.18)**2)+extra+pose(t)[1]-1128;c=pac(i);s=MS*(1+.05*(t-49.3));m=np.array([[s,0,1280-s*1290],[0,s,1172+y-s*FY]])
    if y>-60:   # his reflection in the black
        r=cv2.warpAffine(c,np.array([[s,0,1280-s*1290],[0,-s,1172+y+s*FY-8]]),(W,H),flags=cv2.INTER_LINEAR);cx,cy,R,th=pose(t);a=cv2.warpPerspective(cv2.resize(face()[1],(600,600)),hom(cx,cy,R*.99,th,600),(W,H));a=a*ss(1172+330,1172,Y_)*.20;F[:]=F*(1-r[...,3:]*a[...,None]*.6)+r[...,:3]*a[...,None]
    lay(F,c,m)
def wax(t,man=True,rec=True):
    F=page()
    if rec:F=record(F,t,*pose(t))
    w=t<49.62
    wd(F,t,((49.07,'*'),),345,165,270,520,50.49,w);wd(F,t,((49.30,'*'),),345,400,270,520,50.49,w)
    wd(F,t,((49.53,'*',R_),),1550,175,300,580,99.,w);wd(F,t,((49.92,'*'),(50.20,'*')),1550,400,300,520)
    wd(F,t,((50.52,'*'),),345,175,240,520);wd(F,t,((50.77,'*',R_),),345,400,290,520)
    if man:stand(F,t)
    return F
def lamp(t):
    "through the lamp of the motorcycle"
    u=cl((t-48.60)/(49.08-48.60));F,lx,ly,lr=bike(min(t,48.70));Z=math.exp(math.log(980/lr)*(u**1.55*(.65+.35*u)));v=float(ss(0,.85,u));tx,ty=mix(lx,W/2,v),mix(ly,H/2,v);P_=tuple(float(q) for q in PG);F=zoomed(F,Z,lx,ly,tx,ty,P_,1)
    for j in(1,2,4):F=.5*F+.5*zoomed(F,1+.010*j*float(ss(.1,.6,u)),tx,ty,tx,ty,bm=1)
    o=float(ss(.20,.62,u));return record(F,t,tx,ty,mix(lr*Z*.97,980,float(ss(.6,1.,u))),0.,o) if o>0 else F
@lru_cache(None)
def shards():
    r=np.random.default_rng(21);n=13;an=[i*2*math.pi/n+r.uniform(-.14,.14) for i in range(n)];rg=[[.0]*n,[r.uniform(.26,.44) for _ in range(n)],[r.uniform(.60,.78) for _ in range(n)],[1.02]*n];L=[]
    for k in range(3):
        for i in range(n):
            j=(i+1)%n;b=an[j]+(2*math.pi if j==0 else 0);p=[(rg[k][i],an[i]),(rg[k+1][i],an[i])]
            p+=[(rg[k+1][i]+(rg[k+1][j]-rg[k+1][i])*q+(r.uniform(-.03,.03) if k<2 else 0),an[i]+(b-an[i])*q) for q in(.25,.5,.75)] if k==2 else [((rg[k+1][i]+rg[k+1][j])/2+r.uniform(-.05,.05),(an[i]+b)/2)]
            p+=[(rg[k+1][j],b),(rg[k][j],b)];q=np.array([(a*math.cos(c),a*math.sin(c)) for a,c in p]);c=q.mean(0);ax=r.normal(size=3);ax/=np.linalg.norm(ax);d=c/(np.linalg.norm(c)+1e-6);L.append((q,c,ax,r.uniform(3.5,8.)*r.choice([-1,1]),np.array([d[0]*r.uniform(1.,2.2),-r.uniform(.7,2.3),d[1]*r.uniform(.4,1.2)+r.uniform(.2,1.4)])))
    return L
def rod(a,w):K_=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]);return np.eye(3)+math.sin(w)*K_+(1-math.cos(w))*K_@K_
@lru_cache(1)
def broken():
    c,a=face();k=crackmap(BRK-.01);c=c*(1-k)+A(.93,.95,.96)*k;return c.astype(f32)
def fly(F,t):
    s=t-BRK;cx,cy,R,th=pose(BRK);ro=spin(BRK);C,S=math.cos(ro),math.sin(ro);Q=np.array([[C,-S],[S,C]]);T_=np.array([[1,0],[0,math.cos(th)],[0,math.sin(th)]]);tex=broken();D=[]
    for q,c,ax,om,v in shards():
        w=rod(ax,om*s*min(1,s*9));vv=np.array([*(Q@c/ (np.linalg.norm(c)+1e-6)*np.linalg.norm(v[[0,2]])),0]);vel=np.array([vv[0],v[1],vv[1]*.5+v[2]*.7]);o=T_@Q@c+vel*1.25*s+np.array([0,.5*9.5*s*s,0]);E=w@T_@Q;D.append((o[2],q,c,E,o-E@c))
    for z,q,c,E,o in sorted(D,key=lambda d:d[0]):
        p=(E@q.T).T+o;w=1-PP*p[:,2]
        if w.min()<.2:continue
        x=cx+(R*p[:,0])/w;y=cy+(R*p[:,1])/w;x0,x1,y0,y1=[int(cl(g,0,m)) for g,m in((x.min()-3,W),(x.max()+3,W),(y.min()-3,H),(y.max()+3,H))]
        if x1-x0<3 or y1-y0<3:continue
        M=np.array([[R*E[0,0]-cx*PP*E[2,0],R*E[0,1]-cx*PP*E[2,1],R*o[0]+cx*(1-PP*o[2])],[R*E[1,0]-cy*PP*E[2,0],R*E[1,1]-cy*PP*E[2,1],R*o[1]+cy*(1-PP*o[2])],[-PP*E[2,0],-PP*E[2,1],1-PP*o[2]]]);M=np.array([[1,0,-x0],[0,1,-y0],[0,0,1.]])@M@np.array([[2/N_,0,-1],[0,2/N_,-1],[0,0,1]])
        b=cv2.warpPerspective(tex,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR);k=np.zeros((y1-y0,x1-x0),np.uint8);cv2.fillPoly(k,[np.int32(np.stack([x-x0,y-y0],1)*8)],255,cv2.LINE_AA,3);n=np.cross(E[:,0],E[:,1]);gl=abs(float(n@np.array([.35,-.5,.79])));b=b*(.75+.5*gl)+.34*max(0,gl-.72)/.28;a=(k.astype(f32)/255)[...,None];z_=(slice(y0,y1),slice(x0,x1));F[z_]=F[z_]*(1-a)+b*a
    return F
def breakup(t):
    "the record flies apart, he drops out of the picture, the screen comes down"
    s=t-BRK;w=(50.86,51.20)
    def at(q):
        u=cl((q-w[0])/(w[1]-w[0]));v=u**2.2/(u**2.2+(1-u)**2.2);return int(round(v*H))
    a=wax(min(t,50.96),False,False);stand(a,min(t,50.96),.5*15000*max(0,s-.03)**2);e0=at(t)
    if e0==0:return fly(a,t)
    b=fr(max(t,50.968));O=0;n=15
    for i in range(n):
        e=at(t+(i/(n-1)-.5)/FPS*.7);g=np.empty_like(a);g[e:]=a[:H-e];g[:e]=b[H-e:];O=O+g/n
    return fly(O,t)
_fr=fr
def fr(t):
    if CAR[0]<=t<CAR[1]:return ride(t)
    if NGT[0]<=t<NGT[1]:return bike(t)[0]
    if REC[0]<=t<REC[1]:return wax(t)
    return _fr(t)
TR=[x for x in TR if not 46.1<x[0]<51]+[(46.27,46.57,roll(46.42,1,0)),(47.35,47.65,roll(47.50,-1,0)),(48.60,49.08,lamp),(BRK,51.62,breakup)]
