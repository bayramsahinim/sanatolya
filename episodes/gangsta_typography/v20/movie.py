"Gangsta v20: photographs for Eazy as well; the watch leads to his table, and one long camera move goes from his face to the car and back"
import sys;sys.path[:0]=['g6','g7','g8']
_v=open('g8/movie.py').read();_e=_v.index("exec(_w[_w.index('MB=((')");exec(_v[:_e].replace('g8/main.mp4','g10/main.mp4'))
_np8=npy;EG=dict(eM=1.0,eC=.72,eT=.74,eP=.80,eD=.85)
@lru_cache(None)
def npy(k):
    if k not in EG:return _np8(k)
    x=cv2.imread(f'g7/{k}.png').astype(f32)/255;a=np.clip((np.load(f'g7/{k}_m.npy')-.18)/.74,0,1).astype(f32);g=x@f32([.18,.50,.32])
    if k=='eP':c=np.load('g7/eP_c.npy');a=a*(1-np.clip((np.arange(a.shape[0])-1640)/8,0,1))[:,None];a=np.maximum(a,c[...,0])
    lo,hi=np.percentile(g[a>.8],[1.,99.3]);g=np.clip((g-lo)/(hi-lo),0,1)**EG[k];g=.55*g+.45*g*g*(3-2*g);g=np.clip(g+.25*(g-G(g,3)),0,1)
    if k=='eM':g=g*.93
    if k=='eD':y,x=np.mgrid[:a.shape[0],:a.shape[1]].astype(f32)/a.shape[0];a=a*np.clip((x-np.where(y<.27,.150,.128))/.008,0,1)**(y<.53)*np.clip(x/.12,0,1)
    q=[g,a]
    if k=='eP':q.append(c[...,1])
    return np.dstack(q).astype(f32)
def ph(F,k,s,u,v,X,Y,gain=1.,rim=0.,rimc=None,op=1.,sh=.34):
    "photo with shadow on the wall and a thin light on its edge"
    if sh:shadow(F,k,s,u,v,X,Y,-20,24,sh*op)
    P=npy(k);h,w=P.shape[:2]
    if rim:P=once('rim'+k,lambda:np.dstack([P[...,0],P[...,1],np.clip(P[...,1]-cv2.warpAffine(G(P[...,1],16),f32([[1,0,0],[0,1,16]]),(w,h),borderMode=cv2.BORDER_REPLICATE),0,1)]).astype(f32))
    q=warp(P,mat(X+(w/2-u)*s,Y+(h/2-v)*s,s,s,0,w,h))
    if q is None:return
    q,S=q;a=np.clip(q[...,1:2],0,1)*op;c=np.where(q[...,1:2]>.02,q[...,:1],0)*gain*WHT
    if rim:c=c+np.clip(q[...,2:3],0,1)*rim*(RED if rimc is None else rimc)
    F[S]=F[S]*(1-a)+c*a
