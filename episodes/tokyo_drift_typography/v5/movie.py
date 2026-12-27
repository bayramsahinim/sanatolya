"The song runs on to the end of the rap. The drifts are played whole, from the first slide to the smoke, and the smoke or the car itself brings the next picture"
import sys
_b=open('td2/movie.py').read();_b=_b[:_b.index('S=[(0,s1,None,0,0)')];_bb=sys.argv;exec(_b);_a=_bb
_np2=npy
@lru_cache(None)
def npy(k):
    import os
    return np.load(f'td3/p/{k}.npy').astype(f32) if os.path.exists(f'td3/p/{k}.npy') else _np2(k)
_pic=pic
@lru_cache(None)
def pic(k):
    import os
    return np.load(f'td3/p/{k}.npy').astype(f32)[...,:3].copy() if os.path.exists(f'td3/p/{k}.npy') else _pic(k)
@lru_cache(7)
def nig(i):return cv2.imread(f'td3/g/{i:05d}.jpg')
@lru_cache(3)
def flow(i):
    a,b=(cv2.cvtColor(cv2.resize(nig(k),(960,400),interpolation=3),cv2.COLOR_BGR2GRAY) for k in(i,i+1));D_=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    return [cv2.resize(cv2.GaussianBlur(D_.calc(p,q,None),(0,0),2.),(1920,800))*2 for p,q in((a,b),(b,a))]
_gy,_gx=np.mgrid[0:800,0:1920].astype(np.float32)
@lru_cache(4)
def tween(i,k):
    "the picture between two frames, worked out from the movement"
    k/=8.
    if k==0:return nig(i).astype(f32)/255
    f,g=flow(i);a=cv2.remap(nig(i),_gx-f[...,0]*k,_gy-f[...,1]*k,1,borderMode=cv2.BORDER_REPLICATE).astype(f32);b=cv2.remap(nig(i+1),_gx-g[...,0]*(1-k),_gy-g[...,1]*(1-k),1,borderMode=cv2.BORDER_REPLICATE).astype(f32);return (a*(1-k)+b*k)/255
def dk(t,keys,path,z=1.02,sh=1.,cy=400,push=0.):
    "a whole drift: keys = (time, frame of the clip); fast in, slow where it slides, fast out"
    f=float(np.interp(t,[k[0] for k in keys],[k[1] for k in keys]));q=int(round(f*8));i,k=q//8,q%8
    if i>=keys[-1][1]:i,k=keys[-1][1],0
    cx=float(np.interp(f,[p[0] for p in path],[p[1] for p in path]));z=z+.018*bt(t,7.)+push*(t-keys[0][0]);s=1.35*z;g=W/2/s;v=min(max(cy,H/2/s),800-H/2/s);return lay_full(tween(i,k),s,min(max(cx,g),1920-g),v,hand(t,sh))
# ---------------------------------------------------------------- the drifts
def g1(t):
    F=dk(t,((1.9,264),(2.7,284),(3.6,304),(4.25,319)),((264,900),(279,825),(290,800),(300,960),(311,1120)));nline(F,[('*',2.30),('*',2.55),('*',2.85)],960,930,620,t,3.20);nline(F,[('*',3.24),('*',3.60),('*',3.86),('*',4.10)],960,930,900,t,5.);return F
def g2(t):
    F=dk(t,((7.9,1387),(9.2,1411)),((1385,935),(1392,900),(1410,880)));shade_top(F,.5);nline(F,[('*',7.80),('*',8.08),('*',8.32)],400,170,560,t,8.95);write(F,'*',1480,300,560,t,8.54,9.3,col=RED,side=WHT*.95,depth=15);return F
CP=((2889,760),(2904,790),(2912,860),(2924,960),(2976,1000),(2990,1020),(3004,1040),(3019,1060))
def g3(t):
    F=dk(t,((8.8,2891),(9.9,2922),(10.9,2958),(11.35,2976),(13.45,3018)),CP);smoke(F,(1560,820),t,11.1,13.4,vx=330,vy=-130,rate=20,size=440,life=.9,op=.45);shade_top(F,.45*(1-ss(10.6,10.9,t)))
    write(F,'*',430,190,560,t,8.92,10.7,col=WHT,side=BLK,depth=13);nline(F,[('*',9.22)],850,220,95,t,10.7);red(F,'*',1390,190,840,t,9.52,10.7,side=WHT*.9,depth=15)
    for t0,x,y,a,d in((11.38,360,150,-.05,-700),(12.02,960,165,.03,700),(12.50,1560,150,-.03,700)):drift(F,x,y,520,t,t0,12.80,a,fr=d)
    write(F,'*',430,190,560,t,12.86,99,col=BLK,side=WHT,depth=13);return F
