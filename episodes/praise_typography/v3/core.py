import sys,os;sys.path[:0]=['h3','pl']
from eng import *
from shots import S
FPS=30000/1001;T0=45.6-69/FPS;END=93.75;N=1512;K=4/3;C2=67.4317
PG=A(.955,.962,.966);INK=A(.045,.04,.045);R_=A(.09,.05,.86);W_=A(.97,.98,.985);LUM=A(.14,.44,.42)
fr3=lambda t:t*FPS
fr2=lambda t:(t-C2)*FPS
@lru_cache(12)
def src(c,j):
    q=f'pl/f/{c}/{int(j):05d}.png';x=cv2.imread(q if c==3 and 1819<=j<=1830 else q[:-3]+'jpg');return x.astype(f32)/255
@lru_cache(12)
def mt(n,j):return cv2.imread(f'pl/m/{n}_{int(j):05d}.png',0).astype(f32)/255
@lru_cache(None)
def lev(n):
    c,a,b=S[n][:3];L=[]
    for j in(a+2,(a+b)//2,b-2):
        q=src(c,j)[::4,::4]@LUM;m=mt(n,j)[::4,::4]>.7;L+=list(q[m])
    return tuple(np.percentile(L,[1.2,98.3]))
KEEP=dict(hood2=1,rap=4,shade=0,pdoor=3,point=1,f1=0,f2=0,f3=0,ldn=0,walk=3,spin=1,hood=1,pray=1,hands=5)
HI=dict(hood2=(.0,.62,.72),hood=(.0,.62,.72),tee=(.02,.94,1.),cool=(.02,.92,.92),hands=(.01,.55,.78),pray=(.02,.66,.85),cash=(.0,.30,.75))
def TQ(x):
    y=cv2.blur(cv2.resize(x,(960,540),interpolation=3),(13,13));b,m,r=y[...,0],y[...,1],y[...,2];mx=y.max(2);sat=(mx-y.min(2))/(mx+.03);hue=(m-b)/(r-b+.02);return cv2.resize(np.maximum(ss(.16,.32,sat)*ss(.30,.46,hue),ss(.62,.72,sat)*ss(.20,.27,hue)),(1920,1080))
COAT=False
def tonec(x,lo,hi,gm,keep=1.,blown=False,loose=True):
    hz=keep==5;tan=keep==4;keep=1 if tan or hz else keep
    ''
    l=x@LUM;g=cn((l-lo)/(hi-lo),0,1)**gm;g=.45*g+.55*g*g*(3-2*g);g=cn(g+.55*(g-G(g,1.7))+.22*(g-G4(g,14)),0,1)
    y=cv2.blur(x,(5,5));b,m,r=y[...,0],y[...,1],y[...,2];mx=y.max(2);sat=(mx-y.min(2))/(mx+.03);hue=(m-b)/(r-b+.02)
    w=ss(.76,.87,sat)*ss(.09,.24,r)*ss(.10,.24,hue)*(r>b)*(keep in(1,3));rd=ss(.16,.30,r-m)*ss(.10,.26,r-b)*ss(.40,.55,r)*(keep==2)
    if keep==1:
        a=cv2.blur(x,(9,9));r9,s1=a[...,2],(a[...,2]-a[...,0])/(a[...,2]+.004);w0=w;w=np.maximum(w,ss(.84,.93,s1)*ss(.025,.075,r9))
        o=cv2.resize(np.uint8(w>.30),(960,540),interpolation=0);k,L=cv2.connectedComponents(o);h=cv2.resize(w0,(960,540),interpolation=3)>.55
        z=np.bincount(L.ravel(),minlength=k).astype(f32);v_=np.bincount(L.ravel(),weights=h.ravel(),minlength=k)/z;v_[0]=1;ok=cv2.resize(((v_>.10)[L]).astype(f32),(1920,1080));w=np.maximum(w0,w*ok) if loose else w0
        q=cv2.resize(w,(480,270),interpolation=3);q=cv2.morphologyEx(q,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(51,51) if tan else (31,31)));w=np.maximum(w,cv2.resize(G(q,2),(1920,1080))*(TQ(x) if tan else ss(.40,.55,sat))*ss(.05,.13,r)*(r>b))
    if COAT:
        a=cv2.blur(cv2.bilateralFilter(x,9,.08,5),(5,5));q_=(a[...,2]-a[...,0])/(a[...,2]+.012);h_=(a[...,1]-a[...,0])/(a[...,2]-a[...,0]+.012);w=np.maximum(w,ss(.60,.76,q_)*ss(.018,.045,a[...,2])*np.maximum(ss(.42,.50,h_),ss(COAT-20,COAT+50,Y_[:1080,:1920])))
    if hz:
        a=cv2.blur(cv2.bilateralFilter(x,7,.08,4),(5,5));rr=a[...,2]-a[...,0];q_=rr/(a[...,2]+.012);gb=a[...,1]-a[...,0];w=ss(.52,.68,q_)*ss(.001,.014,gb)*ss(.045,.10,a[...,2])
        z=cv2.resize(w,(480,270),interpolation=3);z=cv2.morphologyEx(z,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(25,25)));z=cv2.morphologyEx(z,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(7,7)));w=np.maximum(w,cv2.resize(G(z,1.5),(1920,1080))*ss(.36,.52,q_)*ss(-.004,.006,gb)*ss(.03,.07,a[...,2]))
    if blown:w=np.maximum(w,.92*cv2.resize(G(cv2.dilate(q,np.ones((9,9))),3),(1920,1080))*ss(.42,.58,r)*ss(.02,.08,r-b))
    global YL;YL=w
    w=G(w,2.2);rd=G(rd,1.2);c=g[...,None]*A(.985,.99,1.);v=cn(cn((r-.02)/.62,0,1)*.62+.50*g,0,1.1);yl=v[...,None]*A(.085,.70,1.)+cn(v-.8,0,1)[...,None]*.5
    
    if keep==1:
        tn=ss(.05,.12,r-b)*ss(.22,.34,hue)*ss(.16,.30,r)*(1-w)*0;tn=G(tn,3);c=c*(1-tn[...,None]*A(.42,.17,.03));v=np.maximum(v,.74*cn(r9/.62,0,1)**.62);v=cn(v*1.28,0,1.1) if hz else v;yl=v[...,None]*A(.085,.70,1.)+cn(v-.8,0,1)[...,None]*.5
    c=c*(1-w[...,None])+yl*w[...,None];c=c*(1-rd[...,None])+(R_*(.45+.9*g[...,None]))*rd[...,None];return cn(c,0,1).astype(f32)
