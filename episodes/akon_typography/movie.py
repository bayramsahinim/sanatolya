"One street in a white room. t is film time; the song starts at 67.08"
import sys,os,json,subprocess;sys.path[:0]=['v11','.']
_s=open('v14/movie.py').read();exec(_s[:_s.index('if __name__')])
import e11
L=json.load(open('ak/words.json'));S0=67.08;N=700;e11.BT=.3376+.64063*np.arange(39);FC=24000/1001
NITE=A([.055,.050,.060],f32)
@lru_cache(None)
def npy(k):return np.load(f'ak/{k}.npy').astype(f32)
@lru_cache(8)
def spr(i):
    x=cv2.imread(f'ak/hi/{i:05d}.jpg');a=cv2.imread(f'ak/al/{i:05d}.png',0);g=x.astype(f32)@f32([.18,.50,.32])/255
    return np.dstack([g,cv2.resize(a,(1440,1080),interpolation=cv2.INTER_CUBIC).astype(f32)/255])
GRD=dict(A=(.03,.62,.80),B=(.03,.42,.72),D2=(.03,.50,.74),E1=(.03,.50,.74),C=(.02,.40,.70),G=(.01,.42,.66),W=(.02,.50,.70),F=(.02,.40,.76))
RNG=dict(A=(3158,3200),B=(4643,4682),D2=(3443,3471),E1=(3567,3593),C=(4995,5023),G=(3688,3722),W=(5367,5391),F=(5117,5145))
def put(F,ga,M,op=1.,col=None,cut=None,shadow=0.):
    "grey picture with alpha"
    q=warp(ga,M)
    if q is None:return
    q,S=q;a=np.clip(q[...,1],0,1)*op
    if cut is not None:a=a*cut[S]
    g=np.where(q[...,1]>.02,q[...,0],0);c=g[...,None]*A([.985,.985,1.],f32)+(.12*g*(1-g))[...,None]*A([-.10,-.12,.5],f32) if col is None else col(g)
    a=a[...,None];F[S]=F[S]*(1-a)+c*a
def act(F,k,i,s,u,v,x,y,fl=0,slow=0,**kw):
    "clip point (u,v) of 720x540 stands at the screen point x,y"
    a,b=RNG[k];i=min(b,max(a,i if slow else round(i)));j=int(i);q=spr(j).copy() if i==j else spr(j)*(1-i+j)+spr(j+1)*(i-j);lo,hi,g=GRD[k];l=np.clip((q[...,0]-lo)/(hi-lo),0,1)**g;q[...,0]=l*.6+.4*l*l*(3-2*l)
    if fl:e=np.arange(1440)/2.;q[...,1]*=np.clip(np.minimum(e,720-e)/fl,0,1)[None]
    z=C.z*s/2;put(F,q,A([[z,0,C.z*(x-u*s)+C.x],[0,z,C.z*(y-v*s)+C.y]]),**kw)
def foto(F,k,s,u,v,x,y,ang=0.,**kw):
    q=npy(k);c,n=math.cos(ang)*s*C.z,math.sin(ang)*s*C.z;M=A([[c,-n,0],[n,c,0.]]);M[:,2]=A([C.z*x+C.x,C.z*y+C.y])-M[:,:2]@A([u,v]);put(F,q,M,**kw)