AP=((1856,740),(1942,740),(1951,790),(1967,770),(1983,960),(1998,980))
def g4(t):
    F=dk(t,((13.05,1862),(14.2,1906),(15.0,1938),(16.3,1972),(17.15,1998)),AP);shade_top(F,.5);write(F,'*',430,190,560,t,12.86,14.6,col=WHT,side=BLK,depth=13);nline(F,[('*',13.08)],850,220,95,t,14.6);red(F,'*',1390,190,840,t,13.30,14.6,side=WHT*.9,depth=14)
    for t0,x,y,a,d in((15.10,360,150,-.05,-700),(15.78,960,165,.03,700),(16.26,1560,150,-.03,700)):drift(F,x,y,520,t,t0,99,a,fr=d,side=WHT*.9)
    return F
def g5(t):return dk(t,((20.1,409),(21.55,424),(22.05,433),(22.5,452)),((409,1050),(416,1125),(422,1110),(430,1000),(456,960)))
def g6(t):return dk(t,((27.9,6519),(29.45,6544)),((6519,900),(6530,760),(6544,711)))
def g7(t):
    F=dk(t,((40.0,1826),(41.35,1853)),((1826,1250),(1836,1190),(1842,1000),(1853,960)));shade_top(F,.6);nline(F,[(a,q+D3) for a,q in(('*',1.52),('*',1.72),('*',2.30),('*',2.55),('*',2.85))],620,130,980,t,41.2);return F
def g8(t):
    F=dk(t,((41.0,5543),(42.7,5590)),((5542,960),(5580,1080)));F*=.85;nline(F,[(a,q+D3) for a,q in(('*',3.24),('*',3.60),('*',3.86),('*',4.10))],960,860,820,t,42.6);red(F,'*',960,520,1250,t,42.18,42.7,side=WHT*.95,depth=17);jp(F,'*',1690,190,330,t,42.24,42.7,WHT,BLK);return F
def g9(t):
    F=dk(t,((47.8,4916),(48.4,4936),(49.6,4957),(50.75,4977)),((4914,711),(4933,711),(4945,880),(4951,800),(4957,711),(4963,745),(4970,1045),(4983,1209)));shade_top(F,.5)
    for t0,x,y,a,d in((49.18,360,150,-.05,-700),(49.82,960,165,.03,700),(50.12,1560,150,-.03,700)):drift(F,x,y,520,t,t0,99,a,fr=d,side=WHT*.9)
    return F
def g10(t):
    F=dk(t,((50.3,2622),(51.2,2648),(52.2,2676)),((2618,980),(2636,1040),(2651,1020),(2664,1110),(2677,1150)));shade_top(F,.6);write(F,'*',430,190,560,t,50.66,99,col=WHT,side=BLK,depth=13);nline(F,[('*',50.88)],850,220,95,t,99);red(F,'*',1390,190,840,t,51.10,99,side=WHT*.9,depth=14);return F
# ---------------------------------------------------------------- the new photographs
def p1(t):
    F,_=pho('civ',t,30.1,1.02,.05,.5,.37,sh=.3);shade_bot(F,.75,400);nline(F,[('*',29.10),('*',29.25),('*',29.37),('*',29.57),('*',29.80)],960,930,980,t,99);return F
def p2(t):
    "three on one stage, one for each letter"
    F=full(BLK);w=W//3
    for j,(k,cx,cy,T0,l) in enumerate((('s2c',.5,.38,31.00,'*'),('pnk',.50,.36,31.18,'*'),('r32',.60,.45,31.36,'*'))):
        e=1-eo(T0-.12,T0+.12,t)
        if e>=1:continue
        x=pic(k);h,ww=x.shape[:2];z=max(w/ww,H/h)*(1.04+.05*(t-30.8)+.02*bt(t));u=min(max(cx*ww,w/2/z),ww-w/2/z);v=min(max(cy*h,H/2/z),h-H/2/z);I=cv2.warpAffine(x,f32([[z,0,w/2-u*z],[0,z,H/2-v*z]]),(w,H),flags=cv2.INTER_LINEAR if z>.8 else cv2.INTER_AREA);o=int(e*H)*(1 if j%2 else -1);a,b=max(0,o),min(H,H+o);F[a:b,j*w+(3 if j else 0):(j+1)*w-(3 if j<2 else 0)]=I[a-o:b-o,(3 if j else 0):w-(3 if j<2 else 0)]
    shade_bot(F,.93,560)
    for j,(l,T0) in enumerate((('*',31.02),('*',31.20),('*',31.38))):write(F,l,w*(j+.5),860,(250,105,215)[j],t,T0,99,col=RED,side=WHT*.95,depth=14)
    return F