def fin(n,c,g,m,lo,hi,gm):
    ''
    global COAT;COAT=dict(pray=440,spin=270,pdoor=int(np.argmax((m>.5).sum(1)>8))+105).get(n,0)
    o=tonec(g,lo,hi,gm,KEEP.get(n,2 if c==2 else 0),n=='hood2',n not in('point','pray'))
    if n in('hood2','point','spin','rap','pray'):
        y=cv2.resize(YL,(960,540),interpolation=3)>.35;k=cv2.resize(m,(960,540),interpolation=3)>.5;l=cv2.resize(cv2.blur(g@LUM,(5,5)),(960,540),interpolation=3)
        d1=cv2.distanceTransform(np.uint8(k),2,5);d2=cv2.distanceTransform(np.uint8(~y),2,5);T_=dict(hood2=20,rap=7,spin=8,point=10,pray=7)[n];z=np.uint8((d1+d2<T_)&~y&(l<.17));
        if n=='hood2':z[:308]=0
        q,L=cv2.connectedComponents(np.uint8(z&(d1>0)));t_=np.zeros(q,bool);t_[np.unique(L[(d1>0)&(d1<2.5)])]=1;t_[0]=0;z=np.uint8(t_[L])
        z=cv2.resize(G(cv2.dilate(z,np.ones((3,3))).astype(f32),.8),(1920,1080));m=m*(1-cn(z*1.3,0,1))
        b=cv2.resize(m,(960,540),interpolation=3);b=cv2.dilate(cv2.erode(b,np.ones((7,7)),borderType=cv2.BORDER_REPLICATE),np.ones((9,9)));m=np.minimum(m,cv2.resize(G(b,1),(1920,1080)))
    if n=='spin':
        y=cv2.resize(YL,(960,540),interpolation=3)>.5;k=np.uint8(cv2.resize(m,(960,540),interpolation=3)>.5);l=cv2.resize(cv2.blur(o,(3,3)).min(2),(960,540),interpolation=3);d1=cv2.distanceTransform(cv2.copyMakeBorder(k,1,1,1,1,1),2,5)[1:-1,1:-1];d2=cv2.distanceTransform(np.uint8(~y),2,5)
        z=np.uint8((d1<17)&(d2<17)&(d2>0)&(l>.42)&(Y_[:540,:960]>45));z=cv2.resize(G(cv2.dilate(z,np.ones((3,3))).astype(f32),1.3),(1920,1080))[...,None];o=o*(1-z)+z*cn(.55+.42*o.max(2,keepdims=True),0,1)*A(.085,.70,1.)
        m=m*ss(.15,.75,cv2.GaussianBlur(cv2.erode(np.uint8(m>.5),np.ones((5,5)),borderValue=1).astype(f32),(0,0),1.2))
    if c==2 or n in('kit','cool','tee','spin','walk','pdoor','rap','point','hood2'):
        z=11 if n in('tall','step','trio','walk','pdoor') else 25 if n in('spin','rap','point','hood2') else 9;g_=9 if z==25 else 4.5;i_=cv2.erode(np.uint8(m>.92),cv2.getStructuringElement(2,(z,z)),borderValue=1).astype(f32);w=cv2.GaussianBlur(i_,(0,0),g_);e=np.dstack([cv2.GaussianBlur(o[...,k]*i_,(0,0),g_) for k in range(3)])/(w[...,None]+1e-4)
        b=(ss(.02,.12,w)*(1-cv2.GaussianBlur(i_,(0,0),1.)))[...,None];o=o*(1-b)+np.minimum(o,e*1.05+.03)*b
        if n=='tee':q=b*ss(.45,.62,e.min(2,keepdims=True));o=o*(1-q)+np.maximum(o,e*.94)*q
        if n in('tall','step','trio'):m=m*ss(.10,.45,cv2.GaussianBlur(cv2.erode(np.uint8(m>.6),np.ones((3,3)),borderValue=1).astype(f32),(0,0),1.1))
    return np.dstack([o*m[...,None],m]).astype(f32)
