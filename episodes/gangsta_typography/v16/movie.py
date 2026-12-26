"v16: clean cut-outs; white - through the red word into red - through the black glass into black - through the o back into white"
import sys,re;sys.path[:0]=['g6']
_z=open('g5/movie.py').read();exec(_z[:_z.index("if __name__=='__main__'")].replace("g5/main.mp4","g6/main.mp4").replace('x+=b*g.uniform(.72,1.05)','x+=b*min(.97,g.uniform(.72,1.05))'))
_tex=e11.tex
@lru_cache(10)
def tex6(i):
    f=f'g6/tx/{i:04d}';return np.dstack([cv2.imread(f+'.jpg'),cv2.imread(f+'.png',0)]) if os.path.exists(f+'.png') else _tex(i)
e11.tex=tex6
@lru_cache(8)
def tf(x):
    if x%1==0:return tex6(int(x))
    for d in('g6','g5'):
        p=f'{d}/in/{x:.2f}'
        if os.path.exists(p+'.png'):return np.dstack([cv2.imread(p+'.jpg'),cv2.imread(p+'.png',0)])
    MISS.add(x);return tex6(int(round(x)))
e11.texf=lambda f:tf(float(f))
# ---------------------------------------------------------------- 1. white: close, and moving
def s0(t):
    "the night opens like a door; the wall beside it is white"
    F=room();e=eo(-.04,.50,t);xe=mix(-60,872,e);x=wx();d=np.clip((x-xe)*C.z+.5,0,1)[...,None]
    sh=np.exp(-np.clip(xe-x,0,None)/46)*.30;F*=(1-sh)[...,None]
    r=np.hypot((x-xe-560)/1.1,wy()-330);N_=full(A([.034,.028,.032],f32))+(np.exp(-(r/430)**2)*.13)[...,None]*A([1.,.95,1.],f32);s=1.45*(1+.16*(1-eo(-.1,1.1,t)));shot(N_,0,t,s,mix(470,874,e)-(s/1.45-1)*420,-34-26*t,fl=26,fr=26,rk=.12,rim=.28,shade=0,gain=1.22,rimc=A([.55,.52,.52],f32))
    F=F*(1-d)+N_*d;line(F,[('W25_',.16),('W0_',.28)],425,205,520,t,9.);blk(F,'W1_',430,468,540,t,.62,9.,col=BLK);return F
GX,GY,GW=960,815,1560
def s0_top(F,t):red(F,'W2_',GX,GY,GW,t,.92,9.,depth=16,size=900)
def stroke():
    "the thickest place of the word"
    w=word('W2_',False,900);m=np.uint8(w['m']>.6);d=cv2.distanceTransform(m,cv2.DIST_L2,5);x=np.arange(d.shape[1])/d.shape[1];d=d*np.exp(-((x-.5)/.28)**2)[None];y,x=np.unravel_index(d.argmax(),d.shape);s=GW/(w['w']-60);return GX+(x-w['w']/2)*s,GY+(y-w['h']/2)*s,float(cv2.distanceTransform(m,cv2.DIST_L2,5)[y,x])*s,w,s
D0,D1=1.30,1.74
def dive(t):
    "the letters are windows into the red room; we go through one of them"
    px,py,r,w,s=once('stroke',stroke);u=cl((t-D0)/(D1-D0));u=u*u*(3-2*u);u=u**1.30;Z=1350/r;z=math.exp(math.log(Z)*u);cx,cy=mix(px,960,u),mix(py,540,u)
    look(z**.42,px,py,cx,cy);F=s0(t);look(z,px,py,cx,cy)
    if z<30:red(F,'W2_',GX,GY,GW,t,.92,9.,depth=16,size=900)
    m=np.zeros((H,W),f32);q=warp(w['m'],mat(GX,GY,s,s,0,w['w'],w['h']))
    if q:m[q[1]]=q[0]
    k=max(1.,z*s*.8);m=np.clip((m-.5)*k+.5,0,1) if k>1 else m;zi=1+.55*(1-u)**1.5;look(zi,1300,500,960+(1300-960)*1,500);I=s1(t);look();a=ss(D0+.12,D0+.20,t);I=I*a+RED*(1-a);return F*(1-m[...,None])+I*m[...,None]