def sync(t,off):return (t+S0+off)*FC
# ---------------------------------------------------------------- 1. what he holds on to
PX,PY,PS=554.,-95.,.80
LENS=(PX+1333*PS,PY+664*PS)
def s1(t):
    sv=(C.z,C.x,C.y);F=room();u=eo(0,1.75,t);z=mix(2.0,1.,u)*(1+.02*t/3)
    if sv==(1.,0.,0.) or sv[0]==1.:
        fx,fy=PX+900*PS,PY+1500*PS;C.z=z;sx,sy=mix(1290,fx,u),mix(560,fy,u);C.x,C.y=sx-z*fx,sy-z*fy
    P=npy('P4');M=A([[PS*C.z,0,PX*C.z+C.x],[0,PS*C.z,PY*C.z+C.y]]);q=warp(P,M)
    if q:
        c,S=q;w=warp(once('one4',lambda:np.pad(np.ones((1896,1896),f32),2)),M)[0][...,None];F[S]*=(c*w+1-w)
    e=t-2.50;gx,gy=PX+660*PS,PY+878*PS
    if e>-.05:                                                                     # the stone in his ear answers "me"
        d=np.hypot(wx()-gx,(wy()-gy));X,Y=np.abs(wx()-gx),np.abs(wy()-gy);k=math.exp(-max(0,e)*3.2)*cl((e+.05)/.05);f=np.exp(-d/16)+.9*np.exp(-Y/3.2)*np.exp(-X/210)+.6*np.exp(-X/3.2)*np.exp(-Y/110);F+=(f*k*1.3)[...,None]
    C.z,C.x,C.y=sv
    if sv[0]==1.:words1(F,t)
    return F
def words1(F,t):
    line(F,[(L[0],.08),(L[1],.92)],420,250,620,t,2.92);line(F,[(L[2],1.28),(L[3],1.46)],330,440,370,t,2.92)
    red(F,L[6],420,660,600,t,1.75,2.92,depth=16);line(F,[(L[4],2.04),(L[5],2.50)],430,900,420,t,2.92)
# ---------------------------------------------------------------- 2. that's the life
def s2(t):
    F=room();u=ss(4.22,4.62,t);z=math.exp(math.log(5.0)*u)
    # the camera walks up to him: whole figure first, then the face; both sing the same words
    if u<1:
        s=1.86*z;hx,hy=mix(1290,1330,u),mix(150,430,u)
        if t<4.6:act(F,'A',sync(t,61.47),s,336,78,hx,hy,op=1-ss(.72,.95,u))
    if u>.55:act(F,'B',sync(t,122.9),2.12*mix(.62,1,ss(.5,1,u)),390,540,1330,1082,fl=30,op=ss(.62,.9,u))
    line(F,[(L[7],3.30),(L[8],3.72)],420,300,560,t,4.36);red(F,L[9],450,600,760,t,4.00,4.52,depth=16)
    line(F,[(L[10],4.50),(L[11],4.62)],420,270,600,t,6.0);blk(F,L[13],480,540,860,t,4.88,5.95,depth=13);line(F,[(L[12],5.40),(L[8],5.72)],290,800,330,t,6.0)
    return F
# ---------------------------------------------------------------- 3. the ghetto: a street of houses
ROW=[('h2',-10,1.02),('h1',815,1.00),('h3',1630,1.00),('h6',2445,1.0),('h2',3260,1.02),('h1',4090,1.)]
GY=1010.;HS=.64
WN=dict(h1=[(107,95,30,62),(170,88,36,62),(243,92,30,60),(107,212,25,75),(165,208,40,82),(243,208,32,80)],h2=[(95,80,34,60),(222,196,14,28),(297,198,12,26)],h3=[(160,52,38,66),(258,58,34,62)],h6=[(115,110,60,55),(265,90,70,60)])
def street(F,t,cam,rise=lambda i:1.,dark=0.,win=0.):
    for i,(k,x,s) in enumerate(ROW):
        h=npy(k);r=rise(i);X=x-cam
        if r<=0 or X>2000 or X+1440*s*HS<-60:continue
        s=s*HS;y=GY-1080*s*r+34;M=A([[s*C.z,0,X*C.z+C.x],[0,s*C.z,y*C.z+C.y]]);cut=(wy()<GY+30).astype(f32)
        put(F,h,M,cut=cut,col=(lambda g:(g*(1-dark)*.9+.012)[...,None]*A([1.,.98,.98],f32)) if dark else None)
        if win:
            for j,(a,b,w_,h_) in enumerate(WN[k]):                                 # they put the light out one after another
                n_=(i*5+j*3)%11;o=1-ss(win+n_*.135,win+n_*.135+.05,t)
                if o<=0:continue
                x_,y_,ww,hh=X+a*3*s,y+b*3*s,w_*3*s,h_*3*s;q=np.clip(np.minimum(np.minimum(wx()-x_,x_+ww-wx()),np.minimum(wy()-y_,y_+hh-wy()))/2+.5,0,1);q*=o*(np.abs(wx()-x_-ww/2)>2.5)*(np.abs(wy()-y_-hh*.45)>2.5);F[:]=F*(1-q[...,None])+q[...,None]*A([.80,.90,.97],f32);F[:]+=(np.exp(-(((wx()-x_-ww/2)/90)**2+((wy()-y_-hh/2)/90)**2))*o*.13)[...,None]*A([.8,.9,1.],f32)
    g=np.clip((wy()-GY-14)/3+.5,0,1);k=np.exp(-((wy()-GY-14)/3.2)**2)*(1-dark*.6);F[:]=F*(1-k[...,None])+k[...,None]*BLK
    return F
