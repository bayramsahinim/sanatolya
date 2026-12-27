# v8: goes on from ../v7/movie.py (sung words are masked)

S0_=S
# ---------------------------------------------------------------- every stroke, with its weight
HT=[(a,b) for a,b in json.load(open('td8/hits.json'))];HA=A([a for a,b in HT]);HW=A([b for a,b in HT])
def gp(t,k=11.):
    "how hard the last stroke still shakes"
    i=int(np.searchsorted(HA,t+1e-6))-1;return 0. if i<0 else max(float(HW[j]*math.exp(-(t-HA[j])*k)) for j in range(max(0,i-2),i+1))
_g=np.arange(0,62,.01);_v=np.full(len(_g),.50)
for a,b in HT:_v+=1.9*b*np.exp(-np.clip(_g-a,0,None)*7.5)*(_g>=a)
_V=np.concatenate([[0],np.cumsum(_v)*.01])
def rt(t,t0,t1,f0,f1):
    "film time: it leaps with each stroke and breathes between them"
    w=lambda x:float(np.interp(x,_g,_V[:-1]));return f0+(f1-f0)*cl((w(t)-w(t0))/(w(t1)-w(t0)))
@lru_cache(7)
def nig(i):
    f=f'td8/g/{i:05d}.jpg';return cv2.imread(f if os.path.exists(f) else f'td3/g/{i:05d}.jpg')
def jz(t,J):
    "the lens jumps on the stroke: (time, zoom, x, y)"
    j=[x for x in J if x[0]<=t+1e-6];b=j[-1] if j else J[0]
    if len(j)<2:return b[1],b[2],b[3],b[0]
    a=j[-2];e=eo(b[0],b[0]+.13,t);return mix(a[1],b[1],e),mix(a[2],b[2],e),mix(a[3],b[3],e),b[0]
def dq(t,f,path,J=((0,1.02,0,400),),sh=.8):
    q=int(round(f*8));i,k=q//8,q%8;hi=int(path[-1][0])
    if i>=hi:i,k=hi,0
    z,dx,cy,_=jz(t,J);cx=float(np.interp(f,[p[0] for p in path],[p[1] for p in path]))+dx;s=1.35*z;g=W/2/s;v=min(max(cy,H/2/s),800-H/2/s);return lay_full(tween(i,k),s,min(max(cx,g),1920-g),v,hand(t,sh))
def sj(k,t,J,txt=None,par=None,sh=.4,dr=.05):
    z,cx,cy,t0=jz(t,J);z=z+dr*max(0,t-t0);return pf(k,t,t0,z,0,cx,cy,sh=sh,txt=txt,par=par) if par is not None else pho(k,t,t0,z,0,cx,cy,sh=sh)[0]
# ---------------------------------------------------------------- the pictures
SH_.update(hul=('hul',0.,1.02,.055,.5,.365,.5,.012))
def c0(t):
    def tx(F):
        shade_top(F,.75,520);gl(F,'***',262,185,440,t,.02,99,-420,a=-.04,col=RED,side=WHT*.95);gl(F,'***',1430,185,560,t,.45,99,520,a=.04,col=RED,side=WHT*.95)
    F=shot('hul',t,tx);shade_bot(F,.80,380);return F
def c1(t):
    F=dq(t,rt(t,1.5,3.9,1826,1851),((1826,1230),(1836,1180),(1842,1020),(1851,960)),((0,1.02,0,400),(3.30,1.12,-60,430)));shade_bot(F,.8,420);return F
def c2(t):
    F=dq(t,rt(t,3.6,5.7,5546,5584),((5542,960),(5585,980)),((0,1.02,0,400),(4.48,1.16,0,440),(5.18,1.30,0,470)));shade_top(F,.6);shade_bot(F,.7,380);red(F,'***',960,330,1250,t,4.40,99,side=WHT*.95,depth=17);jp(F,'***',960,640,330,t,4.74,99,WHT,BLK);return F
def rise(fa,fb,t,a,b):
    "the red sun comes up over the street until there is nothing else"
    u=cl((t-a)/(b-a));F=fa(t);e=u*u;m=disc(960,mix(1150,450,eo(0,1,u)),1340*e,3)[...,None];return F*(1-m)+m*RED
def c4(t):
    F=sj('fin',t,((7.08,1.03,.5,.45),(7.56,1.34,.20,.30),(7.92,1.10,.42,.42)),par=.012,sh=.8);shade_bot(F,.7,380);return F