def p3(t):
    F,_=pho('s2a',t,44.8,1.02,.05,.5,.52,sh=.3);shade_top(F,.6);nline(F,[(a,q+D3) for a,q in(('*',7.12),('*',7.38),('*',7.55))],430,140,640,t,46.);return F
def p4(t):
    F,_=pho('s2b',t,37.25,1.04,.10,.5,.34,sh=.4);shade_bot(F,.6,420);me(F,'*',t,37.36,1230,880,860,WHT,BLK);return F
def p5(t):
    F,_=pho('dr',t,36.3,1.02,.10,.547,.47,sh=1.6);l=F.mean(2,keepdims=True);F=l*A([.16,.10,1.15],f32)+np.clip(l-.55,0,1)*1.2;me(F,'*',t,36.40,960,880,1000,WHT,BLK);return F
v20,v22=p5,p4
def go(t):return s13(t-D2)
_s=open('td/movie.py').read();_s=_s[_s.index('def s6(t):'):];_s=_s[:_s.index('return F')+8].replace('def s6','def s6b').replace('y=600+','y=672+').replace('shad(F,x,892','shad(F,x,948').replace('(x+650,850)','(x+620,908)').replace('(x+60,870)','(x+60,925)').replace('.90*(1+','.86*(1+').replace('sun(F,1010,660','sun(F,1010,700');exec(_s)
def evo2(t):return s6b(t-D3)
N=1547;SH=4*BE
def gl(F,w,x,y,wid,t,t0,t1,d,**k):drift(F,x,y,wid,t,t0,t1,k.pop('a',0.),fr=d,txt=w,**k)
# ---------------------------------------------------------------- the opening: one car, one shot
def hkp(t):
    "where the lit lamp of the RX-7 is, how large and how turned the car is"
    e=math.exp(-2.6*t);return P1[0]+75-52*t+560*e*math.cos(2.0*t)+3*math.sin(t*41),P1[1]-10*e+4*math.sin(t*31)+2*math.sin(t*53),S1*(1+.95*math.exp(-3.4*t))*(1+.035*t+.04*ss(1.3,2.3,t)),-.085*e*math.cos(3.1*t)+.012*math.sin(t*2.3)*ss(.5,1.2,t)
def h1(t):
    F=room();x,y,s,a=hkp(t);r=eo(1.36,1.80,t);r>.01 and sun(F,1180,mix(610,455,r),400*r*(1+.025*bt(t)))
    gl(F,'*',470,mix(190,-330,ei(1.34,1.52,t)),800,t,.44,9,-900,a=-.03,col=BLK,side=RED);gl(F,'Drift',1410,mix(205,-330,ei(1.38,1.56,t)),800,t,.90,9,900,a=.03,col=RED,side=BLK)
    c,n=math.cos(a)*s,math.sin(a)*s;pt=lambda u,v:(x+c*(u-HL[0])-n*(v-HL[1]),y+n*(u-HL[0])+c*(v-HL[1]));g=pt(1180,1085);shad(F,g[0],g[1]+8,1010*s,64*s,.75)
    def w(e):
        x,y,s,a=hkp(max(0,e));return x+(300-HL[0])*s,y+(1010-HL[1])*s
    smoke(F,w,t,-.8,1.5,vx=-420,vy=-150,rate=26,size=430,life=1.2,op=.7);foto(F,'rx',s,*HL,x,y,a)
    g=.30+.95*bt(t,6.)+.5*bt(t+BE/2,8.)*(t<1.4)+1.1*math.exp(-t*5)
    for h,k in((HL,1.),(HR,.8)):q=pt(*h);flare(F,q[0],q[1],g*k)
    smoke(F,w,t,-.8,1.7,vx=-620,vy=-60,rate=18,size=300,life=.9,op=.55,seed=9);line(F,[('*',1.52),('*',1.72)],330,170,480,t,3.12);return F