def rowrise(a,d=.10,w=.42):return lambda t:(lambda i:min(1.06,max(0.,spring(t-a-d*i,1.7,10.)*1.0)) if t>a+d*i else 0.)
CAM=lambda t:mix(0,330,cl((t-5.7)/1.5))
def s3(t):
    "the houses grow out of the floor, the word stands up behind them and he walks past"
    F=room();q=ss(6.86,7.20,t);sy=mix(400,540,q);sr=mix(0,300,eo(6.02,6.5,t));dn=1250*ei(6.80,7.22,t)
    if sr>0:sun(F,960,mix(900,sy,eo(6.02,6.7,t)),sr*(1+.04*bt(t)))
    C.y+=dn*C.z
    if t>6.02:
        r=spring(t-6.08,1.6,8.);w=word(L[14],False,900);s=1380./(w['w']-60);y=mix(900,232,min(1.05,r))
        for i in range(16,0,-2):stamp(F,w['m'],mat(960+.6*i,y+i,s,s,0,w['w'],w['h']),RED*.55)
        stamp(F,w['c'],mat(960,y,s,s,0,w['w'],w['h']),BLK)
    street(F,t,CAM(t),rowrise(5.89,.03,.3)(t))
    if t>5.9:x=mix(-140,1010,cl((t-5.9)/1.25)) ;act(F,'C',4995+(t-5.9)*FC,1.10,265,540,x+40,GY+26)
    C.y-=dn*C.z
    return F
# ---------------------------------------------------------------- 4. eating: the sun is a plate; sleeping: the plate is the moon
def forkim():
    im=Image.new('L',(200,900));d=ImageDraw.Draw(im);[d.rounded_rectangle((x,10,x+16,250),8,fill=255) for x in(34,73,112,151)];d.rounded_rectangle((34,190,167,320),52,fill=255);d.polygon([(70,290),(131,290),(114,430),(114,520),(122,840),(79,840),(87,520),(87,430)],fill=255);d.ellipse((74,800,127,880),fill=255);return A(im).astype(f32)/255
def knifeim():
    im=Image.new('L',(200,900));d=ImageDraw.Draw(im);d.polygon([(82,30),(100,12),(130,60),(142,180),(142,440),(82,440)],fill=255);d.rounded_rectangle((86,430,120,880),16,fill=255);return A(im).astype(f32)/255
def cutl(F,im,x,y,ang,col=BLK,op=1.):
    stamp(F,im,mat(x+8,y+14,.92,.92,ang,200,900),full1(.78),op*.5);stamp(F,im,mat(x,y,.92,.92,ang,200,900),col,op)
def full1(g):return WHT*g
def plate(F,x,y,r,k=1.):
    sh=disc(x+8,y+22,r*1.02,34);F*=(1-.30*k*sh)[...,None];sun(F,x,y,r)
    for q,w,c in((.93,5,WHT),(.70,2.4,WHT)):m=ring(x,y,r*q,w)*k*.9;F[:]=F*(1-m[...,None])+m[...,None]*c