@lru_cache(10)
def pic(n,j):
    ''
    c,a,b=S[n][:3];j=int(cl(j,a,b));lo,hi=lev(n);gm=.86
    if n in HI:lo,hi,gm=HI[n]
    e0,e1=(.50,.44) if n in('tall','step','trio') else (.40,.54) if c==2 else (.22,.70);m=cn((mt(n,j)-e0)/e1,0,1)
    if n in('spin','pdoor'):b=cv2.dilate(cv2.erode(m,np.ones((9,9)),borderType=cv2.BORDER_REPLICATE),np.ones((13,13)));m=np.minimum(m,G(b,1))
    return fin(n,c,src(c,j),m,lo,hi,gm)
_R=None
def rife(a,b,t):
    global _R
    if _R is None:
        import onnxruntime as ort;o=ort.SessionOptions();o.intra_op_num_threads=1;_R=ort.InferenceSession('rife/rife49.onnx',o,providers=['CPUExecutionProvider'])
    h,w=a.shape[:2];pd=lambda v:cv2.copyMakeBorder(v,0,(-h)%64,0,(-w)%64,cv2.BORDER_REPLICATE).transpose(2,0,1)[None].astype(f32)
    return _R.run(None,dict(img0=pd(a),img1=pd(b),timestep=np.float32([t])))[0][0].transpose(1,2,0)[:h,:w]