def c5(t):
    F=sj('gun',t,((7.9,1.05,.5,.47),(8.72,1.30,.5,.43),(9.08,1.12,.5,.47)),par=.03,sh=.9);shade_bot(F,.6,360);write(F,'***',960,850,640,t,8.54,8.90,col=RED,side=WHT*.95,depth=17);fu(F,t,8.92,9.22,9.52,170);return F
def fu(F,t,a,b,c,y=190,t1=99,s=None):write(F,'***',430,y,560,t,a,t1,col=WHT,side=BLK,depth=13);nline(F,[('&',b)],850,y+30,95,t,t1);red(F,'***',1390,y,840,t,c,t1,side=WHT*.9,depth=15)
def dr3(F,t,T3):
    for t0,x,y,a,d in zip(T3,(360,960,1560),(150,165,150),(-.05,.03,-.03),(-700,700,700)):drift(F,x,y,520,t,t0,99,a,fr=d,side=WHT*.95)
def c6(t):
    F=dq(t,rt(t,9.2,11.5,2626,2673),((2618,980),(2636,1040),(2651,1020),(2664,1110),(2673,1140)),((0,1.0,0,400),(9.81,1.06,0,415),(10.14,1.0,0,400),(10.64,1.12,0,430)));shade_top(F,.6);fu(F,t,8.92,9.22,9.52,170);return F
def c7(t):
    F=dq(t,rt(t,11.2,13.0,2992,3013),((2992,1090),(3004,1110),(3013,1130)),((0,1.0,0,400),(11.71,1.10,0,420),(12.05,1.0,0,400),(12.53,1.16,0,430)));shade_top(F,.6);dr3(F,t,(11.38,12.05,12.50));return F
def c8(t):
    F=dq(t,rt(t,12.7,15.2,1863,1918),((1856,740),(1942,740)),((0,1.02,0,400),(13.60,1.06,-60,420),(14.39,1.0,-60,400)));shade_top(F,.5);fu(F,t,12.86,13.08,13.30);return F
def c9(t):
    F=dq(t,rt(t,15.0,17.1,1919,1967),((1919,740),(1942,740),(1951,790),(1967,770)),((0,1.0,-40,400),(15.57,1.10,-40,430),(16.05,1.01,0,400),(16.51,1.12,0,430)),1.2);shade_top(F,.55);dr3(F,t,(15.10,15.70,16.26));return F
# the car, struck five times, and the first words of the rap
SK=((16.9,1026,985,1.95,1000,600,-.05),(17.47,1026,965,1.45,760,640,.03),(17.70,1500,800,1.0,1040,600,-.02),(17.95,1700,700,1.55,1010,560,.05),(18.17,1500,800,.98,960,600,-.03),(18.42,1690,640,1.75,960,560,.0))
def skc(t):
    j=[x for x in SK if x[0]<=t+1e-6];b=j[-1] if j else SK[0];a=j[-2] if len(j)>1 else b;e=eo(b[0],b[0]+.11,t);r=[mix(a[i],b[i],e) for i in range(1,7)];q=t-b[0];r[2]*=1+.10*q;r[3]-=40*q;r[3]=max(r[3],1990-(npy('sky').shape[1]-r[0])*r[2]*math.cos(r[5])+abs(r[5])*700*r[2]);return r
def c10(t):
    k=sum(t>=x for x in(17.02,17.47,17.70,17.95,18.17,18.42));rd=k in(1,3,5);F=full(RED*.95 if rd else BLK);X=wx();Y=wy()
    for j in range(22):
        r=np.random.default_rng(j+9);yy=r.uniform(20,1060);L=r.uniform(260,1000);x=(r.uniform(0,3600)+5200*r.uniform(.7,1.4)*(t-16))%3900-1000;m=np.exp(-((Y-yy)/r.uniform(2,8))**2)*np.clip((X-x)/L,0,1)*(X<x+L)*r.uniform(.25,.8);F=F*(1-m[...,None]*(rd))+m[...,None]*((WHT if j%3 else BLK) if rd else (RED if j%2 else WHT*.7))
    u,v,s,x,y,g=skc(t);p=lambda e:(x-300,min(1060,y+s*260));smoke(F,p,t,16.6,19.2,vx=900,vy=-200,rate=30,size=520,life=.8,op=.55,gain=.8);foto(F,'sky',s,u,v,x,y,g,phi=PH(t,30.),arc=1.6,gain=.95)
    return F