# ---------------------------------------------------------------- behind the dial: his table, two red cups
def s5(t,words=True):
    F=room();q=t-11.3;x,y=wx()-1390,wy()-470;r=np.hypot(x,y);th=np.arctan2(y,x);o=(1-ss(12.00,12.36,t))*ss(11.02,11.3,t)
    if o>0:s=np.sin(2*th+13*np.log(r+30)-9*q);m=np.clip(s*np.maximum(r,20)/16+.5,0,1)*np.clip(r/70,0,1)*(1-.55*np.clip(r/1500,0,1));F=F*(1-.19*(m*o)[...,None])+(.19*m*o)[...,None]*RED*.9
    s=.600*(1+.022*max(0,q)+.010*bt(t));X,Y=1400,872;u,v=760,1630;P=npy('eP');h,w=P.shape[:2]
    yt=Y;e=np.clip((wy()-yt)*C.z+.5,0,1)[...,None];d=np.clip((wy()-yt)/210,0,1)[...,None]                       # the table
    shadow(F,'eP',s,u,v,X,Y,-22,20,.30)
    q_=warp(P,mat(X+(w/2-u)*s,Y+(h/2-v)*s,s,s,0,w,h))
    body=None
    T=(.80-.17*d)*A([1.,.995,1.],f32)*np.ones((H,W,1),f32)
    for cu,cv_,rx in((240,1888,152),(928,1876,146)):                                # what stands on it
        cx,cy=X+(cu-u)*s,Y+(cv_-v)*s;T*=(1-.55*np.exp(-(((wx()-cx+16)/(rx*s*1.25))**2+((wy()-cy-3)/20)**2)**1.2))[...,None];k=np.clip(1-np.abs(wx()-cx)/(rx*s*.98),0,1)**.35*np.clip((wy()-cy)/8,0,1)*np.clip(1-(wy()-cy)/90,0,1)*.24;T=T*(1-k[...,None])+k[...,None]*RED
    T*=(1-.35*np.exp(-np.clip(wy()-yt,0,None)/26)*np.exp(-((wx()-X)/420)**4))[...,None]
    def pers(F,part):
        if q_ is None:return F
        z,S=q_;a=np.clip(z[...,1:2],0,1);yy=((gy_[S]-C.y)/C.z)[...,None];
        cp=np.clip(z[...,2:3],0,1);g=np.where(z[...,1:2]>.02,z[...,:1],0);c=g*WHT;c=c*(1-cp)+cp*(RED*(.38+1.25*g)+np.clip(g-.62,0,1)*.7);F[S]=F[S]*(1-a)+c*a;return F
    F=F*(1-e)+T*e;F=pers(F,0);l=np.clip(1-np.abs(wy()-yt)*C.z/1.5,0,1)[...,None]
    if words:
        u_=t-11.38;red(F,'W3_',430,470,680,t,11.38,12.10,ang=-.22*math.exp(-max(0,u_)*2.2)*math.cos(u_*9))
        line(F,[('W24_',11.18)],150,215,105,t,11.80);line(F,[('W4_',11.88)],290,150,320,t,13);blk(F,'W5_',430,400,500,t,12.22,13,depth=12);red(F,'W6_',450,715,660,t,12.52,13)
    return F
# ---------------------------------------------------------------- the light goes on
def s6(t,words=True):
    on=(cl((t-12.94)/.05)*(1-.35*math.exp(-max(0,t-12.98)*14)*abs(math.sin(t*70)))) if t>12.94 else 0.;F=room(.20+.80*on)
    if on:sun(F,470,500,mix(8,400,eo(12.93,13.16,t))*(1+.03*bt(t)),op=on)
    if words:
        line(F,[('W11_',12.74)],220,100,210,t,13.98,col=mix(WHT,BLK,on))
        blk(F,'W26_',470,375,740,t,12.94,13.98,side=DRED*.6,depth=10);line(F,[('W24_',13.10)],150,605,90,t,13.98);write(F,'W27_',535,645,660,t,13.26,13.98,col=WHT,side=BLK,depth=14);line(F,[('W37_',13.50),('W36_',13.72)],490,935,560,t,13.98)
    s=.655*(1+.034*(t-12.7)+.012*bt(t));ph(F,'eM',s,1600,0,1936+26*(t-12.9),-8,gain=.22+.78*on,sh=.30*on)
    if on:                                                                         # the lamp flashes in his glasses
        gx,gy=1936+26*(t-12.9)-(1600-705)*s,-8+582*s;f=.75*math.exp(-abs(t-13.0)*7)+.35*math.exp(-abs(t-14.56)*9)
        if f>.04:spark(F,gx*C.z+C.x,gy*C.z+C.y,190,f)
    if words:line(F,[('W11_',14.06),("W33_",14.32)],470,235,500,t,16);blk(F,'W32_',470,570,640,t,14.56,16,side=WHT,depth=10)
    return F
# ---------------------------------------------------------------- the record; at the jump it is pulled back under the needle
def spin(t):return t if t<JB else JB-2.6*(1-math.exp(-(t-JB)*3.2))+.0*(t-JB)
def s7(t,words=True):
    z=z7(t);cz=(C.z,C.x,C.y);C.x=C.x+C.z*960*(1-z);C.y=C.y+C.z*620*(1-z);C.z*=z
    F=room();d=disc(1165,585,610,60);F*=(1-.35*d)[...,None];record(F,1140,560,600*(1+.02*bt(t)),spin(t))
    s=.640*(1+.030*(t-14.8)+.012*bt(t));u,v,X,Y=800,30,1140,336;j=t-JB
    if 0<j<.75:
        for d_,g in((.10,.55),(.24,.32),(.42,.18)):
            k=1+d_*(1-math.exp(-j*7))*1.6;sv=(C.z,C.x,C.y);C.x+=C.z*960*(1-k);C.y+=C.z*560*(1-k);C.z*=k;ph(F,'eC',s,u,v,X,Y,op=g*math.exp(-j*4.5),sh=0);C.z,C.x,C.y=sv
    ph(F,'eC',s,u,v,X,Y,rim=.30,sh=.45)
    if words:
        line(F,[('W35_',14.86),('W12_',15.02)],355,150,310,t,16.10);line(F,[('W34_',15.18)],355,330,370,t,16.10);red(F,'W7_',350,560,430,t,15.44,16.10);red(F,'W28_',1125,225,740,t,15.74,16.10,depth=16)
        red(F,'W30_',300,470,620,t,JB,16.94);red(F,'W6_',1660,470,600,t,16.48,16.94)
    C.z,C.x,C.y=cz;return F