# ---------------------------------------------------------------- Eazy: framed so that no side of the clip is ever seen
def fn(src,name,*rep):
    q=re.search(r'^def '+name+r'\(.*?(?=^\S)',src,re.S|re.M)[0]
    for a,b in rep:
        assert a in q,(name,a);q=q.replace(a,b)
    exec(q,globals())
def s5(t,words=True):
    F=room();q=t-11.3;x,y=wx()-1300,wy()-500;r=np.hypot(x,y);th=np.arctan2(y,x);o=(1-ss(11.86,12.2,t))*ss(11.02,11.3,t)
    if o>0:s=np.sin(2*th+13*np.log(r+30)-9*q);m=np.clip(s*np.maximum(r,20)/16+.5,0,1)*np.clip(r/70,0,1)*(1-.55*np.clip(r/1500,0,1));F=F*(1-.19*(m*o)[...,None])+(.19*m*o)[...,None]*RED*.9
    s=1.74*(1+.02*max(0,q));shot(F,5,t,s,1922-720*s,-s*np.interp(t,[10.8,12.95],[150,176]),rk=.15,rim=0,shade=.28)
    if words:
        u=t-11.38;red(F,'W3_',420,520,680,t,11.38,11.86,ang=-.22*math.exp(-max(0,u)*2.2)*math.cos(u*9))
        line(F,[('W24_',11.18)],150,250,105,t,11.80);line(F,[('W4_',11.88)],280,200,320,t,13);blk(F,'W5_',400,470,500,t,12.22,13,depth=12);red(F,'W6_',420,800,660,t,12.52,13)
    return F
fn(_s,'s6',('1.40,-10,-120','1.52,-14,-110'),(',fr=20',',fr=46'),("1190,100,210","1250,100,210"),('sun(F,1440,','sun(F,1500,'),('1440,375,760','1500,375,740'),('1130,605,90','1185,605,90'),("1500,645,680","1555,645,660"),('1470,935,600','1520,935,560'),('1440,235,520','1500,235,500'),('1440,570,640','1500,570,640'))
fn(_s,'s7',('x0,y0,s=685,-130,1.24','x0,y0,s=430,4,1.90'),(',fl=25,fr=25)',')'),(',fl=25,fr=25,rk',',rk'),('rim=.30','rim=0'),("280,170,330","355,150,310"),("290,350,400","355,330,370"),("'W7_',300,590,450","'W7_',350,560,430"),("1000,830,900","1125,250,760"))
@lru_cache(None)
def heap():
    "a hill of money, seen from the front"
    w,h=1900,640;I=np.zeros((h,w,4),f32);g=np.random.default_rng(8);n=640
    note=mkbill()
    for i in range(n):
        x=g.uniform(130,w+40);e=(x-930)/(760 if x<930 else 1250);top=70+430*abs(e)**1.45
        if top>h+20:continue
        y=top+(h+40-top)*(i/n)*g.uniform(.75,1.05)+g.uniform(0,30);s=g.uniform(.80,1.05);an=g.normal(0,.55);sy=g.uniform(.55,.95);c,k=math.cos(an)*s,math.sin(an)*s;H_,W_=note.shape[:2];M=f32([[c,-k*sy,0],[k,c*sy,0]]);M[:,2]=A([x,y])-M[:,:2]@A([W_/2,H_/2]);l=g.uniform(.70,1.)
        sh=cv2.warpAffine(note[...,3],M+f32([[0,0,3],[0,0,9]]),(w,h));I[...,:3]*=(1-.42*G(sh,5))[...,None];q=cv2.warpAffine(note,M,(w,h),flags=cv2.INTER_AREA);I[...,:3]=I[...,:3]*(1-q[...,3:])+q[...,:3]*l;I[...,3]=np.maximum(I[...,3],q[...,3])
    return I