def tl(t):u,v,s,x,y,g=skc(t);return x+math.cos(g)*s*(TL[0]-u)-math.sin(g)*s*(TL[1]-v),y+math.sin(g)*s*(TL[0]-u)+math.cos(g)*s*(TL[1]-v)
def c11(t):
    F=dq(t,rt(t,18.6,20.9,909,966),((908,960),(966,960)),((0,1.02,0,420),(19.59,1.16,0,450),(20.05,1.04,0,430),(20.30,1.22,0,470)));shade_bot(F,.8,460);return F
def c12(t):
    F=dq(t,rt(t,20.6,21.96,1388,1410),((1385,935),(1392,900),(1410,880)),((0,1.02,0,400),(21.27,1.14,0,430),(21.50,1.02,0,400)));shade_bot(F,.8,460);return F
def c12b(t):
    F=ck(t,21.6,1240,1262,[(1240,960)],1.05,.72,sh=3.);F+=(np.exp(-(np.hypot(wx()-960,wy()-540)/700)**2)*.25*gp(t))[...,None]*A([.1,.05,1.],f32);shade_bot(F,.8,460);return F
def akg(t):e=ss(22.3,23.15,t);h,w=pic('akh').shape[:2];return W/w*(1.03+.03*gp(t))*(1.12-.10*e)*(1+.05*max(0,t-23.))*(1+.10*eo(23.37,23.48,t)),mix(.42,.738,e)*h
def c16(t):
    F=sj('han',t,((28.2,1.03,.5,.40),(29.02,1.22,.5,.30),(29.52,1.04,.5,.40),(30.21,1.30,.5,.28),(30.67,1.06,.5,.40)));shade_bot(F,.85,470);write(F,'***',560,900,720,t,28.08 if t<28 else 28.30,28.98,col=WHT,side=RED,depth=13);write(F,'***',1300,900,470,t,28.66,28.98,col=RED,side=WHT*.95,depth=13)
    nline(F,[('***',29.10),('***',29.25),('***',29.37),('***',29.57),('***',29.80)],960,930,980,t,29.95);return F
exec(_p.replace('def p2','def c17').replace('F=full(BLK)','F=c16(t)*(1-.45*ss(30.9,31.3,t))'))
def c19(t):
    F=sj('kan',t,((35.8,1.02,.5,.47),(36.39,1.42,.5,.42),(36.92,1.12,.44,.50),(37.38,1.62,.47,.415)),par=.012)
    if 36.39<=t<36.92:l=F.mean(2,keepdims=True);F=l*A([.16,.10,1.2],f32)+np.clip(l-.6,0,1)*1.1
    shade_bot(F,.55,420)
    for w,x,y,h,c in(('***',330,250,35.95,1),('***',1590,250,36.40,0),('***',340,820,36.90,0),('***',1590,820,37.38,1)):
        if not QW[0]:write(F,w,x,y,600,t,h,99,col=RED if c else WHT,side=WHT*.95 if c else BLK,depth=14)
    return F
def steel():
    n=once('stl',lambda:cv2.blur(fbm(H,W,61,90),(1,161)));l=.17+.22*n+.05*np.cos((gx_-960)/190*math.pi);B=l[...,None]*A([1.02,1.,.99],f32)*np.ones((1,1,3),f32)
    for x in(955,964):B*=(1-.8*np.exp(-np.abs(gx_-x)/2.2))[...,None]
    return B.astype(f32)
def c20(t):
    "the two in the lift; the doors slam on the line, and open again on the last of three strokes"
    F=sj('lift',t,((37.6,1.03,.5,.40),(38.27,1.14,.5,.36),(39.62,1.04,.5,.40),(40.15,1.24,.22,.33),(40.38,1.24,.78,.40),(40.64,1.05,.5,.40),(41.10,1.16,.5,.37)),par=.004)
    shade_bot(F,.7,400);nline(F,[('***',37.74),('***',37.88),('***',37.96),('***',38.10)],960,930,760,t,38.40);nline(F,[('***',38.44),('***',38.64)],960,930,480,t,38.82);nline(F,[('***',39.52),("***",39.80),('***',40.12),('***',40.30)],960,930,820,t,40.54);red(F,'***',960,890,1080,t,40.62,99,side=WHT*.95,depth=17)
    e=cl((t-38.66)/.30)**2.6 if t<39.33 else 1-eo(39.33,39.80,t)
    if e<=.001:return F
    d=int(970*(1-e));q=t-38.96;d=d+(int(46*abs(math.sin(q*15))*math.exp(-q*11)) if 0<q<.36 else 0);B=steel().copy();write(B,"***",960,540,1500,t,38.70,99,col=RED,side=WHT*.9,depth=16);a=np.zeros_like(F)
    if d<960:F[:,:960-d]=B[:,d:960];F[:,960+d:]=B[:,960:W-d]
    for c in(960-d,960+d):F*=(1-.55*np.exp(-np.abs(gx_-c)/30)*(d>2))[...,None]
    return F