@lru_cache(4)
def at(n,x):
    ''
    c,a,b=S[n][:3];x=cl(x,a,b);w=2 if n=='cool' else 1;j=a+w*int((x-a)/w);u=(x-j)/w
    if u<.07 or j>=b:return pic(n,j)
    if u>.93:return pic(n,j+w)
    q=f'pl/i/{n}_{x:.3f}'
    if not os.path.exists(q+'.png'):
        g=cn(rife(src(c,j),src(c,j+w),u),0,1);sm=lambda v:np.repeat(cv2.resize(v,(960,540),interpolation=3)[...,None],3,2);m=cn(cv2.resize(rife(sm(mt(n,j)),sm(mt(n,j+w)),u)[...,1],(1920,1080),interpolation=2),0,1)
        cv2.imwrite(q+'.jpg',np.uint8(g*255+.5),[1,96]);cv2.imwrite(q+'.t.png',np.uint8(m*255+.5));os.replace(q+'.t.png',q+'.png')
    g=cv2.imread(q+'.jpg').astype(f32)/255;m=cn((cv2.imread(q+'.png',0).astype(f32)/255-.25)/.62,0,1);lo,hi=lev(n);gm=.86
    if n in HI:lo,hi,gm=HI[n]
    return fin(n,c,g,m,lo,hi,gm)
@lru_cache(None)
def ctr(n):
    ''
    c,a,b=S[n][:3];J,V=[],[]
    for j in range(a,b+1):
        x=cv2.imread(f'pl/s/{n}_{j:05d}.png',0)
        if x is None:continue
        q=(x[:330]>128).sum(0) if n not in('step','trio','walk') else (x>128).sum(0)
        if q.sum()>500:J.append(j);V.append((q*np.arange(960)).sum()/q.sum()*2)
    v=np.interp(np.arange(a,b+1),J,V);p=np.pad(v,12,mode='reflect',reflect_type='odd');k=np.exp(-(np.arange(-12,13)/5.)**2/2);v=np.convolve(p,k/k.sum(),'valid');return lambda j:float(np.interp(j,np.arange(a,b+1),v))
@lru_cache(3)
def realpic(n,x,sx=None,sy=0,sr=0):
    ''
    c,a,b=S[n][:3];x=cl(x,a,b);j=int(x);u=x-j
    if u<.07 or j>=b:g,m=src(c,j),mt(n,j)
    elif u>.93:g,m=src(c,j+1),mt(n,j+1)
    else:
        at(n,x);q=f'pl/i/{n}_{x:.3f}';g=cv2.imread(q+'.jpg').astype(f32)/255;m=cv2.imread(q+'.png',0).astype(f32)/255
    m=cn((m-.25)/.62,0,1);lo,hi=lev(n);gm=.86
    if n in HI:lo,hi,gm=HI[n]
    global COAT;COAT=float(np.interp(x,(1573,1575.5,1579),(760,640,440))) if n=='pray' else 0
    o=tonec(g,lo,hi,gm,KEEP.get(n,0),False,n not in('point','pray'));y=YL
    l=G(g@LUM,1.6);p0,p1=np.percentile(l[::8,::8],[2,96]);l=cn((l-p0)/(p1-p0),0,1);bg=.30+.68*l**.8;bg=bg*(1-.16*cn(np.hypot((X_[:1080,:1920]-960)/1100,(Y_[:1080,:1920]-480)/760)-.55,0,1))
    bg=bg+(1-bg)*.50*(1-ss(60,430,Y_[:1080,:1920]));B=bg[...,None]*A(.985,.992,1.)
    if sx:
        d=np.hypot(X_[:1080,:1920]-sx,Y_[:1080,:1920]-sy);h=np.clip(d-sr,0,None);mm=np.maximum.accumulate(cn(m*1.2,0,1),0) if n=='pray' else m;h=h+mm*400;k=(cn(sr-d+.5,0,1)*.97*(1-mm))[...,None];B=B*(1-.32*np.exp(-h/150))[...,None]+(.32*np.exp(-h/150)*bg)[...,None]*R_*1.05;B=B*(1-k)+k*R_*(.18+.90*bg[...,None])
    near=cn(cv2.resize(G(cv2.dilate(cv2.resize(m,(480,270),interpolation=3),np.ones((11,11))),2.5),(1920,1080))*1.2,0,1);w=np.maximum(m,near*y)[...,None]
    return cn(B*(1-w)+o*w,0,1).astype(f32)
def place(n,x,s,cx,cy,ox=960,oy=1080,**k):
    P=realpic(n,round(x*8)/8,**k);s*=K;return cn(cv2.warpAffine(P,A((s,0,cx*K-s*ox),(0,s,cy*K-s*oy)),(W,H),flags=cv2.INTER_CUBIC,borderMode=1),0,1)