def mkbill():
    w,h=300,132;k=3;m=Image.new('L',(w*k,h*k),236);d=ImageDraw.Draw(m);d.rectangle([7*k,7*k,(w-7)*k,(h-7)*k],outline=70,width=3*k);d.rectangle([14*k,14*k,(w-14)*k,(h-14)*k],outline=130,width=k);d.ellipse([(w/2-42)*k,(h/2-46)*k,(w/2+42)*k,(h/2+46)*k],outline=70,width=3*k,fill=205);f=ImageFont.truetype(ROCK,70*k);d.text((w/2*k,h/2*k),'$',font=f,fill=50,anchor='mm');f=ImageFont.truetype(ROCK,30*k)
    for x,y in((36,34),(w-36,34),(36,h-34),(w-36,h-34)):d.text((x*k,y*k),'100',font=f,fill=60,anchor='mm')
    l=np.asarray(m.resize((w,h),Image.LANCZOS)).astype(f32)/255;o=np.ones((h,w,4),f32);o[...,:3]=l[...,None]*A([.97,.985,.98],f32);return cv2.copyMakeBorder(o,2,2,2,2,cv2.BORDER_CONSTANT,value=0)
def pile(F,t):
    y=1080+320-(545*eo(17.38,17.72,t))+700*ei(18.86,19.30,t)
    if y-320<1080:over(F,heap(),mat(1230,y+6*bt(t),1.,1.,0,1900,640))
X8,Y8,Z8=-34.,-34.,1.60;Z9=1.92;X9=960-Z9*430;Y9=-24.;R89=Z9*230/(Z8*365)
fn(_s,'s8',(',fr=60',''),("    if words and t<19.4:bills(F,t,18.36","    pile(F,t)\n    if words and t<19.4:bills(F,t,18.36"),("        blk(F,'W8_',1480,420,860,t,17.98,18.74,depth=12);red(F,'W9_',1480,790,800,t,18.38,18.78,depth=16)","        blk(F,'W8_',1510,390,780,t,17.98,18.74,depth=12)"),("    return F","    if words:write(F,'W9_',1440,800,800,t,18.38,18.78,col=RED,side=BLK,depth=18)\n    return F"))
fn(_s,'s9',(',fl=40,fr=40',''),('shot(F,9,t,Z9,X9,Y9','e_=ss(E0,EC[0],t);z_=mix(Z9,1.36,e_);shot(F,9,t,z_,960-z_*430,mix(Y9,-50,e_)'),('mix(735,840,u)','mix(790,860,u)'))
# ---------------------------------------------------------------- red
# ---- 2. red
X1,Y1,Z1=652.,-26.,1.77
def rroom():
    d=np.hypot(wx()-1330,wy()-420);return full(RED)*(1.10-.34*np.clip(d/1500,0,1)**1.2)[...,None]
def s1(t,words=True):
    F=rroom();b=1+.012*bt(t)
    if words:write(F,'W10_',455,560,760,t,1.50,2.34,col=WHT,side=BLK,depth=14);line(F,[('W11_',2.38)],250,190,300,t,3.7,col=WHT);write(F,'W1_',390,420,580,t,2.56,3.7,col=WHT,side=BLK,depth=10);line(F,[('W12_',2.80)],600,640,220,t,3.7,col=WHT)
    shot(F,1,t,Z1*b,X1-(b-1)*900,Y1-(b-1)*300+0*t,rim=0,shade=.30,rk=.12,i=min(88,frno(1,t)))
    if words:write(F,"W13_'",800,925,1480,t,2.94,3.7,col=WHT,side=BLK,depth=13)
    return F
def lensp():return X1+Z1*325,Y1+Z1*386
L0,L1=3.34,3.90
def glass(t):
    "his glasses are black, and so is what lies behind them"
    px,py=lensp();u=cl((t-L0)/(L1-L0));u=u*u*(3-2*u);u=u**1.25;Zm=16.;z=math.exp(math.log(Zm)*u);cx,cy=mix(px,960,u),mix(py,540,u);look(z,px,py,cx,cy);F=s1(t);look()
    d=np.hypot((gx_-cx)/(112*z),(gy_-cy)/(66*z));m=(np.clip((1.12-d)*5,0,1)*ss(.10,.45,u))[...,None];zi=(z/Zm)**.62;look(zi,960,470,cx,mix(cy,470,u));I=s2(t);look();return F*(1-m)+I*m
