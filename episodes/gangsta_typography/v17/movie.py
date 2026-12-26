"Gangsta v17: one Ice Cube clip, the rest photographs; the great passages take their time"
import sys;sys.path[:0]=['g6']
_y=open('g6/movie.py').read();exec(_y[:_y.index("_g=_z[_z.index('def frame(n):')")].replace('g6/main.mp4','g7/main.mp4').replace("('g6','g5')","('g7','g6','g5')"))
def tz(u,r=.30):
    "soft start, even speed, soft stop: no rush in the middle"
    u=cl(u);k=2*r*(1-r);return u*u/k if u<r else (u-r/2)/(1-r) if u<1-r else 1-(1-u)**2/k
def nest(outer,inner,t,a,b,px,py,rx,ry,Zm):
    u=tz((t-a)/(b-a))**1.10;z=math.exp(math.log(Zm)*u);cx,cy=mix(px,960,u),mix(py,540,u)
    look(z,px,py,cx,cy);F=outer(t);d=np.hypot((gx_-cx)/(rx*z),(gy_-cy)/(ry*z)) if ry else None;look(z/Zm,960,540,cx,cy);I=inner(t);look();return F,I,d,u,z,cx,cy
# ---------------------------------------------------------------- photographs
_np=npy
@lru_cache(None)
def npy(k):
    if not k.startswith('c') or k=='cubeL':return _np(k)
    x=cv2.imread(f'g7/{k}.png').astype(f32)/255;a=np.clip((np.load(f'g7/{k}_m.npy')-.18)/.74,0,1).astype(f32);g=x@f32([.18,.50,.32]);lo,hi=np.percentile(g[a>.8],[1.,99.3]);g=np.clip((g-lo)/(hi-lo),0,1)**dict(cA=.62,cD=.74)[k];g=.55*g+.45*g*g*(3-2*g);g=np.clip(g+.25*(g-G(g,3)),0,1);return np.dstack([g,a]).astype(f32)