def fig(F,n,x,cx,cy,s,ox=960,oy=540,op=1.,sh=.30,ang=0.,crop=None,flip=False):
    ''
    P=at(n,round(x*8)/8)
    if crop:P=P.copy();P[crop:]=0
    if flip:P=P[:,::-1];ox=1920-ox
    s*=K;co,si=math.cos(ang)*s,math.sin(ang)*s;m=np.array([[co,-si,cx*K-co*ox+si*oy],[si,co,cy*K-si*ox-co*oy]]);r=warp(P,m,cv2.INTER_CUBIC if s>1.05 else 1)
    if r is None:return
    q,z=r;q=cn(q,0,1)
    if sh:
        a=np.zeros((H//8,W//8),f32);t=(slice(z[0].start//8,z[0].start//8+max(1,q.shape[0]//8)),slice(z[1].start//8,z[1].start//8+max(1,q.shape[1]//8)));k=a[t].shape;a[t]=cv2.resize(q[...,3],(k[1],k[0]),interpolation=3);a=np.maximum(cv2.warpAffine(G(a,5),A((1,0,4),(0,1,3)),(W//8,H//8))*.75,cv2.warpAffine(G(a,13),A((1.04,0,8),(0,1.04,0)),(W//8,H//8)));F*=1-min(.62,sh*1.75)*op*cv2.resize(a,(W,H),interpolation=1)[...,None]
    a=q[...,3:]*op;F[z]=F[z]*(1-a)+q[...,:3]*op
@lru_cache(None)
def _vig():return (1-.075*np.clip(np.hypot((X_-1280)/1467,(Y_-690)/900),0,1.4)**2.2)[...,None].astype(f32)
_pp=lambda k:1+(cv2.resize(paper()[60:1140,60:1980],(W,H),interpolation=2)-1)[...,None]*k
@lru_cache(None)
def _pw():p=_pp(.55);return np.clip(PG*p*_vig(),0,1).astype(f32)
@lru_cache(None)
def _pr():p=_pp(1.1);d=np.exp(-(((X_-1280)/1500)**2+((Y_-650)/900)**2))[...,None];return np.clip(R_*p*(.80+.26*d),0,1).astype(f32)
_T=0.
@lru_cache(12)
def _room(n):
    ''
    A_=np.load(f'pl/ph/R_{n.lower()}.npy').astype(f32);return np.ascontiguousarray(A_[:,::-1]) if n.isupper() else A_
def roomg(n,z=0.):
    a=_room(n);s=W/2688*(1.035+z+.022*math.sin(_T*.9+ord(n[0]))) ;dx=16*math.sin(_T*.7+1.3*ord(n[0]));m=A((s,0,W/2-s*1344+dx),(0,s,H/2-s*756));return cv2.warpAffine(a,m,(W,H),flags=1,borderMode=cv2.BORDER_REPLICATE)
def white(n='a',k=1.,z=0.):
    g=roomg(n,z)[...,None];return cn((g*.985+.01)*k*A(.985,.992,1.),0,1).astype(f32)
def red(n='c',z=0.):
    g=roomg(n,z)[...,None];return cn(R_*(.10+.98*g)+A(.10,.13,.10)*ss(.88,1.02,g),0,1).astype(f32)
def sun(F,x,y,r,col=None,op=1.):
    ''
    if r<=1:return
    x,y,r=x*K,y*K,r*K;d=np.hypot(X_-x,Y_-y);a=(cn(r-d+.5,0,1)*op)[...,None];o=np.clip(d-r,0,None);h=((np.exp(-o/60)*.30+np.exp(-o/300)*.10)*op)[...,None]
    c0=R_ if col is None else col;l=F.mean(2,keepdims=True);c=c0*(1.05-.16*cn((Y_-y+r)/(2*r),0,1)+.07*np.exp(-(d/(r*.7))**2))[...,None]*(.80+.22*l)
    F*=1-h;F+=h*c0*(.35+.75*l);F*=1-a;F+=a*c
def duo(g):
    ''
    g=g[...,None];return (R_*cn(g/.55,0,1)**1.15*1.04+(W_-R_)*cn((g-.60)/.40,0,1)**1.3).astype(f32)
def full(c,j,lo,hi,gm=.9,s=1.,ox=960,oy=540,cx=960,cy=540,mode='w',ang=0.,box=None):
    ''
    x=src(c,j)
    if box:x=x[box[1]:box[3],box[0]:box[2]];ox-=box[0];oy-=box[1]
    l=x@LUM;g=cn((l-lo)/(hi-lo),0,1)**gm;g=cn(g+.5*(g-G(g,1.7))+.2*(g-G4(g,14)),0,1);k=s*K;co,si=math.cos(ang)*k,math.sin(ang)*k
    m=A((co,-si,cx*K-co*ox+si*oy),(si,co,cy*K-si*ox-co*oy));g=cn(cv2.warpAffine(g,m,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0,1)
    return duo(g) if mode=='r' else (g[...,None]*A(.97,.985,1.)*.985+.012).astype(f32)
def blend(A_,B,a):
    a=a[...,None] if a.ndim==2 else a;return A_*(1-a)+B*a
def shiftim(F,dx=0,dy=0,s=1.,ang=0.,cx=960,cy=540,bv=None):
    k=(math.cos(ang)*s,math.sin(ang)*s);cx*=K;cy*=K;m=A((k[0],-k[1],cx-k[0]*cx+k[1]*cy+dx*K),(k[1],k[0],cy-k[1]*cx-k[0]*cy+dy*K));return cv2.warpAffine(F,m,(W,H),flags=1,borderMode=cv2.BORDER_REPLICATE if bv is None else cv2.BORDER_CONSTANT,borderValue=bv if bv is not None else 0)
def mblur(F,dx,dy):
    n=int(max(abs(dx),abs(dy))*K)
    if n<3:return F
    n=min(n,160)|1;s=4;q=cv2.resize(F,(W//s if abs(dx)>abs(dy) else W,H if abs(dx)>abs(dy) else H//s),interpolation=3);k=max(1,n//s);q=cv2.blur(q,(k,1) if abs(dx)>abs(dy) else (1,k));return cv2.resize(q,(W,H),interpolation=1)
def zblur(F,cx,cy,a):
    ''
    if a<.01:return F
    o=F.copy()
    for i in range(1,5):o+=shiftim(F,0,0,1+a*i/4,0,cx,cy)
    return o/5
io=lambda a,b,t:(lambda u:u*u*(3-2*u))(cl((t-a)/(b-a)))
iq=lambda a,b,t:(lambda u:u**5*0+(8*u**4 if u<.5 else 1-8*(1-u)**4))(cl((t-a)/(b-a)))
def lerpk(t,*k):
    ''
    for (a,x),(b,y) in zip(k,k[1:]):
        if t<=b:u=cl((t-a)/(b-a));u=u*u*(3-2*u);return x+(y-x)*u
    return k[-1][1]
def logo(F,cx,cy,size,op,mid=None):
    cx,cy,size=cx*K,cy*K,size*K;a,b,c=width('godrap',size,'r'),size*.17,width('tv',size,'r');x=cx-(a+b*2+c)/2;s=(slice(max(0,int(cy-size)),min(H,int(cy+size))),slice(max(0,int(x-30)),min(W,int(x+a+b*2+c+30))))
    q=F[s].mean(2) if mid is None else F[s].mean(2);q=ss(.46,.62,cv2.blur(q,(41,41)))[...,None];M=np.zeros_like(F);put(M,'godrap',x+a/2,cy,size,A(1,1,1),'r');put(M,'tv',x+a+b*2+c/2,cy,size,A(1,1,1),'r');m=M[s]*op;F[s]=F[s]*(1-m)+m*(INK*q+W_*(1-q));rr=F[s][...,2]-F[s][...,1];put(F,'.',x+a+b,cy,size,R_ if q.mean()>.5 else W_,'r',op=op)
def post(F,i):
    l=F.mean(2);n=grain(i%7)*(.004+.008*ss(.02,.10,l)*(1-ss(.6,.92,l)));return np.uint8(cn(F+n[...,None],0,1)*255+.5)