# ---------------------------------------------------------------- 3. black
def s2(t,words=True):
    r=np.hypot((wx()-930)/1.15,wy()-430);p=.30+.10*bt(t,5.);F=full(A([.030,.026,.030],f32))+(np.exp(-(r/520)**2)*p)[...,None]*RED
    li=ss(3.40,3.78,t);shot(F,2,t,1.46,435,-120-10*(t-3.7),rim=0,fl=150,fr=170,rk=.12,shade=0,gain=.35+.68*li)
    y=np.clip((wy()-760)/420,0,1)[...,None];F*=1-.62*y                                 # the light falls from above
    if words:line(F,[('W25_',3.98),('get?',4.12)],1590,300,440,t,4.42,col=WHT);hello(F,t)
    return F
def thanks(F,t):write(F,'W14_',960,850,1300,t,3.70,4.36,col=RED,side=WHT,depth=5)
def hello(F,t):
    if C.z<20:write(F,'W15_',HX,OY,HW,t,4.48,9,col=RED,side=WHT,depth=6,size=900)
# ---------------------------------------------------------------- 4. West Side: he stands in it
SUN=(1345.,430.,400.);VX=1345.
def car(t):
    u=cl((t-CARX[0])/(CARX[1]-CARX[0]));z=mix(9.,1.12,1-(1-u)**1.35);d=1/z;return d,VX+400*d+4,HZ+165*d