def c21(t):
    F=dq(t,rt(t,41.3,43.5,4914,4931),((4914,800),(4922,740),(4926,820),(4931,880)),((0,1.0,0,400),(42.05,1.12,-20,430),(42.28,1.0,0,400),(42.76,1.22,-40,460),(43.24,1.40,-40,490)));shade_top(F,.6);nline(F,[('***',41.50),('***',41.92)],330,140,460,t,99);red(F,'***',1235,170,1180,t,42.26,99,side=WHT*.9,depth=15);return F
def c22(t):
    k=gp(t,8.) if t>43.7 else 0;F=b13(t);a=k*.022*math.sin(t*61);x=k*20*math.sin(t*83);z=1+.05*k;c,n=math.cos(a)*z,math.sin(a)*z;return cv2.warpAffine(np.asarray(F,f32),f32([[c,-n,960+x-c*960+n*540],[n,c,540-n*960-c*540+k*14*math.sin(t*71)]]),(W,H),borderMode=cv2.BORDER_REFLECT)
SH_['r34_t']=0
def c23(t):
    F=sj('poi',t,((45.2,1.03,.5,.46),(45.81,1.16,.55,.50),(46.0,1.05,.5,.46),(46.52,1.20,.62,.58)),par=.012);shade_bot(F,.75,430);nline(F,[('***',45.30),('***',45.72),('***',45.90)],480,745,600,t,46.84);write(F,'***',600,920,920,t,46.14,46.84,col=RED,side=WHT,depth=15);return F
def half(j,t):
    "one of the two that are set against each other"
    F=full(BLK if j==0 else WHT);X=wx();Y=wy();d=1 if j==0 else -1
    for i in range(16):
        r=np.random.default_rng(i+40*j);yy=r.uniform(20,1060);L=r.uniform(200,800);x=(r.uniform(0,3400)-d*3600*r.uniform(.7,1.3)*(t-46))%3600-800;m=np.exp(-((Y-yy)/r.uniform(2,6))**2)*np.clip((X-x)/L if d<0 else (x+L-X)/L,0,1)*(X>x)*(X<x+L)*r.uniform(.2,.6);F=F*(1-m[...,None])+m[...,None]*(RED if i%2 else (WHT if j==0 else BLK))
    q=gp(t,9.);s=(.46 if j==0 else .56)*(1+.05*q)
    if j==0:x=mix(-500,430,eo(47.16,47.45,t))+16*(t-47.4);shad(F,x,900,560,36,.6);smoke(F,(x-400,880),t,46.9,49,vx=-600,vy=-90,rate=30,size=360,life=.6,op=.6);foto(F,'rx',s,1188,760,x,700,.0,phi=None);jp(F,'***',480,240,620,t,47.20,99,RED,WHT*.95)
    else:x=mix(2500,1420,eo(47.80,48.12,t))-24*(t-48);shad(F,x,900,560,36,.6);smoke(F,(x+400,880),t,47.6,49,vx=600,vy=-90,rate=30,size=360,life=.6,op=.6);foto(F,'evo',s,1164,705,x,700,.0,phi=PH(t,24.));jp(F,'***',1440,240,620,t,48.14,99,BLK,RED)
    return F
def seam():return np.clip((gx_+.34*(gy_-540)-960)/2+.5,0,1)[...,None]
def c24(t,ap=0.):
    m=seam();L=half(0,t);R=half(1,t);F=L*(1-m)+R*m;e=np.clip(4-np.abs(gx_+.34*(gy_-540)-960),0,1)[...,None];F=F*(1-e)+e*RED
    jp(F,'***',960,540,330,t,47.76,99,RED,WHT*.95);return F