def shadow(F,k,s,u,v,X,Y,dx,dy,op):
    P=npy(k);sh=np.zeros((H,W),f32);z=s*C.z;g=warp(P[...,1],A([[z,0,(X+dx-u*s)*C.z+C.x],[0,z,(Y+dy-v*s)*C.z+C.y]]))
    if g:sh[g[1]]=g[0]
    F*=(1-op*cv2.resize(G(cv2.resize(sh,(W//4,H//4)),7),(W,H)))[...,None]
def s0(t):
    "the camera leaves the microphone and finds him; the words stand where he sings"
    F=room();e=eo(-.10,1.15,t);s=.76*(1+.62*(1-e)+.035*t+.010*bt(t));u,v=548,676;X,Y=mix(560,712,e),mix(560,498,e);shadow(F,'cD',s,u,v,X,Y,-20,24,.34);foto(F,'cD',s,u,v,X,Y)
    line(F,[('W25_',.16),('W0_',.28)],420,150,560,t,9.);blk(F,'W1_',420,400,470,t,.62,9.,col=BLK);return F
def s2(t,words=True):
    "black, and he comes out of it: the light opens on his face"
    r=np.hypot((wx()-900)/1.15,wy()-420);p=.34+.12*bt(t,5.);F=full(A([.030,.026,.030],f32))+(np.exp(-(r/540)**2)*p)[...,None]*RED;li=ss(3.30,3.80,t)
    P=npy('cA');h,w=P.shape[:2];im=once('cArim',lambda:np.dstack([P[...,0],P[...,1],np.clip(P[...,1]-cv2.warpAffine(G(P[...,1],14),f32([[1,0,20],[0,1,12]]),(w,h),borderMode=cv2.BORDER_REPLICATE),0,1)]).astype(f32))
    s=.70*(1+.060*(t-3.4)+.014*bt(t));u,v=1010,700;X,Y=930,392;q=warp(im,mat(X+(w/2-u)*s,Y+(h/2-v)*s,s,s,0,w,h))
    if q:
        q,S=q;x=(gx_[S]-C.x)/C.z;y=(gy_[S]-C.y)/C.z;l=np.exp(-(np.hypot((x-900)/620,(y-380)/520))**2.6)*np.clip((1640-x)/240,0,1);a=np.clip(q[...,1],0,1)*np.clip((X+(w-u)*s-x)/190,0,1);c=(q[...,0]*(.05+1.02*l)*(.30+.70*li))[...,None]*WHT+(np.clip(q[...,2],0,1)*(.35+.65*l)*(.7+.3*li)*np.clip((1500-x)/300,0,1))[...,None]*RED*.9;F[S]=F[S]*(1-a[...,None])+c*a[...,None]
    y=np.clip((wy()-700)/420,0,1)[...,None];F*=1-.55*y
    if words:line(F,[('W25_',3.98),('get?',4.12)],1590,300,440,t,4.42,col=WHT);hello(F,t)
    return F
# ---------------------------------------------------------------- the passages
D0,D1=1.10,2.10;L0,L1=3.08,4.06;OA,OB=4.60,5.38;SA=7.02;HA,HE=9.22,10.10;TA,TB=10.84,11.94;GA,GB=20.88,21.28
fn(_y,'dive',('u=u*u*(3-2*u);u=u**1.30','u=tz(u)**1.12'),('D0+.12,D0+.20','D0+.10,D0+.30'))
fn(_y,'glass',('u=u*u*(3-2*u);u=u**1.25','u=tz(u)**1.10'))
fn(_y,'headlight',('a,b=9.44,9.86','a,b=HA,HE'),('u=u*u*(3-2*u);u=u**1.2','u=tz(u)**1.10'))
fn(_y,'s4',('mix(1450,SUN[0],o),mix(620,SUN[1],o)','mix(1520,SUN[0],o),mix(745,SUN[1],o)'),('o=ss(7.14,7.52,t)','o=ss(SA,7.60,t)'),('gd=ss(7.24,7.56,t)','gd=ss(7.24,7.80,t)'))
fn(_y,'pac',('eo(7.40,7.70,t)','eo(7.50,8.00,t)'))
fn(_y,'s5',("t,11.38,11.86,ang","t,11.38,12.10,ang"),('ss(11.86,12.2,t)','ss(12.00,12.36,t)'),("t,11.80);line","t,11.80);line"))
fn(_s,'slip',('(q-14.64)/.42','(q-14.60)/.62'))
fn(_s,'s3',('fl=60*u','fl=150*u'),('ei(7.16,7.52,t)','ei(7.16,7.62,t)'))
fn(_z,'tapeview',('(t-ZA)/.72))**3','(t-ZA)/1.05))**3'),('cl((t-25.06)/.55)**2.3','cl((t-24.84)/.77)**1.75'),('t-ZA-.6','t-ZA-.9'))
def film(t):
    look()
    if t<D0:F=s0(t);s0_top(F,t);return F
    if t<D1:return dive(t)
    if t<L0:return s1(t)
    if t<L1:F=glass(t);thanks(F,t);return F
    if t<OA:F=s2(t);thanks(F,t);return F
    if t<OB:
        ox,oy,r,q=ocentre();Zm=1150/r;F,I,_,u,z,cx,cy=nest(s2,s3,t,OA,OB,ox,oy,1,0,Zm);w=word('W15_',False,900);s=HW/(w['w']-60);look(z,ox,oy,cx,cy);m=np.zeros((H,W),f32);r_=warp(q,mat(HX,OY,s,s,0,w['w'],w['h']));look()
        if r_:m[r_[1]]=r_[0]
        m*=ss(.0,.10,u);return F*(1-m[...,None])+I*m[...,None]
    if t<SA:return s3(t)
    if t<7.88:
        A_=s3(t);B=s4(t);o=ss(SA,7.60,t);cx,cy,r=mix(1520,SUN[0],o),mix(745,SUN[1],o),SUN[2]*o*(1+.030*bt(t))+72*(1-o)*o+2.5;m=disc(cx,cy,mix(0,2600,ss(7.34,7.88,t)) if t>7.52 else r,8);k=ss(7.52,7.80,t);m=np.maximum(m,k)[...,None];return np.minimum(A_,1.2)*(1-m)+B*m
    if t<HA:return s4(t)
    if t<HE:return headlight(t)
    if t<10.36:return s5p(t)
    if t<10.76:return slide(s5p,s5q,t,10.36,10.76)
    if t<TA:return s5q(t)
    if t<TB:return watch(t)
    if t<14.60:return film15(t)
    if t<15.22:return slip(s6(t),s7(t),t)
    if t<GA:return film15(t)
    if t<GB:
        u=tz((t-GA)/(GB-GA));z=math.exp(math.log(R89)*u);gx,gy=mix(X8+Z8*355,X9+Z9*485,u),mix(Y8+Z8*335,Y9+Z9*300,u);look(z,X8+Z8*355,Y8+Z8*335,gx,gy);A_=s8(t);look(z/R89,X9+Z9*485,Y9+Z9*300,gx,gy);B=s9(t);look();w=ss(.40,.62,u);F=A_*(1-w)+B*w
        if t>20.8:line(F,[('W29_',20.86)],mix(1480,1560,ss(20.86,21.4,t)),300,640,t,21.40)
        return F
    return film15(t)
def watch(t):
    "into the watch: its hands run, and behind the dial the trip is already turning"
    F,I,d,u,z,cx,cy=nest(s5q,s5,t,TA,TB,*WAT,20,23,34.);X=(gx_-cx)/(20*z);Y=(gy_-cy)/(23*z);px=20*z;op=1+.75*ss(.88,1.,u);m=(np.clip((op-d)*px*.5+.5,0,1)*ss(.05,.35,u))[...,None];F=F*(1-m)+I*m
    k=ss(3.2,7.,z)                                                                  # close up the dial is drawn, sharp at any size
    if k<=0:return F
    th=np.arctan2(X,-Y);ln=lambda v,w:np.clip((w-np.abs(v))*px*.8+.5,0,1);ring=np.clip((d-op)*px*.5+.5,0,1)*np.clip((1.72-d)*px*.5+.5,0,1)
    g=.045+.05*np.exp(-((th+.8)/.5)**2)+.05*np.exp(-((th-2.3)/.5)**2);c=np.repeat(g[...,None],3,2)
    a5=(th/(math.pi/30)+.5)%1-.5;a1=(th/(math.pi/6)+.5)%1-.5;q=ln(a5*d*math.pi/30,.010)*ln(d-1.17,.05)*.75;b=ln(a1*d*math.pi/6,.045)*ln(d-1.20,.105);w=np.maximum(q,b)[...,None];c=c*(1-w)+w*WHT
    e=ln(d-1.50,.045);c=c*(1-e[...,None])+e[...,None]*(.42+.40*np.cos(2*(th-.6)))[...,None]*WHT;e=ln(d-1.40,.012);c=c*(1-e[...,None])+e[...,None]*RED
    r=(ring*k)[...,None];F=F*(1-r)+c*r;h=k*(1-ss(.58,.78,u))
    if h>0:
        q=t-TA
        for an,l,wd,col in((.9+.9*q,.55,.050,BLK),(2.4+4.*q,.80,.036,BLK),(5.+10.*q,.92,.014,RED)):
            sx,sy=math.sin(an),-math.cos(an);al=X*sx+Y*sy;ac=X*sy-Y*sx;v=(ln(ac,wd)*np.clip((al+.16)*px*.8+.5,0,1)*np.clip((l-al)*px*.8+.5,0,1)*h)[...,None];F=F*(1-v)+v*col
        v=(np.clip((.07-d)*px*.8+.5,0,1)*h)[...,None];F=F*(1-v)+v*RED
    return F
MB=((0,.6,6),(.6,D0,3),(D0,D1,12),(L0,L1,12),(OA,OB,12),(5.42,5.70,8),(6.08,6.28,5),(6.5,6.76,16),(SA,8.0,9),(8.0,8.76,2),(8.76,9.10,16),(9.10,HA,2),(HA,HE,12),(10.36,10.8,2),(TA,TB,12),(12.6,12.94,14),(16.18,16.32,3),(16.86,17.14,14),(17.14,17.36,4),(17.36,17.8,20),(18.7,19.4,6),(GA,GB,7),(E0,EC[0]+.04,16),(EC[1]-.17,EC[1]+.04,14),(22.36,22.5,3),(ZA,ZA+1.0,9),(23.3,24.84,3),(24.84,ZB,12),(ZB,ZB+.4,5),(ZB+.4,30,2))
_g=_z[_z.index('def frame(n):'):_z.index("if __name__=='__main__'")];_i=_g.index('for a,b,k in(')+len('for a,b,k in');exec(_g[:_i]+' MB'+_g[_g.index(':\n',_i):])
exec(_z[_z.index("if __name__=='__main__'"):].replace('g5/','g7/'))