def s4(t):
    F=room();n=ss(9.42,9.86,t);r=330*(1+.04*bt(t)*(t<9.4))*mix(1,1.36,eo(6.98,7.30,t))*mix(1,.88,n);k=eo(7.02,7.3,t);out=ei(9.25,9.62,t)
    F=F*(1-n)+NITE*n
    x=mix(960,1060,n);y=mix(540,480,n)
    if n<1:
        plate(F,x,y,r,k*(1-n))
        cutl(F,once('fork',forkim),mix(-300,300,eo(7.02,7.28,t))-1000*out,560,-.05);cutl(F,once('knife',knifeim),mix(2220,1620,eo(7.08,7.34,t))+1000*out,560,.05)
        if t<9.6:
            o=1-ss(9.25,9.5,t);b=t>=8.64
            write(F,L[15],960,430,520,t,7.10,8.56,col=WHT,script=True,mode='write',depth=0)
            line(F,[(L[12],8.02),(L[8],8.28)],960,690,330,t,8.56,col=WHT)
            if b:write(F,L[14],960,545,760,t,8.64,9.40,col=WHT,side=BLK,depth=15)
    if n>0:                                                                        # it cools down to a moon, and he is in it with his head down
        m=disc(x,y,r,2.5)*n;gl=np.exp(-np.clip(np.hypot(wx()-x,wy()-y)-r,0,None)/150)*(1-disc(x,y,r))*.20*n;F+=gl[...,None]*A([.9,.92,1.],f32)
        g=.60+.05*np.sin(wx()*.019+np.sin(wy()*.016)*2.2)+.03*np.sin(wy()*.043+wx()*.011);g=g*(1-.35*np.clip(np.hypot(wx()-x,wy()-y)/r,0,1)**3);I=g[...,None]*A([1.,.985,.96],f32)
        P=npy('P5');z=.76*(1+.007*math.sin((t-9.4)*2.6));zz=C.z*z;M=A([[zz,0,(x-615*z)*C.z+C.x],[0,zz,(y+r+4-1064*z)*C.z+C.y]]);h=warp(P,M)      # he sleeps in it; the cushion is the only red
        if h:
            q,S=h;a=np.clip(q[...,1],0,1)[...,None];c=np.clip(q[...,2],0,1)[...,None];v=q[...,0][...,None];I[S]=I[S]*(1-a)+a*(v*(1-c)*A([.97,.985,1.],f32)+c*np.clip(v*1.9+.10,0,1.1)*RED)
        F=F*(1-m[...,None])+I*m[...,None]
        k=ring(x,y,r,5)*n;F+=k[...,None]*.55
    return F
WIN=[(0,150,215,40,120),(0,250,215,62,112),(0,372,215,40,112),(1,120,150,60,90)]
def s4n(t):
    F=s4(t);up_=eo(10.72,11.3,t);cam=300+26*(t-10.7)
    if up_>0:
        C.y+=(1-up_)*760
        street(F,t,cam,dark=.72,win=11.55);C.y-=(1-up_)*760
    line(F,[(L[16],9.52)],250,240,140,t,13.0,col=WHT)
    if t>=9.88:                                                                    # the letters doze off, one after another
        f=ImageFont.truetype(KAU,520);T=L[17];L_=f.getlength(T);W_=440.;x0=95.
        for i,c in enumerate(T):
            if c==' ':continue
            q=t-9.90-.075*i
            if q<=0:continue
            w=word(c,True);s=W_/L_;yy=f.getbbox(c);x=x0+(f.getlength(T[:i])*1.10+(yy[0]+yy[2])/2)*s;sl=ss(.35,1.3,q);bx=(yy[1]+yy[3])/2*s
            stamp(F,w['m'],mat(x,300+bx+16*sl*math.sin(t*1.7+i*.8),s,s,.16*sl*math.sin(t*1.1+i*1.3),w['w'],w['h']),WHT,cl(q/.08)*(1-ss(13.0,13.2,t)))
    line(F,[(L[12],10.80),(L[8],11.02)],1640,330,290,t,13.0,col=WHT)
    red(F,L[14],960,800,1180,t,11.25,13.05,depth=16)
    return F