# ---------------------------------------------------------------- wheel to wheel: the Skyline
WH['sky']=[(1026,965,113,177)];WHL=(1026,965)
def skp(t):
    "the camera leaves the spinning wheel, runs along the body and goes for the tail lamp"
    k=ss(17.05,18.45,t);k=k*k*(3-2*k)*.5+k*.5;s=mix(1.72,1.0,ss(16.95,18.0,t))+.46*ss(17.9,19.2,t);sw=.060*math.sin(4.1*(t-16.75))*math.exp(-.55*max(0,t-16.75));return mix(WHL[0],TL[0],k),mix(WHL[1],TL[1],k),s,mix(1040,1475,k)+5*math.sin(t*37),mix(800,585,k)+4*math.sin(t*43),sw
def skq(t,u,v):
    a,b,s,x,y,g=skp(t);c,n=math.cos(g)*s,math.sin(g)*s;return x+c*(u-a)-n*(v-b),y+n*(u-a)+c*(v-b)
def sk1(t):
    F=night();b=bt(t,5.);u,v,s,x,y,g=skp(t);x0,y0=skq(t,*TL);d=np.hypot(wx()-x0,wy()-y0);F+=(np.exp(-d/480)*.22*(.55+.75*b))[...,None]*A([.12,.08,1.],f32)
    for j in range(16):
        r=np.random.default_rng(j+3);yy=r.uniform(40,760);L=r.uniform(300,900);X=(r.uniform(0,3400)+2900*r.uniform(.6,1.4)*(t-16))%3600-900;m=np.exp(-((wy()-yy)/r.uniform(3,9))**2)*np.clip((wx()-X)/L,0,1)*(wx()<X+L)*r.uniform(.10,.34);F+=m[...,None]*(A([.12,.08,1.],f32) if j%3 else A([1,1,1.],f32))
    p=lambda e:(skq(e,1060,1160)[0],min(1050,skq(e,1060,1160)[1]));smoke(F,p,t,16.2,19.2,vx=760,vy=-240,rate=24,size=520,life=1.1,op=.62,gain=.62)
    foto(F,'sky',s,u,v,x,y,g,phi=PH(t,30.),arc=1.6,gain=.70+.14*b)
    for a,c,r in((1639,622,1.),(1752,630,.8),(2094,630,1.)):
        X,Y=skq(t,a,c);z=s/.93;e=np.hypot(wx()-X,(wy()-Y)/1.18)/z;F+=((np.exp(-(e/40)**2)*.35+np.exp(-np.abs(e-46)/9)*.75+np.exp(-e/130)*.33)*(.55+.75*b)*r)[...,None]*A([.10,.06,1.],f32)
    smoke(F,p,t,16.2,19.2,vx=980,vy=-90,rate=26,size=330,life=.75,op=.60,gain=.80,seed=5);smoke(F,lambda e:skq(e,980,1130),t,16.2,17.5,vx=-260,vy=-60,rate=12,size=260,life=.8,op=.4,gain=.7,seed=8)
    if C.z==1.:jp(F,'*',470,120,720,t,17.31,18.60,WHT,BLK)
    return F
# ---------------------------------------------------------------- the rap goes on
ln9_=lambda F,p,x,y,w,t,t1=99:nline(F,p,x,y,w,t,t1)
def n1(t):
    F=dk(t,((39.0,4916),(39.6,4934),(40.7,4955),(41.95,4977)),((4914,711),(4933,711),(4945,880),(4951,800),(4957,711),(4963,745),(4970,1045),(4983,1209)));shade_top(F,.5);ln9_(F,[('*',39.55),('*',39.94),('want',40.22),('no',40.38)],480,130,760,t);red(F,'Problem',1390,170,860,t,40.66,99,side=WHT*.9,depth=15);return F
def n2(t):
    F=dk(t,((41.3,2622),(42.5,2650),(43.65,2677)),((2618,980),(2636,1040),(2651,1020),(2664,1110),(2677,1150)));shade_top(F,.6);ln9_(F,[('*',41.50),('*',42.00)],330,140,460,t);red(F,'*',1235,170,1180,t,42.34,99,side=WHT*.9,depth=15);return F