def vs(fa,fb,t,a,b):
    "one half falls in from the left, the other from the right, each on its stroke"
    F=np.asarray(fa(t),f32).copy();look();B=c24(t);m=seam()
    for j,h in((0,46.93),(1,47.27)):
        e=1-ei(h-.17,h,t)
        if e>=1:continue
        d=int(e*1500)*(-1 if j==0 else 1);I=np.roll(B,d,1) if d else B;w=(1-m if j==0 else m);w=np.roll(w,d,1).copy() if d else w
        if d<0:w[:,W+d:]=0
        elif d>0:w[:,:d]=0
        F=F*(1-w)+I*w
        if 0<=t-h<.2:F+=w*.35*math.exp(-(t-h)*22)
    return F
vs.port=12
def apart(fa,fb,t,a,b):
    "the two halves are torn apart, the city lies behind"
    e=ei(a,b,t);d=int(1500*e);A_=np.asarray(fa(t),f32);B=np.asarray(fb(t),f32);look();m=seam();L=np.zeros_like(A_);wL=np.zeros((H,W,1),f32);
    if d<=0:return A_
    F=B*(.4+.6*e);wL[:,:W-d]=(1-m)[:,d:];L[:,:W-d]=A_[:,d:];F=F*(1-wL)+L*wL;wR=np.zeros((H,W,1),f32);R=np.zeros_like(A_);wR[:,d:]=m[:,:W-d];R[:,d:]=A_[:,:W-d];return F*(1-wR)+R*wR