# ---------------------------------------------------------------- one take: his face, the money, back to the car, and in again
KT=4.6
def cam(t):
    "scale (per pixel of the standing photo) and where its point (240,46) - above his cap - lies"
    a=tz((t-18.72)/.86);b=tz((t-20.84)/.62);c=ss(E0,EC[0],t)
    lg=lambda x,y,q:math.exp(mix(math.log(x),math.log(y),q))
    s=lg(lg(3.55*(1+.030*(t-17.4)),1.60*(1+.020*(t-19.5)),a),3.05,b);X=mix(mix(395,402,a),945,b);Y=mix(mix(58,66,a),70,b)
    s2,Y2=mix(s,2.30,c),mix(Y,96,c);return s2*(1+.010*bt(t)),mix(X,930,c),Y2
def man(F,t,up=0):s,X,Y=cam(t);ph(F,'eT',s/KT,240*KT,46*KT,X,Y+900*up,sh=.32)
_a8=globals()
fn(_s,'s8',("    shot(F,8,max(t,17.36),Z8,X8,Y8+900*up,rim=0,fr=60,rk=.15,shade=.2)","    man(F,t,up)\n    pile(F,t)"),("f=1-ss(20.80,21.0,t)","f=1.;cx+=1900*ei(20.70,21.10,t)"),("        blk(F,'W8_',1480,420,860,t,17.98,18.74,depth=12);red(F,'W9_',1480,790,800,t,18.38,18.78,depth=16)","        blk(F,'W8_',1510,390,780,t,17.98,18.74,depth=12)"),("    return F","    if words:write(F,'W9_',1440,800,800,t,18.38,18.78,col=RED,side=BLK,depth=18)\n    return F"))
def s9(t,words=True):
    F=room();man(F,t)
    if words:u=ss(E0,EC[0],t);red(F,'W31_',960,mix(765,860,u),mix(980,450,u),t,LE,30.,depth=16,side=mix(BLK,WHT,.0))
    a=lean(t)
    if abs(a)>.002:c,s=math.cos(a)*1.0,math.sin(a);z=1+abs(a)*.62;M=f32([[c*z,-s*z,0],[s*z,c*z,0]]);M[:,2]=A([960,700])-M[:,:2]@A([960,700]);F=cv2.warpAffine(F,M,(W,H),borderMode=cv2.BORDER_REPLICATE)
    return F
# ---------------------------------------------------------------- the last picture of the tape: the two of them, side by side
_lab=lab
def lab(t):
    if t<24.27:return _lab(t)
    q=t-24.27;F=full(RED);d=np.hypot(gx_-960,gy_-330);F*=(1.12-.42*np.clip(d/1000,0,1))[...,None];ph(F,'eD',.76*(1+.035*q)*(1+.05*math.exp(-q*9)),960,240,960,150,sh=.45);F*=(1-.93*np.clip((gy_-560)/300,0,1)**1.1)[...,None]
    n=int(round(t*FPS));g=np.random.default_rng(n);k=math.exp(-q*9)
    for _ in range(3 if k>.12 else 0):y=int(g.uniform(0,H-90));h=int(g.uniform(16,80));F[y:y+h]=np.roll(F[y:y+h],int(g.uniform(-70,70)),1);F[y:y+5]=F[y:y+5]*.3+.7
    return F
film8=film
def film(t):
    if GA<=t<E0:
        look();F=s8(t) if t<21.14 else s9(t);line(F,[('W29_',20.86)],mix(1480,1560,ss(20.86,21.4,t)),250,600,t,21.40);return F
    return film8(t)
exec(_w[_w.index('MB=(('):].replace('g7/','g10/').replace('(18.7,19.4,6)','(18.7,19.62,7),(20.70,GA,6)').replace('(GA,GB,7)','(GA,21.5,7)'))