PS=.545
def pac(F,t,n):
    "he looks back over his shoulder; sun, then moon, then the headlights draw his edge"
    P=npy('pacW');q=t-7.4;s=PS*(1+.022*q);X=-10-26*q-1150*ss(8.78,9.02,t)**1.5-1000*(1-eo(7.40,7.70,t));Y=1088-2064*s
    if X<-1000:return
    im=once('pacrim',lambda:np.dstack([P[...,0],P[...,1],np.clip(P[...,1]-cv2.warpAffine(G(P[...,1],16),f32([[1,0,-26],[0,1,4]]),(P.shape[1],P.shape[0]),borderMode=cv2.BORDER_REPLICATE),0,1)]).astype(f32))
    M=mat(X+774*s,Y+1032*s,s,s,0,1548,2064);r=warp(im,M)
    if r is None:return
    sh=np.zeros((H,W),f32);sh[r[1]]=np.clip(r[0][...,1],0,1);F*=(1-.30*cv2.warpAffine(cv2.resize(G(cv2.resize(sh,(W//4,H//4)),8),(W,H)),f32([[1,0,16],[0,1,10]]),(W,H)))[...,None]
    r,S=r;a=np.clip(r[...,1:2],0,1);dd=car(t)[0];hl=cl((dd-.2)*2)*n;g=r[...,:1]*mix(1.,.62,n);c=g*WHT*(1+.5*hl);c=c+np.clip(r[...,2:],0,1)*(RED*mix(.55,1.5,n)+hl*WHT*.8);F[S]=F[S]*(1-a)+c*a
    for b in B0:
        if b<=t<b+.5:spark(F,(X+1251*s)*C.z+C.x,(Y+1464*s)*C.z+C.y,120,math.exp(-(t-b)*8)*.8)
def s4(t,words=True):
    F=room();o=ss(7.14,7.52,t);n=ss(8.30,8.66,t);cx,cy,r=mix(1450,SUN[0],o),mix(620,SUN[1],o),mix(0,SUN[2],o)*(1+.030*bt(t))+90*(1-o)*o*.8
    if r<=1:return F
    if n>0:sk=np.clip(wy()/HZ,0,1)[...,None];F=F*(1-n)+n*(A([.060,.045,.042],f32)+.05*sk*A([1.,.8,.9],f32));stars(F,t,n)
    d=disc(cx,cy,r,2.5);dr=np.clip(np.hypot(wx()-cx,wy()-cy)-r,0,None);k=((np.exp(-dr/60)*.16+n*np.exp(-dr/230)*.34)*(1-d))[...,None];F[:]=F*(1-k)+k*RED
    y=np.clip((wy()-(cy-r))/(2*r),0,1)[...,None];I=RED*(1.10-.20*y)*np.ones((H,W,1),f32)
    if n>0:
        q=2*r/1000;g=warp(once('moon',lambda:np.load('ak3/moon.npy').astype(f32)),mat(cx,cy,q*1.01,q*1.01,-.25,1000,1000))
        if g:g,Q=g;l=np.clip((g[...,0]-.22)/.55,0,1.1)*np.clip(g[...,1],0,1);I[Q]=I[Q]*(1-n)+n*(RED*(.34+.78*l[...,None])+(np.clip(l-.72,0,1)*.35)[...,None]*WHT)
    F[:]=F*(1-d[...,None])+I*d[...,None]
    if t>7.24 and C.z==1:
        gd=ss(7.24,7.56,t);Q=F.copy();west(Q,t,n);m=np.clip((wy()-(HZ+190-420*gd))/60,0,1)[...,None];F=F*(1-m)+Q*m if gd<1 else Q
        birds(F,t,7.62,1500,330,260,-150,12,14,col=A([.02,.02,.02],f32),sz=.8)
    elif t>7.5:west(F,t,n)
    if t>CARX[0]:
        dd,x,y_=car(t);cw=once('lac',lac);sw=1080*dd;s=sw/cw.shape[1];hh=cw.shape[0]*s;cy_=y_-.36*hh-10*dd*bt(t,6.);q=np.exp(-(((wx()-x)/(sw*.44))**2+((wy()-y_-4*dd)/(20*dd))**2));F*=(1-.6*q*cl(dd*8-.8))[...,None];rr=warp(cw,mat(x,cy_,s,s,.012*bt(t,6.),cw.shape[1],cw.shape[0]));a_=cl((dd-.108)/.03)
        if rr:rr,S=rr;F[S]=F[S]*(1-rr[...,3:]*a_)+rr[...,:3]*a_*mix(1.,.62,n)
        for i,(hx,hy,sw) in enumerate(carlamps(t)):
            hy-=10*dd*bt(t,6.);e=np.hypot(wx()-hx,wy()-hy);R=(26+66*n)*dd*2;F+=((np.exp(-(e/R)**1.1)*.95+np.exp(-np.abs(wy()-hy)/(5+7*dd))*np.exp(-np.abs(wx()-hx)/(420*dd+30))*.55*n)*(1. if i==0 else .9)*a_)[...,None]*A([1.,.98,.96],f32)
            F+=(np.exp(-((wy()-HZ-172*dd)/(34*dd+4))**2-((wx()-hx)/(230*dd))**2)*.22*n)[...,None]
    if words:
        kw=dict(side=WHT,depth=6);blk(F,'W16_',1350,285,790,t,7.48,7.98,**kw);blk(F,'W17_',1350,590,700,t,7.72,7.98,**kw)
        if t<8.5:write(F,'W18_',1350,440,860,t,8.05,8.34,col=BLK*(1-n)+WHT*n,side=WHT,depth=6,ang=-.05)
        write(F,'W19_',1350,440,980,t,8.36,9.8,col=WHT,side=BLK,depth=12)
    pac(F,t,n)
    if t>8.84:                                                                     # the laugh
        s=1.22;i=pos('laugh',FT[0]);x0=470-s*362;y0=170-s*430+960*(1-eo(8.86,9.12,t))+10*bt(t);shot(F,3,t,s,x0,y0,rim=.75,shade=.15,rk=.15,fl=110,fr=110,i=i)
        e,v=eyes(int(i));tape(F,x0+s*e,y0+s*v,s*410*(1+.10*math.exp(-abs(t-(9.16 if t>=9.16 else 8.96))*16)),-.05,'W20_' if t>=9.14 else 'W21_',dark=False)
    return F
def headlight(t):
    "into the lamp of the car, and out into daylight"
    a,b=9.44,9.86;u=cl((t-a)/(b-a));u=u*u*(3-2*u);u=u**1.2;z=math.exp(math.log(15.)*u);px,py,sw=carlamps(t)[0];cx,cy=mix(px,960,u),mix(py,540,u);F=s4(t);F=cv2.warpAffine(F.astype(f32),f32([[z,0,cx-z*px],[0,z,cy-z*py]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    d=np.hypot(gx_-cx,gy_-cy);F=F+(np.exp(-(d/(70+900*u*u))**2)*1.2*ss(0,.35,u))[...,None]*A([1.,.98,.96],f32);R=1500*u**2.4;m=np.clip((R-d)/(12+190*u)+.5,0,1)[...,None];look(mix(1.35,1.,u),960,540,cx,cy);I=s5p(t);look();lt=(1-ss(.55,1.,u))*.75;return F*(1-m)+(I*(1-lt)+lt*1.06)*m
# ---------------------------------------------------------------- out of the lamp: its light lies on the wall, he stands in front of it, cut out completely
_npy=npy
@lru_cache(None)
def npy(k):
    P=_npy(k)
    if k!='eazK':return P
    a=np.clip((np.load('g6/eazK_m.npy')-.18)/.74,0,1).astype(f32);return np.dstack([P[...,0],a]).astype(f32)
def s5p(t,words=True):
    q=t-9.55;F=room();d=np.hypot((wx()-1430)/1.18,wy()-500);k=(1-ss(9.86,10.25,t))*.10;e=np.clip((d-430)/690,0,1);L=1-.70*e*e*(3-2*e)+k;F*=np.clip(L,0,1.05)[...,None]
    zp=.80*(1+.085*q+.012*bt(t));ax,ay=800,900;P=npy('eazK');h,w=P.shape[:2];X,Y=560-14*q+(ax-w/2)*.80,h*.80/2-66+(ay-h/2)*.80
    sh=np.zeros((H,W),f32);z=zp*C.z;g=warp(P[...,1],A([[z,0,(X-34-ax*zp)*C.z+C.x],[0,z,(Y+22-ay*zp)*C.z+C.y]]))
    if g:sh[g[1]]=g[0]
    F*=(1-.55*cv2.resize(G(cv2.resize(sh,(W//4,H//4)),6),(W,H)))[...,None];foto(F,'eazK',zp,ax,ay,X,Y)
    for i,b in enumerate(B0):
        if b<=t<b+.5:u,v=((960,1380),(905,1130),(985,1040))[i%3];spark(F,(X+(u-ax)*zp)*C.z+C.x,(Y+(v-ay)*zp)*C.z+C.y,95,math.exp(-(t-b)*8)*.8)
    if words:line(F,[('W22_',9.68)],1250,190,240,t,10.42);red(F,'W23_',1480,470,800,t,9.98,10.42,depth=16)
    return F
fn(_s,'s3',('fl=60*u','fl=150*u'))
film15=film
def film(t):
    look()
    if t<D0:F=s0(t);s0_top(F,t);return F
    if t<D1:return dive(t)
    if t<L0:return s1(t)
    if t<L1:F=glass(t);thanks(F,t);return F
    if t<4.80:F=s2(t);thanks(F,t);return F
    return film15(t)
_g=_z[_z.index('def frame(n):'):_z.index("if __name__=='__main__'")]
for _a,_b in(("(7.14,7.6,3)","(7.14,7.4,4)"),("(9.44,9.88,10)","(9.44,9.88,18)"),("(11.02,11.48,12)","(11.02,11.48,18)"),("(12.6,12.94,4)","(12.6,12.94,14)"),("(16.86,17.14,10)","(16.86,17.14,14)"),("(17.36,17.8,8)","(17.36,17.8,20)"),("(18.7,19.4,3)","(18.7,19.4,6)"),("(E0,EC[0]+.04,7)","(E0,EC[0]+.04,16)"),("(EC[1]-.17,EC[1]+.04,5)","(EC[1]-.17,EC[1]+.04,14)"),("(6.5,6.76,12)","(6.5,6.76,16)")):assert _a in _g;_g=_g.replace(_a,_b)
exec(_g.replace("(4.76,5.22,14)","(4.76,5.22,22)").replace("((0,.5,3),(3.36,3.90,12)","((0,.4,7),(.4,.8,3),(D0,D0+.10,6),(D0+.10,D1,20),(L0,L1,16),(7.40,7.70,12),(8.76,9.10,16)"))
exec(_z[_z.index("if __name__=='__main__'"):].replace('g5/','g6/'))