apart.port=12
def c25(t):
    f=rt(t,48.4,51.2,5962,6011);q=int(round(f*8));z,dx,cy,_=jz(t,((0,1.03,0,404),(49.15,1.14,0,400),(49.83,1.03,0,404),(50.54,1.24,0,400)));F=lay_full(ctw(q//8,q%8),1080/808*z,960,cy,hand(t,.8));shade_top(F,.5);shade_bot(F,.7,420);write(F,'***',430,250,470,t,48.72,99,col=WHT,side=BLK,depth=15);red(F,'***',1250,250,900,t,49.10,99,side=WHT*.95,depth=16);jp(F,'***',960,640,860,t,49.76,50.40,WHT,RED)
    k=gp(t,9.)*(t>49.72)
    if k>.08:
        r=np.random.default_rng(int(t*12.5));O=F.copy()
        for i in range(9):y=int(r.uniform(0,1000));h=int(r.uniform(16,110));F[y:y+h]=np.roll(O[y:y+h],int(r.uniform(-1,1)*230*k),1)
        l=F.mean(2,keepdims=True);F=F*(1-.55*k)+.55*k*l*A([.2,.1,2.1],f32)
    return F
def c26(t):
    F=dq(t,rt(t,50.8,54.3,265,318),((264,900),(279,825),(290,800),(300,960),(311,1120)),((0,1.02,0,400),(51.72,1.13,0,440),(52.19,1.02,0,400),(52.90,1.20,0,450),(53.61,1.04,0,400)),1.1);shade_bot(F,.7,440);return F
tx9_=tx9_.replace("***","***");DRb=(54.06-23.66,54.44-23.66,54.79-23.66);exec(tx9_)
OL=((lambda F,t:nline(F,[('***',1.56),('***',1.76),('***',2.33),('***',2.55),('***',2.79)],960,960,900,t,3.22)),(lambda F,t:nline(F,[('***',3.30),('***',3.56),('***',3.90),('***',4.14)],960,960,780,t,4.86)),(lambda F,t:nline(F,[('***',4.92),('***',5.24)],960,930,300,t,5.60)),
 (lambda F,t:nline(F,[('***',7.10),('***',7.32),('***',7.55)],960,950,620,t,7.84)),(lambda F,t:nline(F,[('***',7.88),('***',8.08),('***',8.32)],960,930,620,t,8.50)),(lambda F,t:nline(F,[('***',44.04),('***',44.22),('***',44.46)],960,960,620,t,44.70)),(lambda F,t:nline(F,[('***',46.88),('***',47.04)],420,970,300,t,47.55)))
JL=(([('***',17.31),('***',17.72),('***',17.95,1)],18.10,900,170),([('***',18.30),('***',18.68),('***',19.22,1),('***',19.82)],20.18,900,124),([('***',20.30),('***',21.16),('***',21.42,1)],22.24,900,120),([('***',22.36,1),('***',23.00),('***',23.60),('***',23.98,1)],24.50,900,114),([('***',27.12),('***',27.32),('***',27.70,1)],28.10,990,104),
 ([('***',29.98),('***',30.50,1)],31.02,915,124),([('***',50.44),('***',51.18),('***',51.70,1)],52.26,915,122),([('***',52.34,1),('***',52.96)],53.92,915,122),([('***',54.60),('***',55.18,1)],56.10,905,78,500))
S=[(0,c0,None,0,0),(T(2.25),c1,into(at('hul',.4325,.366,True),43,24,34),.86,.02),(T(3.77),c2,'whip',.14,.06),(T(5.56),b2,rise,.38,.0),(T(7.08),c4,'whip-',.14,.06),(T(7.92),c5,'zoom',.14,.06),(T(9.38),c6,'smk',.34,.12),(T(11.34),c7,'whip',.14,.06),(T(12.86),c8,'spin',.20,.10),(T(15.1),c9,None,0,0),(T(17.02),c10,'smk',.30,.10),
 (T(18.89),c11,into(tl,46,46,24,'red'),.34,.04),(T(20.78),c12,'whipv',.12,.06),(T(21.96),c12b,'zoom',.10,.06),(T(22.60),b5,'carw:rx',.28,.28),(T(24.54),b6,slices((23.85,24.21,24.50)),.86,.14),(T(26.45),b7,match,.14,.04),(T(28.33),c16,'fld2',.40,.08),(T(30.90),flat(c17),None,0,0),(T(32.0),flat(v16),sink,.30,.14),(T(34.03),b10,through(gemp,74,74,13,GEM),.62,.03),
 (T(35.90),c19,band,.36,.03),(T(37.78),c20,lift_,.20,.05),(T(41.52),c21,'carw:evo',.24,.24),(T(43.44),c22,bloom,.28,.18),(T(45.33),c23,'whip',.16,.06),(T(47.27),c24,vs,.52,.20),(T(48.67),c25,apart,.24,.02),(T(51.03),c26,'smk',.32,.16),(T(54.2),n11,strips((54.06,54.44,54.76)),.34,.80)]+[s for s in S0_ if s[0]>118]
BL=[(n*BE-a,n*BE+b,(lambda q:8 if q==1 else q)(getattr(k,'port',5))) for n,f,k,a,b in S if callable(k)]+[(.0,.95,4),(5.54,5.96,6),(16.96,18.9,4),(18.17,18.55,5),(26.45,27.0,3),(35.9,37.6,2),(38.6,39.8,10),(43.6,45.2,3),(46.9,48.3,3),(54.0,55.3,3),(56.09,56.69,6),(57.57,59.1,7)]
_f=_f.replace("d=-1 if k.endswith('-')","d=0\n        if callable(k):return k(*p)\n        d=-1 if k.endswith('-')")
_f=_f.replace("p=(g,f,t,T0-a,T0+b);d=0","p=(g,f,t,T0-a,T0+b)")
i_=_f.index('    for a,b,k in(')
_f=_f[:i_]+"    for a,b,k in BL:"+_f[_f.index('\n        if a<=t<b:m=k'):]
assert _f.count('for j in range(m))/m;')==1;_f=_f.replace('for j in range(m))/m;','for j in range(m))/m;F=soft(np.asarray(F,f32),m);')

exec(_f.replace('b=1+.008*bt(t,9.)','b=1.'))
film0=film
def film(t):
    F=np.asarray(film0(t),f32);look()
    if t<56.2:
        k=gp(t,10.);i=int(np.searchsorted(HA,t+1e-6))-1
        if k>.03 and i>=0:
            d=(1,-1)[i%2];a=d*.007*k*(HW[i]>.8);z=1+.042*k+abs(a)*.6;c,n=math.cos(a)*z,math.sin(a)*z;F=cv2.warpAffine(F,f32([[c,-n,960-c*960+n*540],[n,c,540-n*960-c*540]]),(W,H),borderMode=cv2.BORDER_REPLICATE)*(1+.07*k)
        else:F=F.copy()
    for p,t1,y,z,*x in JL:
        if p[0][1]-.1<t<t1+.2:jl(F,p,x[0] if x else 960,y,z,t,t1)
    for o in OL:o(F,t)
    return F
if __name__=='__main__':
    if _a[1]=='s':
        for a in map(float,_a[2:]):cv2.imwrite(f'td8/st/{a:06.3f}.jpg',frame(int(round(a*FPS))),[1,92])
    else:
        a,b=int(_a[2]),min(N,int(_a[3]));p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -crf 13 -pix_fmt yuv420p td8/r/x{a:04d}.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(a,b):p.stdin.write(frame(n).tobytes())
        p.stdin.close();p.wait();os.rename(f'td8/r/x{a:04d}.mp4',f'td8/r/r{a:04d}.mp4')