def n3(t):
    q=max(0,t-43.94);k=1.+2.6*math.exp(-1.6*(q%(2*BE)))*(t>43.94);F,(s,u,v)=pho('r34',t,43.3,1.05,.07,.5,.52,sh=k);w=1;b=bt(t,5.)
    for (px,py),g in(((795,248),1.),((822,243),.8),((760,252),.6)):
        X=((px-404)*2024/752-u)*s+960;Y=(py*1504/560-v)*s+540;flare(F,X,Y,(.35+1.0*b)*g,24,420)
    F+=(np.exp(-(np.hypot((wx()-1080)/700,(wy()-880)/170))**2)*(.22+.45*b))[...,None]*A([.1,.05,1.],f32);shade_top(F,.5);ln9_(F,[('*',43.44),('*',43.72)],420,150,500,t);o=11*math.exp(-1.2*q)*(t>43.94);write(F,'*',1260+o*math.sin(t*61),200+o*math.sin(t*47+1),900,t,43.94,99,col=RED,side=WHT*.95,depth=16);return F
def n4(t):
    F,_=pho('s2a',t,44.7,1.02,.05,.5,.52,sh=.3);shade_top(F,.6);ln9_(F,[('*',44.92),('*',45.16)],430,150,620,t);return F
tc9_=_b[_b.index('def c10(t):'):];tc9_=tc9_[:tc9_.index('return F')+8].replace('def c10','def c10b').replace('KN(110)','KN(97.9)').replace(',54,',',48.4,');exec(tc9_)
def n5(t):
    F=c10b(t);write(F,'*',960,150,1120,t,46.30,99,col=BLK,side=WHT,depth=15);return F
def n6(t):
    F=dk(t,((47.7,5543),(49.75,5592)),((5542,960),(5580,1080)));F*=.9;jp(F,'*',1660,200,400,t,48.19,99,RED,WHT);return F
def n7(t):
    F=ck(t,49.5,1240,1262,[(1240,960)],1.05,1.05,sh=3.2);k=.3+.8*bt(t,5.);F+=(np.exp(-(np.hypot(gx_-960,gy_-540)/700)**2)*.12*k)[...,None]*A([.1,.05,1.],f32);return F