# ---------------------------------------------------------------- 5. the road
def road(F,t,v=1.):
    y=wy();x=wx();hy=430.;d=np.clip((y-hy)/650,1e-3,3);w=70+900*d;m=np.clip((w-np.abs(x-1180-(-150)*d))*.5+.5,0,1)*(y>hy)*np.clip((y-hy)/14,0,1)
    z=1/d+t*2.6*v;ds=((z%1.)<.5)*np.clip((8+30*d-np.abs(x-1180+150*d))*.5+.5,0,1);ed=np.clip((6+10*d-np.abs(np.abs(x-1180+150*d)-w*.93))*.5+.5,0,1)
    c=(.10+.05*np.clip(1-d,0,1))[...,None]*A([1.05,1.,1.],f32);c=c*(1-ds[...,None])+ds[...,None]*WHT;c=c*(1-ed[...,None])+ed[...,None]*WHT;F[:]=F*(1-m[...,None])+c*m[...,None]
def words5(F,t):
    line(F,[(L[7],13.72),(L[8],14.02)],400,190,520,t,14.90);red(F,L[9],400,440,640,t,14.18,14.95,depth=16);line(F,[(L[10],14.46),(L[11],14.72)],340,715,500,t,15.10)
def s5(t):
    F=room();sun(F,1180,430,250*eo(13.1,13.6,t)*(1+.05*bt(t)));m=wy()>430;F[m]=room()[m];road(F,t)
    u=cl((t-13.2)/2.0);s=mix(1.55,2.3,u**1.5);act(F,'G',3688+(t-13.3)*FC,s,342,452,1180-60*u,mix(790,985,u**1.5))
    if C.z==1. and t<14.80:words5(F,t)
    return F
def s6(t):
    F=room();act(F,'D2',sync(t,61.47),2.10,720,540,1926,1082)
    if C.z==1. or t>15.2:
        blk(F,L[13],480,430,800,t,15.24,16.32,depth=13);line(F,[(L[12],15.84),(L[8],16.08)],470,690,350,t,16.34)
    return F
# ---------------------------------------------------------------- 6. the word gets eaten
def bites(t):
    m=np.ones((H,W),f32)
    for t0,x,y,r in((17.35,150,370,135),(17.62,950,350,125),(17.98,480,570,118),(18.30,735,360,110)):
        if t<t0:continue
        k=eo(t0,t0+.07,t)
        for a in np.linspace(0,2*math.pi,11)[:-1]:m=np.minimum(m,1-disc(x+math.cos(a)*r*.62,y+math.sin(a)*r*.62,r*.46*k))
        m=np.minimum(m,1-disc(x,y,r*.72*k))
    return m
def s7(t):
    F=room();o=eo(16.34,16.62,t);sun(F,1370,520,370*o*(1+.05*bt(t)))
    c=bites(t) if t>17.3 else None
    if t<18.86:red(F,L[14],545,440,980,t,16.42,18.80,depth=18,cut=c)
    if 17.3<t<18.9:                                                                # crumbs
        g=np.random.default_rng(8)
        for t0,x,y in((17.35,150,370),(17.62,950,350),(17.98,480,570),(18.30,735,360)):
            for j in range(9):
                a,v,r=g.uniform(-2.8,-.3),g.uniform(250,700),g.uniform(6,17);q=t-t0
                if 0<q<1.1:lay(F,RED if j%3 else BLK,disc(x+math.cos(a)*v*q,y+math.sin(a)*v*q+1500*q*q,r))
    foto(F,'P1',mix(.67,.70,cl((t-16.4)/3.4)),850,1500,1450,1090+900*(1-eo(16.30,16.66,t)))
    line(F,[(L[15],17.35)],400,800,430,t,18.80);line(F,[(L[12],18.36),(L[8],18.58)],830,810,280,t,18.80)
    if t>18.86:blk(F,L[14],545,500,980,t,18.90,19.62,depth=16)
    return F
