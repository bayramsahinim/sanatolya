# ================================================================ v12: the two drivers are shown early, each beside the own car
def ca(x):return np.clip(x,0,1)
@lru_cache(4)
def pl_(n):
    x=np.load(f'td12/{n}.npy').astype(f32);h,w=x.shape[:2];X=np.linspace(0,1,w,dtype=f32)[None].repeat(h,0);a0,a1=dict(dk=(.60,.80),hn=(.55,.90))[n]
    k=1-ca((X-a0)/(a1-a0));k=k*k*(3-2*k);m=np.load(f'td12/{n}_m.npy').astype(f32);m=ca((m-.10)/.80);return x,np.maximum(k,m)
# where the car stands in the film picture (share of its width) and where it shall stand on ours
CR=dict(bkn=((0,.185,.96),(5,.17,.87),(9,.125,.76),(12,.11,.75)),mzh=((0,.06,.57),(5,.085,.72),(11,.155,.87),(14,.205,.945)),eva=((0,0,.59),(4,0,.62),(5,.04,.65),(6,.10,.68),(7,.15,.725)),evb=((0,.25,.84),(1,.22,.82),(2,.21,.80),(3,.18,.77),(4,.135,.74),(5,.09,.69)))
def carl(t,shot,f,s,cx,yb,zero=False,fl=12):
    "the car keeps its place on the screen while the street moves behind it"
    c=NFR[shot]-1;f=min(max(f,0),c);i,u=divmod(int(round(f*4)),4)
    if i>=c:i,u=c,0
    c=ntw(shot,i,u);b=cv2.resize(cv2.GaussianBlur(cv2.resize(c,(192,108),interpolation=3),(0,0),9),(W,H),interpolation=1)*.55
    a=[p[0] for p in CR[shot]];m0=.5*(np.interp(f,a,[p[1] for p in CR[shot]])+np.interp(f,a,[p[2] for p in CR[shot]]));o=hand(t,.6);x0=cx-m0*W*s+o[0]*.6;x0=min(x0,0) if zero else x0;M=A([[s,0,x0],[0,s,yb-H*s+o[1]*.6]],f32)
    Y,X=np.mgrid[0:108,0:192].astype(f32);m=(1 if zero else ca(X/fl))*ca((Y-2)/24)*ca((191-X)/(24 if zero else 5))*(1 if yb>=H+10 else ca((107-Y)/9));m=np.broadcast_to(m*m*(3-2*m),(108,192)).copy();m=cv2.resize(m,(W,H))
    C=cv2.warpAffine(c,M,(W,H),flags=1);m=cv2.warpAffine(m,M,(W,H))[...,None];return (b*(1-m)+C*m).astype(f32)
def drv(t,n,F,per):
    p,k=pl_(n);z,px,py=per(t);o=hand(t,.6);M=A([[z,0,px+o[0]*1.2],[0,z,py+o[1]*1.2]],f32)
    Q=cv2.warpAffine(p,M,(W,H),flags=cv2.INTER_AREA if z<.8 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);k=cv2.warpAffine(k,M,(W,H))[...,None]
    return np.clip(F*(1-k)+Q*k,0,1).astype(f32)
def per_(z0,x0,y0,fx,fy,j,g):
    "the face stays the still point of the zoom: slow push, one hard step on the stroke j"
    def f(t):z=z0*(1+.05*max(0,t-j+.6)+g*eo(j,j+.12,t));return z,x0+fx*(z0-z),y0+fy*(z0-z)
    return f
def f1(t):F=drv(t,'dk',carl(t,'bkn',rr(t,3.55,4.6,0,11),.66*(1+.05*eo(4.15,4.27,t)),1395,1050),per_(.80,-10,-28,700,560,4.15,.10));shade_bot(F,.8,420);return F
def d4(t):F=drv(t,'hn',carl(t,'mzh',rr(t,6.9,8.05,0,14),.60*(1+.05*eo(7.56,7.68,t)),1440,1045),per_(.745,-6,-66,860,520,7.56,.12));shade_bot(F,.8,420);return F
def d2(t):
    "seen: the red draws in to a sun behind the newcomer, and what stands beside is the car"
    e=eo(6.60,6.74,t);R=mix(1500,392,eo(5.58,6.02,t))*(1+.03*gp(t));z=1.0+.08*e;F=carl(t,'eva',rr(t,5.4,6.62,0,7),.72,478,1095,True) if t<6.60 else carl(t,'evb',rr(t,6.58,7.25,0,5),.72*(1+.04*e),478,1100,True)
    sun(F,1500,425,R);_,(s,u,v)=pho('uni',t,5.5,1.03*z,.02,.50,.262,sh=.4);q,X=fgp('uni');h=q.shape[0];s=s*.88;b=s*(1.004+.012*max(0,t-5.5));o=hand(t,.4);put(F,q,A([[b,0,1500+o[0]+(X-u)*s-X*b],[0,b,480+o[1]+(h-v)*s-h*b]]));shade_bot(F,.6,300)
    red(F,'****',300,150,430,t,5.68,99,side=WHT*.95,depth=14);nline(F,[('**',5.95)],610,170,120,t,99);nline(F,[('****',6.12),('***',6.40)],255,320,310,t,99);write(F,'****',620,320,380,t,6.60,99,col=WHT,side=RED,depth=13);nline(F,[('**',6.88)],880,340,110,t,99);return F
S=[(s[0],globals()[s[1].__name__] if getattr(s[1],'__name__','') in('f1','d4','d2') else s[1])+tuple(s[2:]) for s in S]