def n8(t):return dk(t,((50.3,1826),(51.95,1853)),((1826,1250),(1836,1190),(1842,1000),(1853,960)))
def n9(t):F,_=pho('cpl',t,51.6,1.04,.06,.5,.55,sh=.3);return F
_i=_s.index("    blk(F,'*'");exec((_s[:_i]+_s[_s.index('    shad(F,x,948'):]).replace('def s6b','def s6c').replace('sun(F,1010,700','sun(F,1010,560').replace('y=672+','y=600+').replace('948','876').replace('908','836').replace('925','853').replace('.86*(1+','.98*(1+'))
def n10(t):return s6c(t-43.6)
tx9_=open('td/movie.py').read();tx9_=tx9_[tx9_.index('def lane(j,t):'):];tx9_=tx9_[:tx9_.index('def lanes(t)')]
tx9_=tx9_.replace('def lane(','def lane2(').replace('x0=1500 if d<0 else 420','x0=1440 if d<0 else 520').replace('wxp=600 if d<0 else 1330','wxp=(500,1420,520)[j]').replace('evo=(.52,','mus=(.38,1200,700),evo=(.52,').replace('DR[j]','DRb[j]').replace("w=('*','*','*')[j]","w=''").replace('if t<hit:','if False:').replace('drift(F,wxp,535,720,','drift(F,wxp,535,(560,330,760)[j],').replace("side=(BLK,BLK,WHT*.9)[j])","side=(BLK,BLK,WHT*.9)[j],txt=('*','Go','*')[j])")
DRb=(30.22,30.64,30.96);LN=((27.95,'evo',WHT,-1),)+tuple(LN[1:]);exec(tx9_)
def n11(t):
    q=t-53.88+30.22;F=full(WHT)
    for j in range(3):
        P=lane2(j,q)[360:720];y=j*360;F[y:y+360]=P
    for j in(1,2):F[j*360-3:j*360+3]=BLK if j==2 else WHT
    b=1+.03*bt(t);return cv2.warpAffine(F.astype(f32),f32([[b,0,960*(1-b)],[0,b,540*(1-b)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
# ---------------------------------------------------------------- the people: they stand in front of the words
pic4_=pic
@lru_cache(None)
def pic(k):
    f=f'td5/p/{k}.npy';return np.load(f).astype(f32)[...,:3].copy() if os.path.exists(f) else pic4_(k)
@lru_cache(None)
def fgp(k):
    x=pic(k);h,w=x.shape[:2];m=cv2.resize(cv2.imread(f'td5/ph/{k}_m.png',0),(w,h),interpolation=cv2.INTER_LINEAR).astype(f32)/255;m=np.clip((m-.12)/.72,0,1);X=np.average(np.arange(w),weights=m.sum(0)+1e-6);return np.dstack([x,m]),float(X)
def pf(k,t,t0,z0,z1,cx,cy,dx=0.,dy=0.,sh=.35,txt=None,par=.05):
    "photograph with depth: background, words, then the person, who comes a little nearer"
    F,(s,u,v)=pho(k,t,t0,z0,z1,cx,cy,dx,dy,sh=sh)
    if txt is not None:txt(F)
    q,X=fgp(k);h=q.shape[0];a=s*C.z;b=a*(1.004+par*max(0,t-t0));o=hand(t,sh);px,py=960*C.z+C.x+o[0]+(X-u)*a,540*C.z+C.y+o[1]+(h-v)*a;put(F,q,A([[b,0,px-X*b],[0,b,py-h*b]]));return F
npy4_=npy
@lru_cache(None)
def npy(k):
    if k!='por':return npy4_(k)
    q=fgp('por')[0].copy();h,w=q.shape[:2];x=np.arange(w,dtype=f32)[None];d=np.minimum(x,w-1-x)/w;y=np.arange(h,dtype=f32)[:,None]/h;k_=np.clip(d/.07,0,1)*np.ones_like(y);q[...,3]*=k_*k_*(3-2*k_);return q
def hkp(t):
    "where the lit lamp of the RX-7 is: it slides in under the portrait"
    q=max(0,t-.84);e=math.exp(-5.2*q);return 1130+38*q-1950*e+3*math.sin(t*41),884+4*math.sin(t*31)+2*math.sin(t*53),.525*(1+.05*q),.075*math.exp(-3.2*q)*math.cos(6*q)
def h1(t):
    F=room();e=math.exp(-5.4*t*t/(t+.13));z=.40*(1+2.35*e)*(1+.022*t)*(1+.016*bt(t,6.));sun(F,960,440,425*eo(.40,.66,t)*(1+.03*bt(t)))
    gl(F,'*',345,mix(255,-330,ei(1.36,1.54,t)),570,t,.44,9,-900,a=-.04,col=BLK,side=RED);gl(F,'Drift',1600,mix(255,-330,ei(1.38,1.56,t)),540,t,.90,9,900,a=.04,col=RED,side=BLK)
    foto(F,'por',z,1126,1220,960,540-118*(1-e));x,y,s,a=hkp(t)
    for sd in(-1,1):smoke(F,(960+sd*470,1010),t,-.5,2.3,vx=sd*60,vy=-70,rate=13,size=400,life=1.5,op=.75*ss(.05,.45,t),gain=1.08,seed=20+sd)
    if t>.80:
        w=lambda e:(hkp(e)[0]+(300-HL[0])*s,hkp(e)[1]+(1000-HL[1])*s);c,n=math.cos(a)*s,math.sin(a)*s;pt=lambda u,v:(x+c*(u-HL[0])-n*(v-HL[1]),y+n*(u-HL[0])+c*(v-HL[1]))
        smoke(F,lambda e:(w(e)[0]+420,w(e)[1]-60),t,.86,2.3,vx=-160,vy=-170,rate=26,size=430,life=1.1,op=.62);g=pt(1180,1085);shad(F,g[0],g[1]+4,1010*s,64*s,.75);foto(F,'rx',s,*HL,x,y,a);k_=.35+.95*bt(t,6.)+1.3*math.exp(-abs(t-1.05)*5)
        for h,k in((HL,1.),(HR,.8)):q=pt(*h);flare(F,q[0],q[1],k_*k,22,300)
        smoke(F,w,t,.84,2.3,vx=-620,vy=-60,rate=24,size=280,life=.8,op=.6,seed=9)
    line(F,[('*',1.52),('*',1.72)],330,170,480,t,3.12);return F
def s5(t):
    F=pf('poi',t,7.0,1.03,.06,.5,.46,txt=None)
    shade_top(F,.5);nline(F,[('*',7.12),('*',7.38),('*',7.55)],400,140,600,t,8.9);nline(F,[('*',7.80)],1560,140,150,t,8.9);k=ss(7.08,7.52,t)
    if k<1:doors(F,t,1.,k)
    return F
def v6(t):
    x=pic('akh');h,w=x.shape[:2];z=W/w*(1.03+.03*bt(t));e=ss(22.25,22.98,t);F=lay_full(x,z*(1.12-.10*e),w/2,mix(.40,.738,e)*h,hand(t,.4));shade_top(F,.35);jp(F,'*',960,190,760,t,22.71,23.3,RED,WHT*.95);return F
def v9(t):return pf('drf',t,24.4,1.012,.05,.5,.578,sh=.6,txt=lambda F:(shade_top(F,.5),red(F,'*',960,165,800,t,24.62,25.6,side=WHT*.95,depth=15)),par=.03)
def v17a(t):
    e=ss(33.4,34.5,t);x=pic('sup');h,w=x.shape[:2];o=[0]
    def tx(F):notes(F,t,33.35,0,15,True);notes(F,t,33.8,40,47,False)
    F=pf('sup',t,33.4,mix(1.22,1.02,e),0,.5,mix(.70,.365,e),txt=tx,par=.02);shade_bot(F,.5,340);nline(F,[('*',33.85),('*',34.23),('*',34.41)],370,920,560,t,99);red(F,'*',1210,890,960,t,34.55,99,side=WHT,depth=17);return F
def v17(t):
    F=pf('smi',t,34.9,1.03,.07,.5,.33,txt=lambda F:(notes(F,t,33.9,0,18,True),notes(F,t,33.9,40,47,False)));shade_bot(F,.5,300);nline(F,[('*',34.74),('*',35.02)],960,960,860,t,99);return F
def v19(t):
    F=pf('kan',t,35.8,1.02,.08,.5,.47);me(F,'*',t,35.92,960,970,860,WHT,BLK);return F
def v21(t):return pf('lift',t,36.7,1.03,.09,.5,.40,txt=lambda F:me(F,'*',t,36.86,968,215,720,WHT,BLK))
def n4(t):
    F=pf('han',t,44.7,1.03,.06,.5,.40);shade_bot(F,.6,360);ln9_(F,[('*',44.92),('*',45.16)],960,950,680,t);return F
def n5(t):
    F=pf('fin',t,46.0,1.02,.08,.5,.45,sh=1.1);shade_bot(F,.55,330);write(F,'*',960,930,1150,t,46.30,99,col=RED,side=WHT,depth=15);return F
def n5b(t):F,_=pho('s2a',t,47.1,1.02,.08,.5,.52,sh=.3);return F
def n6(t):
    F=dk(t,((47.85,5545),(49.75,5592)),((5542,960),(5580,1080)));F*=.9;jp(F,'*',1660,200,400,t,48.19,99,RED,WHT);return F
def hulz(t):x=pic('hul');h,w=x.shape[:2];s=W/w*(1.03+.12*(t-49.4));return s,w*.5,h*.365
def hulp(t):s,u,v=hulz(t);return (610-u)*s+960,(512-v)*s+540
def n7(t):s,u,v=hulz(t);return lay_full(pic('hul'),s,u,v)
def lens(fa,fb,t,a,b):
    "through the dark glass"
    s=hulz(t)[0];F,I,d,u,z,cx,cy=nest(fa,fb,t,a,b,*hulp(t),52*s,24*s,30.);m=(np.clip((1-d)*5,0,1)*ss(.10,.50,u))[...,None];return F*(1-m)+I*m
def n8(t):return dk(t,((50.25,1826),(51.95,1853)),((1826,1250),(1836,1190),(1842,1000),(1853,960)))
def n9(t):return pf('duo',t,51.6,1.03,.07,.5,.44)
def n10(t):return pf('gun',t,52.5,1.02,.13,.5,.47,sh=1.2,par=.10)
lanes=lambda q:n11(q+D2+SH)
def n12(t):return last(t-D2-SH)
def v24(t):return shut(v23(t) if t<39.2 else n1(t),t)
S=[(0,h1,None,0,0),(4.9,g1,'nest1',.32,.30),(8.7,s2,'zoom',.16,.20),(9.8,lambda t:s2x(t) if t<5.16 else s3(t),None,0,0),(14.8,lambda t:s3(t) if t<7.0 else s5(t),None,0,0),(17,g2,'spin',.16,.22),(19,g3,'zoom',.16,.20),(28,g4,'smk',.34,.30),(35.9,sk1,'smk',.36,.30),
 (40,v2,'nest2',.36,.34),(43,g5,'spin-',.16,.22),(47.2,v6,'zoom',.15,.19),(49,v7,'whip',.15,.2),(51,v8,'spin',.15,.2),(52,v9,'whip-',.16,.2),(54,v10,'sun',.22,.10),(55.6,v11,'whipv-',.15,.18),(58,v12,'spin',.15,.22),(59.5,g6,'whip',.16,.2),(62,v14,'smk',.22,.22),(64,p1,'whip',.16,.2),(65.5,p2,'whipv',.13,.13),(67,v16,'fld2',.24,.24),(71,v17a,'whipv',.16,.22),(74.3,v17,'whip',.12,.14),
 (76,v19,'whip-',.16,.18),(77,v20,'zoom',.12,.15),(78,v21,'spin-',.13,.16),(79,v22,'zoom',.12,.15),(80,v23,'whip',.12,.12),(81.2,v24,None,0,0),(84,n1,None,0,0),(88,n2,'smk',.24,.24),(91.9,n3,'spin',.15,.18),(95,n4,'whip',.16,.2),(97.9,n5,'whip-',.16,.2),(100,n5b,'zoom',.14,.18),(101.7,n6,'spin-',.15,.2),(104.9,n7,'whip',.15,.2),(106.9,n8,'lens',.36,.30),(109.6,n9,'smk',.22,.22),(111.6,n10,'whip',.15,.2),(113.7,n11,'whipv',.13,.13),(118.8,n12,None,0,0)]
_f=open('td2/movie.py').read();_f=_f[_f.rindex('\ndef film(t):'):_f.rindex("\nif __name__=='__main__'")]
_f=_f.replace("        if q[:4]=='carw'","        if q=='smk':return smk(*p)\n        if q=='lens':return lens(*p)\n        if q[:4]=='carw'").replace('(1.98,2.64,8)','(1.98,2.62,8)')
_f=_f.replace("lnest(*p,P1[0],P1[1])","lnest(*p,*hkp(t)[:2],33,28)").replace("lnest(*p,TL[0]*SK[0]+SK[1],TL[1]*SK[0]+SK[2],50,58,22.,True)","lnest(*p,*skq(t,*TL),50*skp(t)[2]/.93,58*skp(t)[2]/.93,22.,True)")
_f=_f[:_f.index('((1.98,2.64,8)') if '((1.98,2.64,8)' in _f else _f.index('((1.98,2.62,8)')]+'((0,.06,1),(.06,.6,8),(.84,1.3,12),(50.14,50.82,7),(1.98,2.62,8),(4.84,5.18,4),(6.08,6.5,4),(7.08,7.54,8),(16.9,18.5,3),(18.5,19.3,8),(38.4,38.7,5),(39.2,39.64,3),(26.2,27.5,3),(43.9,44.8,3),(46.0,47.0,3),(51.9,53.6,3),(53.8,55.2,3),(56.09,56.69,6),(57.57,59.1,7)):'+_f[_f.index('\n        if a<=t<b:m=k'):]
_f=_f.replace('t<54.2 else t-D2','t<54.2+SH else t-D2-SH')
def smk(fa,fb,t,a,b):
    "the smoke of the tyres rolls over the picture; when it opens, it is the next drift"
    u=cl((t-a)/(b-a));A_,B=fa(t),fb(t);look()
    def wind(seed,s,l):
        n=fbm(H//2,W,seed,s);n=cv2.resize(cv2.blur(n,(l,3)),(W*2,H),interpolation=cv2.INTER_CUBIC);return (n-n.min())/(n.max()-n.min())
    n=once('smk',lambda:wind(77,300,61));m=once('smk2',lambda:wind(78,90,31));o=int(1100*u);o2=int(1700*u);n_=.66*n[:,o:o+W]+.34*m[:,o2//2:o2//2+W];e=n_*.62+np.clip(gx_/W,0,1)*.38
    sm3=lambda q:q*q*(3-2*q);k=sm3(np.clip((u*2.5-e*1.1)*2.1,0,1));k2=sm3(np.clip(((u-.30)*2.5-e*1.1)*2.1,0,1));g=np.clip(k*(1-k2)*1.25,0,1)[...,None]*.94;sm=(.50+.50*n_)[...,None]*A([1.,.99,.985],f32);F=A_*(1-k2[...,None])+B*k2[...,None];return F*(1-g)+sm*g
exec(_f)
if __name__=='__main__':
    if _a[1]=='s':
        for a in map(float,_a[2:]):cv2.imwrite(f'td5/st/{a:05.2f}.jpg',frame(int(round(a*FPS))),[1,92])
    else:
        a,b=int(_a[2]),min(N,int(_a[3]));p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -crf 13 -pix_fmt yuv420p td5/r/x{a:04d}.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(a,b):p.stdin.write(frame(n).tobytes())
        p.stdin.close();p.wait();os.rename(f'td5/r/x{a:04d}.mp4',f'td5/r/r{a:04d}.mp4')