def s8(t):
    "the blind comes down: night again, and he half sleeps"
    F=full(NITE);x,y=1420,430;m=disc(x,y,330,3);F+=(np.exp(-np.clip(np.hypot(wx()-x,wy()-y)-330,0,None)/170)*(1-m)*.17)[...,None];g=.86+.05*np.sin(wx()*.02+np.sin(wy()*.017)*2);F=F*(1-m[...,None])+(m*g)[...,None]*A([.95,.97,1.],f32)
    act(F,'E1',sync(t,61.47),2.0,372,540,1360,1082,fl=30);q=t-20.12
    line(F,[(L[16],19.80)],330,300,150,t,21.44,col=WHT)
    if q>0:write(F,L[17],480,520+10*math.sin(t*2),700,t,20.15,21.44,col=WHT,script=True,mode='write',depth=0,ang=-.10*ss(0,1.2,q))
    line(F,[(L[12],20.92),(L[8],21.18)],470,780,330,t,21.44,col=WHT);return F
def blind(FA,FB,u,):
    "FB on a roller blind in front of FA, pulled down by u"
    h=int(round(H*u))
    if h<=0:return FA
    if h>=H:return FB
    F=FA.copy();F[:h]=FB[H-h:];k=np.clip(np.arange(H-h)/60.,0,1)[:,None,None];F[h:]*=.55+.45*k;F[max(0,h-16):h]=RED
    c=disc(960,h+46,15);l=np.clip(2.5-np.abs(gx_-960),0,1)*((gy_>h)&(gy_<h+34));lay(F,RED,np.maximum(c,l).astype(f32));return F
# ---------------------------------------------------------------- 7. three times the word
EC=[25.30,25.94,26.58,27.22];ZA,ZB=25.66,26.58
def s9(t):
    F=room();sun(F,960,470,390*eo(21.5,21.95,t)*(1+.05*bt(t)));street(F,t,560+70*(t-21.5),rowrise(21.42,.03)(t))
    act(F,'F',5117+max(0,t-21.5)*10,1.80*(1+.025*(t-21.5)),366,540,960,1084,slow=1)
    if t<23.5:red(F,L[14],960,790,1500,t,21.52,23.34,depth=18)
    return F
def pan(k,t):
    F=room()
    if k==0:foto(F,'P2',1.06*(1+.012*(t-23)),560,230,965,300);
    if k==2:foto(F,'P1',.98*(1+.012*(t-23)),660,700,890,545)
    return F
def tri(t):
    t=min(t,26.8);F=s9(t);u=eo(23.24,23.46,t)
    if t>23.2:
        L_,R_=pan(0,t),pan(2,t)
        if t>24.24:                                                                # third call: the outer pictures go red
            k=ss(24.27,24.36,t);D=full(RED*1.02)
            for P,ph in((L_,'P2'),(R_,'P1')):
                Q=D.copy()
                if ph=='P2':foto(Q,'P2',1.06*(1+.012*(t-23)),560,230,965,300)
                else:foto(Q,'P1',.98*(1+.012*(t-23)),660,700,890,545)
                P[:]=P*(1-k)+Q*k
        for P,sd,wd,T0 in((L_,0,430,23.40),(R_,1,430,23.40)):
            red(P,L[14],960,900,560,t,T0,24.22,depth=12)
            if t>24.2:blk(P,L[14],960,900,560,t,24.32,40.,depth=13)
            d=int(640*u)
            if d<=0:continue
            if sd==0:F[:,:d]=P[:,640+640-d:1280]
            else:F[:,W-d:]=P[:,640:640+d]
        for x in(int(640*u),W-int(640*u)):k=np.clip(5-np.abs(gx_-x),0,1)[...,None];F=F*(1-k)+k*BLK
        if t>24.2:red(F,L[14],960,900,590,t,24.32,40.,depth=14)
    b=1+.03*eb(t);return cv2.warpAffine(F.astype(f32),f32([[b,0,960*(1-b)],[0,b,540*(1-b)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
def film(t):
    look()
    if t<2.86:return s1(t)
    if t<3.36:
        F,I,d,u,z,cx,cy=nest(s1,s2,t,2.86,3.36,LENS[0],LENS[1],62,52,16.);m=np.clip((1-d)*8,0,1)*ss(.08,.45,u);F=F*(1-m[...,None])+I*m[...,None];words1(F,t) if t<3.05 else 0;return F
    if t<5.88:return s2(t)
    if t<6.02:                                                                     # the houses rise in front of him
        F=s2(t);street(F,t,CAM(t),rowrise(5.89,.03,.3)(t));return F
    if t<6.16:k=ss(6.0,6.14,t);return s2(t)*(1-k)*0+s3(t) if k>=1 else s3m(t,k)
    if t<7.20:
        F=s3(t);k=ss(6.98,7.18,t);return F*(1-k)+s4(t)*k if k>0 else F
    if t<9.44:return s4(t)
    if t<12.95:return s4n(t)
    if t<13.42:                                                                    # sunrise out of the street
        F=s4n(t);B=s5(t);r=2300*ei(12.95,13.42,t);m=disc(1180,430,r,30)[...,None];k=np.exp(-((np.hypot(gx_-1180,gy_-430)-r)/60)**2)[...,None];F=F*(1-m)+B*m;return F*(1-k)+k*RED*1.1
    if t<14.80:return s5(t)
    if t<15.22:
        u=cl((t-13.2)/2.0);s=mix(1.55,2.3,u**1.5);F,I,d,u,z,cx,cy=nest(s5,s6,t,14.80,15.22,1180-60*u,mix(790,985,u**1.5)-225*s,60,60,17.);m=np.clip((1-d)*6,0,1)*ss(.15,.5,u);F=F*(1-m[...,None])+I*m[...,None];words5(F,t);return F
    if t<16.24:return s6(t)
    if t<16.62:
        A_,B=s6(t),s7(t);e=ss(16.24,16.60,t);x=int(W*e);F=np.concatenate([A_,B],1)[:,x:x+W];return F
    if t<19.62:return s7(t)
    if t<20.02:return blind(s7(t),s8(t),1-(1-cl((t-19.62)/.38))**3)
    if t<21.44:return s8(t)
    if t<21.74:return blind(s9(t),s8(min(t,21.44)),1-ss(21.44,21.72,t))
    if t<23.2:return s9(t)
    if t<ZA:return tri(t)
    return end(t)
def s3m(t,k):
    A_,B=s2(t),s3(t);street(A_,t,CAM(t),rowrise(5.89,.03,.3)(t));return A_*(1-k)+B*k
def frame(n):
    t=n/FPS;m=1
    for a,b,k in((0,.5,3),(2.9,3.38,12),(4.22,4.64,9),(5.88,6.0,8),(6.0,6.4,4),(6.84,7.36,6),(9.25,9.6,3),(12.95,13.42,5),(14.82,15.24,12),(16.24,16.66,10),(17.34,17.45,3),(19.62,20.02,6),(21.44,21.76,6),(23.24,23.48,8),(ZA,ZB,9),(ZB,ZB+.12,3)):
        if a<=t<b:m=k
    F=sum(film(t+j/m/FPS*.55) for j in range(m))/m;b=1+.010*bt(t,9.);F=cv2.warpAffine(F.astype(f32),f32([[b,0,960*(1-b)],[0,b,540*(1-b)]]),(W,H),borderMode=cv2.BORDER_REPLICATE);mark(F,t);return post(F,n)
if __name__=='__main__':
    if sys.argv[1]=='s':
        for a in map(float,sys.argv[2:]):cv2.imwrite(f'ak/st/{a:05.2f}.jpg',frame(int(round(a*FPS))),[1,92])
    else:
        a,b=int(sys.argv[2]),min(N,int(sys.argv[3]));p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -crf 13 -pix_fmt yuv420p ak/r{a:04d}.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(a,b):p.stdin.write(frame(n).tobytes())
        p.stdin.close();p.wait()
