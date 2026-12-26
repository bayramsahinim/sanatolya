"v7: one unbroken shot. A single circle becomes gauge -> record -> telephone dial -> city lights. t is song time, the film starts at -3 s"
import cv2,numpy as np,math,sys,os,subprocess
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
W,H,FPS,O=1920,1080,30,0.9
A=np.asarray;f32=np.float32
def cl(x):return min(1.,max(0.,x))
def ss(a,b,t):u=cl((t-a)/(b-a));return u*u*u*(u*(6*u-15)+10)
def mix(a,b,u):return a+(b-a)*u
def G(x,s):return cv2.GaussianBlur(x,(0,0),s)
ROCK='fonts/NewRocker-Regular.ttf';KAU='fonts/kaushan-script.ttf';INT='/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf'
rng=np.random.default_rng(7)
# ---------- camera: orbits the disc (radius 1, plane z=0, z towards the viewer, y down when seen from the front)
KEY=dict( # t: pitch, yaw, dist, target x,y,z, focal
 cam=[(-4.0,0,0,6.3,-.28,.07,0),(-2.2,0,0,5.75,-.20,.06,0),(-.9,0,0,4.5,.0,.03,0),(-.1,0,0,3.05,0,.0,0),(.45,8,2,2.75,0,.02,0),(1.05,66,14,2.55,.0,.06,.10),(1.9,76,4,2.40,.0,-.05,.20),(2.75,80,-5,2.24,.0,-.12,.50),(3.7,82,-10,1.86,.02,-.16,.52),(4.02,81,-9,1.82,.02,-.15,.50),(4.84,5,0,2.40,0,0,0),(5.1,0,0,2.30,0,0,0),(5.6,0,0,2.0,0,0,0),(8,0,0,1.9,0,0,0)])
from scipy.interpolate import PchipInterpolator
_k=np.array(KEY['cam'],float);_ci=PchipInterpolator(_k[:,0],_k[:,1:]);FC_=1700.
def early(t):return t-2.1*math.log1p(math.exp(-t*9))/9 if t>-20 else t   # the run-up is squeezed: the gauge plays faster before the first word
def cam(t):
    t=early(t)
    # average a little around t so key frames never show as corners
    p=np.mean([_ci(np.clip(t+d,-4,8)) for d in(-.12,-.06,0,.06,.12)],0);ph,ps=np.radians(p[:2]);d=p[2]
    s,c=math.sin(ph),math.cos(ph);sy,cy=math.sin(ps),math.cos(ps);T=p[3:6];v=A([sy*s,cy*s,c]);C=T+d*v;Fw=-v;Rt=A([cy,-sy,0]);Dn=np.cross(Rt,Fw);return C,A([Rt,Dn,Fw]),ph,d
K=A([[FC_,0,W/2],[0,FC_,H/2],[0,0,1.]])
def hom(C,M,O_,U,V):return K@M@np.stack([U,V,A(O_)-C],1)
def rgba(c,a):
    o=np.empty(a.shape+(4,),f32);o[...,:3]=A(c,f32)*(a[...,None]);o[...,3]=a;return o
def over(d,s):return s+d*(1-s[...,3:])
class Tex:
    "premultiplied picture with soft versions for depth of field"
    def __init__(s,im,B=(0,3,8,18)):
        s.h,s.w=im.shape[:2];s.L=[]
        for b in B:
            r=1 if b<3 else (.5 if b<8 else .25);x=cv2.resize(im,None,fx=r,fy=r,interpolation=cv2.INTER_AREA) if r<1 else im
            s.L.append((b,x if b==0 else G(x,b*r)))
    def get(s,b):
        i=min(range(len(s.L)),key=lambda i:abs(s.L[i][0]-b));return s.L[i][1]
def quad(F,tx,C,M,O_,U,V,op=1.,blur=0.,add=False,gain=1.,mask=None):
    "O_: world position of the picture's centre, U and V: world vectors of its full width and height"
    im=tx.get(blur) if isinstance(tx,Tex) else tx;h,w=im.shape[:2];U,V,O_=A(U,float),A(V,float),A(O_,float)
    N=hom(C,M,O_-U/2-V/2,U/w,V/h);q=N@A([[0,w,w,0],[0,0,h,h],[1,1,1,1.]])
    if (q[2]<.06).any():return
    p=q[:2]/q[2];x0,y0=np.floor(p.min(1)).astype(int)-2;x1,y1=np.ceil(p.max(1)).astype(int)+2;x0,y0=max(0,x0),max(0,y0);x1,y1=min(W,x1),min(H,y1)
    if x1<=x0 or y1<=y0:return
    m=max(np.hypot(*(p[:,1]-p[:,0]))/w,np.hypot(*(p[:,3]-p[:,0]))/h)
    while m<.5 and min(h,w)>16:im=cv2.resize(im,(w//2,h//2),interpolation=cv2.INTER_AREA);N=N@np.diag([w/(w//2),h/(h//2),1.]);w//=2;h//=2;m*=2
    N=A([[1,0,-x0],[0,1,-y0],[0,0,1.]])@N;r=cv2.warpPerspective(im,N,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR)
    if mask is not None:r=r*mask[y0:y1,x0:x1,None]
    r=r*op;S=F[y0:y1,x0:x1]
    if add:S+=r[...,:3]*gain
    else:S[:]=S*(1-r[...,3:])+r[...,:3]*gain
# ---------- the disc in its three lives
N_=2200;_y,_x=np.mgrid[0:N_,0:N_].astype(f32);_x=(_x-N_/2+.5)/(N_/2)*1.06;_y=(_y-N_/2+.5)/(N_/2)*1.06;_r=np.hypot(_x,_y)
TH=lambda k:math.radians(-1+32.8*k)                                    # gauge: angle of number k from straight down, clockwise
def gauge():
    S=2;n=N_;im=Image.new('RGB',(n*S//2*1,n*S//2*1));d=ImageDraw.Draw(im);n=im.size[0];R=n/2/1.06;c=n/2
    P=lambda r,a:(c-R*r*math.sin(a),c+R*r*math.cos(a));Wt=(238,240,255);Rd=(255,26,40)
    def arc(a0,a1,r,w,col):
        q=[P(r,a) for a in np.linspace(a0,a1,160)];d.line(q,fill=col,width=int(w*R),joint='curve')
    arc(TH(1),TH(6.95),1.0,.022,Wt);arc(TH(8.0),TH(10.1),1.0,.018,Wt);arc(TH(7.04),TH(7.95),.955,.055,Rd)
    for k in range(1,9):
        big=(k in(7,8));d.line([P(.90,TH(k)),P(1.03,TH(k))],fill=Rd if big else Wt,width=int(.036*R))
        q=Image.new('L',(300,220));f=ImageFont.truetype(INT,int(.155*R));ImageDraw.Draw(q).text((150,110),str(k),font=f,fill=255,anchor='mm');x,y=P(.765,TH(k));im.paste(Image.new('RGB',q.size,Wt),(int(x-150),int(y-110)),q)
    f=ImageFont.truetype(INT,int(.155*R));d.text(P(.765,TH(0)),'0',font=f,fill=Wt,anchor='mm')
    for k in range(5,36):
        if k%5:d.line([P(.90 if k<33 else .91,TH(k/5)),P(.955,TH(k/5))],fill=Wt if k<33 else Rd,width=int(.022*R))
    x=np.asarray(im).astype(f32)[...,::-1]/255;x=x+G(x,5)*.35+G(x,22)*.35;q=np.clip((_r-.205)/.03,0,1)*np.exp(-np.clip(_r-.225,0,9)/.055);q=cv2.resize(q,(x.shape[1],x.shape[0]));return x+q[...,None]*A([.20,.16,.80],f32)*.62
def polar(x):return cv2.warpPolar(x,(1100,3600),(x.shape[1]/2,x.shape[0]/2),x.shape[0]/2,cv2.INTER_LINEAR)
def unpolar(p,n):return cv2.warpPolar(p,(n,n),(n/2,n/2),n/2,cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
_c={}
def once(k,f):
    if k not in _c:_c[k]=f()
    return _c[k]
def smear():
    "the gauge drawn with more and more rotation: its ticks and numbers end up as grooves of light"
    g=gauge();p=polar(g);o=[Tex(g)]
    for deg in(5,16,45,140,360):
        n=int(deg*10)|1;q=np.concatenate([p]*3,0) if deg>100 else np.concatenate([p[-1800:],p,p[:1800]],0)
        q=cv2.blur(q,(1,n));q=cv2.blur(q,(1,n)) if deg<100 else q;m=(q.shape[0]-3600)//2;o.append(Tex(unpolar(q[m:m+3600],g.shape[0]).astype(f32)))
    return o
def grooves():
    "brightness of the vinyl for one unit of light, by radius, plus dust that turns with it"
    r=np.linspace(0,1.06,2300);n=rng.normal(size=2300);n=np.convolve(n,np.ones(2)/2,'same');lo=G(rng.normal(size=(1,2300)).astype(f32),14)[0];lo/=np.abs(lo).max();v=.72+.30*n+.5*lo
    for g in(.445,.575,.70,.815):v=np.where(np.abs(r-g)<.0045,.16,v);v=np.where(np.abs(r-g-.007)<.002,1.7,v)
    v=np.where((r<.375)|(r>.985),.35,v);v=np.where(np.abs(r-.992)<.0045,2.6,v);v=np.where(r>1.0,0,v);im=np.interp(_r,r,np.clip(v,0,3)).astype(f32)
    th=np.arctan2(_y,_x);im*=(1+.10*np.sin(th*2+_r*9)+.06*np.sin(th*5-_r*23)).astype(f32);d=(rng.random((N_,N_))>.99985).astype(f32);im+=G(d,1.0)*3.2*(_r<.97)*(_r>.38);return im
def label():
    r=_r/.335;a=np.clip((1-r)*N_*.158/1.5,0,1);n=G(rng.normal(size=(N_//2,N_//2)).astype(f32),1.2);n=cv2.resize(n,(N_,N_))*.05
    base=A([.05,.035,.66],f32)*(1.0-.25*r[...,None])*(1+n[...,None]);gold=A([.95,.95,.98],f32);ring=np.zeros_like(r)
    for q,w in((.94,.012),(.90,.005),(.40,.010),(.36,.004)):ring+=np.clip(1.4-np.abs(r-q)/w,0,1)
    th=np.arctan2(_y,_x);sun=np.clip((np.cos(th*24)-.55)*6,0,1)*np.clip((r-.46)*18,0,1)*np.clip((.82-r)*18,0,1)*np.clip(1.15-np.abs(((th/math.pi*2)%2)-1)*1.6,0,1);ring=np.clip(ring+sun*.9,0,1)[...,None]
    c=base*(1-ring)+gold*ring;a2=a*np.clip((r-.075)*40,0,1);o=rgba((1,1,1),a);o[...,:3]=c*a[...,None]*np.clip((r-.075)*40,.03,1)[...,None];rim=np.exp(-((r-.085)/.012)**2)[...,None];o[...,:3]+=rim*A([.6,.75,.85],f32)*a[...,None];return Tex(o[N_//2-420:N_//2+420,N_//2-420:N_//2+420].copy(),(0,3))
HOLE=[(.665*math.sin(a),-.665*math.cos(a)) for a in np.radians(60-np.arange(10)*30)]
def holes():
    "ten finger holes: (what is seen through them, chrome rim, light only)"
    m=np.zeros((N_,N_),f32);rim=m.copy();hl=m.copy();num=Image.new('L',(N_,N_));d=ImageDraw.Draw(num);k=N_/2/1.06;f=ImageFont.truetype(INT,int(.15*k))
    for i,(x,y) in enumerate(HOLE):
        q=np.hypot(_x-x,_y-y);m=np.maximum(m,np.clip((.128-q)*k/1.5,0,1));e=np.exp(-((q-.139)/.0085)**2);sh=(.5+.5*((_x-x)*-.6+(_y-y)*-.8)/.139);rim+=e*(.25+.95*np.clip(sh,0,1)**2);hl+=np.exp(-((q-.127)/.012)**2)*.0
        d.text((N_/2+x*k,N_/2+y*k),str((i+1)%10),font=f,fill=255,anchor='mm')
    num=np.asarray(num).astype(f32)/255;ins=np.zeros((N_,N_),f32)
    for x,y in HOLE:ins=np.maximum(ins,np.clip((.128-np.hypot(_x-x-.018,_y-y-.022))*k/14,0,1)*m)
    ivory=A([.93,.94,.97],f32)*(.35+.65*ins[...,None]);ivory=ivory*(1-num[...,None]*.90);a=rgba((1,1,1),m);a[...,:3]=ivory*m[...,None]
    rm=rgba((1,1,1),np.clip(rim,0,1));rm[...,:3]=np.clip(rim,0,1.4)[...,None]*A([.90,.90,.94],f32);return Tex(a,(0,3)),Tex(rm,(0,3)),m
# half resolution rays for the light on the plane
hy,hx=np.mgrid[0:H//2,0:W//2].astype(np.float64);hx=(hx*2+1-W/2)/FC_;hy=(hy*2+1-H/2)/FC_
def plane(C,M):
    D=hx[...,None]*M[0]+hy[...,None]*M[1]+M[2];l=np.linalg.norm(D,axis=2);z=D[...,2];s=np.where(z<-1e-4,-C[2]/np.minimum(z,-1e-4),1e3);X=C[0]+D[...,0]*s;Y=C[1]+D[...,1]*s;return X,Y,D/l[...,None],(z<-1e-4),s*l
LIGHTS=[(A([-1.6,-3.2,1.9]),A([.86,.86,.90]),150,1.0),(A([2.3,-2.4,1.2]),A([.10,.07,1.0]),90,1.15),(A([.6,2.4,2.6]),A([.95,.95,.98]),260,.35)]
def sheen(X,Y,V,t,k=1.):
    "light on concentric grooves: the bow-tie reflections of a real record"
    r=np.sqrt(X*X+Y*Y)+1e-6;tx,ty=-Y/r,X/r;o=np.zeros(X.shape+(3,),f32)
    for i,(L,c,n,g) in enumerate(LIGHTS):
        L=L+A([.5*math.sin(t*.8+i),.3*math.cos(t*.7+i),0]);lx,ly,lz=L[0]-X,L[1]-Y,L[2];q=np.sqrt(lx*lx+ly*ly+lz*lz);hx_=lx/q-V[...,0];hy_=ly/q-V[...,1];hz_=lz/q-V[...,2];q2=np.sqrt(hx_**2+hy_**2+hz_**2)+1e-6
        th=(hx_*tx+hy_*ty)/q2;s=np.exp(-th*th*n)+.18*np.exp(-th*th*9);s*=(.30+.70*np.clip(hz_/q2,0,1)**2);o+=(s*g*k)[...,None]*c
    return o
# ---------- words with real thickness, standing in the scene
def word(txt,font,size,col,side,n=1):
    fo=ImageFont.truetype(font,size);b=fo.getbbox(txt);P=40;w,h=b[2]-b[0]+2*P,b[3]-b[1]+2*P;m=Image.new('L',(w,h));ImageDraw.Draw(m).text((P-b[0],P-b[1]),txt,font=fo,fill=255);m=np.asarray(m).astype(f32)/255
    hf=G(m,size*.010)+.6*G(m,size*.028);gx=cv2.Sobel(hf,5,1,0);gy=cv2.Sobel(hf,5,0,1);bev=np.clip((gx*.7+gy)*size*.040,-1,1);no=G(rng.normal(size=(h,w)).astype(f32),1.6)*.16;y=np.linspace(0,1,h)[:,None].astype(f32)
    c=np.clip(A(col,f32)*(1.03-.22*y[...,None])*(1+.30*bev[...,None]+no[...,None]),0,1.1);fr=rgba((1,1,1),m);fr[...,:3]=c*m[...,None];sd=rgba((1,1,1),m);sd[...,:3]=A(side,f32)*(.65+.5*(1-y[...,None]))*m[...,None];g=G(np.pad(m,0),size*.10);return dict(f=Tex(fr),s=Tex(sd,(0,3,8)),w=w,h=h,p=P,g=Tex(rgba((1,1,1),np.clip(g*1.1,0,1)),(0,)))
BONE=(.95,.955,.985);GOLD=(.20,.16,1.06)
WD={k:None for k in()}
def wd(k,txt=None,g=False):
    return once('w'+k,lambda:word(txt or k,KAU if g else ROCK,400 if not g else 380,GOLD if g and g!='w' else BONE,(.03,.02,.30) if g and g!='w' else (.06,.04,.50)))
def reveal(w,h,u,soft=.18):
    x=np.linspace(0,1,w,dtype=f32);return np.clip((u*(1+soft)-x)/soft,0,1)
def put(F,k,C,M,base,wid,up,right,nrm,u,op=1.,txt=None,g=False,depth=.05,blur=0.,refl=0.,light=1.,glow=.0):
    "base: middle of the foot of the word; u 0..1 writes it from left to right"
    if u<=0 or op<=.004:return
    q=wd(k,txt,g);s=wid/(q['w']-2*q['p']);U=A(right)*q['w']*s;V=-A(up)*q['h']*s;O_=A(base)+A(up)*(q['h']/2-q['p'])*s
    def cut(tx,b):
        im=tx.get(b);return im if u>=1 else im*reveal(im.shape[1],0,u)[None,:,None]
    if refl:
        O2=O_*A([1,1,-1]);V2=V*A([1,1,-1]);im=cut(q['f'],8);h=im.shape[0];im=im*np.linspace(0,1,h,dtype=f32)[:,None,None]**1.3;quad(F,im,C,M,O2,U,V2,op*refl,gain=light*.8)
    for g_ in(min(glow,.95),glow-.95):
        if g_>0:quad(F,cut(q['g'],0),C,M,O_+A(nrm)*(-depth),U*1.0,V*1.0,op*g_,gain=0.)
    n=9
    for i in range(n):quad(F,cut(q['s'],blur),C,M,O_-A(nrm)*depth*(1-i/n),U,V,op,gain=light*(.45+.55*i/n))
    quad(F,cut(q['f'],blur),C,M,O_,U,V,op,gain=light)
# ---------- people (photos cut out, unchanged apart from light and grade)
def cube():
    from film6_lib import FCC
    return FCC
def cutout(src,h,lift,sat,rimc):
    from isn import isnet
    i=cv2.imread(src)
    if i.shape[0]<1200:k=1200/i.shape[0];i=cv2.resize(cv2.bilateralFilter(i,5,14,3),None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
    m=np.clip((isnet(i)-.5)*3.2+.45,0,1).astype(f32);c,l,st,_=cv2.connectedComponentsWithStats(np.uint8(m>.5));m*=cv2.dilate(np.uint8(l==1+st[1:,4].argmax()),np.ones((7,7),np.uint8));m=np.clip(G(m,1.0)*1.25-.2,0,1)
    x=i.astype(f32)/255;v=x.mean(2)[m>.8];a,b=np.percentile(v,[1,99]);x=np.clip((x-a)/(b-a),0,1)**(1/lift);l=x.mean(2,keepdims=True);x=np.clip(l+(x-l)*sat,0,1);x=np.clip(x+.35*(x-G(x,2)),0,1)
    k=h/x.shape[0];q=cv2.INTER_CUBIC if k>1 else cv2.INTER_AREA;x=cv2.resize(x,None,fx=k,fy=k,interpolation=q);m=np.clip(cv2.resize(m,(x.shape[1],x.shape[0]),interpolation=q),0,1);m=cv2.copyMakeBorder(m,60,0,0,0,cv2.BORDER_CONSTANT);x=cv2.copyMakeBorder(x,60,0,0,0,cv2.BORDER_REPLICATE)
    mb=cv2.copyMakeBorder(m,0,0,60,60,cv2.BORDER_REPLICATE);e=np.clip(1-G(mb,9),0,1)[:,60:-60]*1.0+np.clip(1-G(mb,26),0,1)[:,60:-60]*.55;e=np.clip(e-.12,0,1)*m;x=np.clip(x*(1+e[...,None]*.6)+e[...,None]*A(rimc,f32)*.62,0,1.2);return np.dstack([x*m[...,None],m]).astype(np.float16)
# head centre x, y and hair-to-chin size, as fractions of width, height, height
POSE={11:(.61,.24,.222),12:(.475,.29,.32),3:(.43,.20,.222),9:(.575,.228,.33),15:(.47,.21,.316)}
SEQ=[(1.5,11),(2.72,12),(3.02,9),(3.36,3),(3.62,15),(3.99,12)]
def load():
    if not os.path.exists('v8/cut.npz'):
        d={}
        for k,(x,y,z) in POSE.items():d[f'c{k}']=cutout(f'c/k/{k}.jpg',int(min(2600,560/z)),1.08,.0,(.12,.09,1.))
        d['pac']=cutout('v3/p/pac_16.jpg',1300,.95,.0,(.12,.09,1.));np.savez('v8/cut.npz',**d)
    return np.load('v8/cut.npz')
HU=.44;HZ=.80                                                               # size and height of the head in the scene
def pose(k):
    x=load()[f'c{k}'].astype(f32);h0=x.shape[0]-60;hx_,hy_,hz_=POSE[k];s=HU/(hz_*h0);cy=60+hy_*h0;w=x.shape[1];z=HZ-(np.arange(x.shape[0])-cy)*s
    x=x*np.clip((z-.02)/.16,0,1)[:,None,None].astype(f32);n=int(np.searchsorted(-z,.0));x=x[:min(n,x.shape[0])];xx=np.arange(w,dtype=f32);x=x*np.clip(np.minimum(xx,w-1-xx)/(w*.05),0,1)[None,:,None];h=x.shape[0]
    gh=x.copy();l=x[...,:3].mean(2);gh[...,:3]=(l*1.5+.10*x[...,3])[...,None]*A([.06,.04,1.],f32);gh[...,3]*=0
    return Tex(x,(0,8)),Tex(gh,(0,8)),w*s,h*s,(w/2-hx_*w)*s,HZ+(cy-h/2)*s
# ---------- lamps far away, out of focus
nB=46;_a=rng.uniform(-1.25,1.25,nB);_d=rng.uniform(6,15,nB);BK=np.stack([_d*np.sin(_a),-_d*np.cos(_a),rng.uniform(.15,3.6,nB)],1);BC=A([(.10,.08,1.),(.92,.93,1.),(.14,.10,.85),(.80,.80,.86),(.06,.04,.7)])[rng.choice(5,nB,p=[.4,.27,.15,.1,.08])];BR=rng.uniform(.55,1.25,nB);BG_=rng.uniform(.10,.42,nB)
def bokeh():
    y,x=np.mgrid[0:128,0:128].astype(f32);r=np.hypot(x-63.5,y-63.5)/60;a=np.clip((1-r)*18,0,1);return a*(.62+.38*r**4)
def lamps(F,C,M,op,t,mir=False):
    b=once('bk',bokeh)
    for i in range(nB):
        P=BK[i]*A([1,1,-1 if mir else 1]);q=M@(P-C)
        if q[2]<.5:continue
        x,y=q[0]/q[2]*FC_+W/2,q[1]/q[2]*FC_+H/2;r=BR[i]*52*(1+.0*q[2]);sx,sy=(r,r) if not mir else (r*.8,r*2.6);g=BG_[i]*op*(.85+.15*math.sin(t*2+i*2.1))*(.16 if mir else 1)
        x0,y0,x1,y1=int(x-sx),int(y-sy),int(x+sx),int(y+sy)
        if x1<=0 or y1<=0 or x0>=W or y0>=H or x1-x0<3:continue
        s=cv2.resize(b,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA);X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x1),min(H,y1);F[Y0:Y1,X0:X1]+=(s[Y0-y0:Y1-y0,X0-x0:X1-x0,None]*A(BC[i],f32)*g)
class Clip_:
    def __init__(s,f):s.c=cv2.VideoCapture(f);s.fps=s.c.get(5);s.n=int(s.c.get(7));s.pos=-1;s.b=None
    def raw(s,i):
        i=int(np.clip(i,0,s.n-3))
        if i!=s.pos:
            if not 0<i-s.pos<14:s.c.set(1,i);s.pos=i-1
            while s.pos<i:q,x=s.c.read();s.pos+=1;s.b=x if q else s.b
        return s.b
    def at(s,t):
        f=t*s.fps;i=math.floor(f);a=s.raw(i).astype(f32)/255;u=f-i
        if u<.08:return a
        return a*(1-u)+s.raw(i+1).astype(f32)/255*u
DISH=lambda r:cv2.circle(np.zeros((2*r+1,2*r+1),f32),(r,r),r,1.,-1,cv2.LINE_AA)
def lens(x,r):
    "defocus like a lens: bright points open into discs"
    if r<.6:return x
    s=1 if r<4 else 2 if r<16 else 4;y=cv2.resize(x,None,fx=1/s,fy=1/s,interpolation=cv2.INTER_AREA) if s>1 else x;q=max(1,int(round(r/s)));k=DISH(q);k/=k.sum();y=np.power(np.maximum(y,0),3.2);y=cv2.filter2D(y,-1,k,borderType=cv2.BORDER_REFLECT);y=np.power(np.maximum(y,0),1/3.2);return cv2.resize(y,(x.shape[1],x.shape[0]),interpolation=cv2.INTER_LINEAR) if s>1 else y
def smoke(t,x,y,sc,col,g,flip=False):
    c=once('smk',lambda:Clip_('c/mk/50945.mp4'));s=c.at(3+(t+3)*.9).mean(2);s=cv2.resize(s,(480,270));s=np.clip(s-.10,0,1)/.9;s=s[:,::-1] if flip else s;yy,xx=np.mgrid[0:270,0:480];e=np.clip(np.minimum(xx,479-xx)/90,0,1)*np.clip(np.minimum(yy,269-yy)/60,0,1);s=(s*e).astype(f32)
    k=W/480*sc;return cv2.warpAffine(s,f32([[k,0,x-240*k],[0,k,y-135*k]]),(W,H))[...,None]*A(col,f32)*g
gy_,gx_=np.mgrid[0:H,0:W].astype(f32);VG=(1-.42*np.clip(((gx_/W-.5)**2*1.5+(gy_/H-.5)**2*1.9)*1.55,0,1)**1.2)[...,None]
# ---------- the picture at song time t
UPR=A([1.,0,0]);UPV=A([0,-1.,0]);ZN=A([0,0,1.])
def scene(t):
    C,M,ph,dist=cam(t);F=np.zeros((H,W,3),f32)
    tg=early(t);v=ss(-.05,.95,t);dial=ss(4.12,4.5,t);low=ss(.6,1.4,t)*(1-ss(4.15,4.6,t));gone=ss(5.0,5.75,t)
    X,Y,V,hit,D=plane(C,M);r=np.sqrt(X*X+Y*Y)
    if v>0:
        # the table around the record, fading into warm air at the horizon
        air=A([.014,.010,.115])*low;hz=np.clip((V[...,2]+.02)*-7,0,1);wall=np.exp(-((V[...,2]-.02)/.20)**2)
        tb=np.where(hit,1,0)*np.exp(-np.minimum(D,60)/7);bgd=(wall*(1-tb*hit))[...,None]*air*1.25
        spot=np.exp(-((X-.2)**2+(Y+.6)**2)/3.2)*tb;bgd=bgd+spot[...,None]*A([.028,.026,.060])*v*(1-dial*.4)
        F+=cv2.resize(bgd.astype(f32),(W,H))
    lo=low
    if lo>.01:lamps(F,C,M,lo,t);lamps(F,C,M,lo,t,True)
    dm=np.clip((1.0-r)*FC_/np.maximum(D,.3)*.5+.5,0,1)*hit                      # disc coverage, half res
    DM=cv2.resize(dm.astype(f32),(W,H),interpolation=cv2.INTER_LINEAR)
    rot=max(0,t+.05)**2*1.6 if t<.9 else (.95**2*1.6+(t-.9)*3.04);ro=rot-ss(3.95,4.75,t)*0;
    if t>4.05:rot=rot-(t-4.05)**2*1.6 if t<4.95 else rot-(4.95-4.05)**2*1.6-(t-4.95)*2.9
    if v>0:
        F*=(1-DM*cl(v*3))[...,None]
        gr=once('groove',lambda:Tex(np.dstack([grooves()]*3+[np.ones((N_,N_),f32)]),(0,3)));g=np.zeros((H,W,3),f32);c_,s_=math.cos(rot),math.sin(rot);U=2.12*A([c_,s_,0]);Vv=2.12*A([-s_,c_,0]);quad(g,gr,C,M,(0,0,0),U,Vv,add=True)
        sh=sheen(X,Y,V,t)*dm[...,None].astype(f32);sh=cv2.resize(sh,(W,H));k=v*(1-.55*dial)*(1-gone)
        F+=(sh*(.10+.62*g)+A([.012,.016,.022],f32)*DM[...,None])*k
        if lo>.01:                                                                    # lamps mirrored in the vinyl
            q=np.zeros_like(F);lamps(q,C,M,lo*.7,t,True);F+=q*DM[...,None]*(.4+.6*g)
        lb=once('label',label);lu=2*420/N_*2.12;lit=.35+.55*cv2.resize(sheen(X,Y,V,t).mean(2),(W,H)).mean();a_=ss(.05,.8,t)*(1-gone)
        if a_>0:quad(F,lb,C,M,(0,0,.001),lu/2.12*U,lu/2.12*Vv,a_,gain=.62+.25*dial)
    gz=1-ss(.05,.75,t)                                                                 # gauge light, turning into grooves
    if t<.95:
        sm=once('smear',smear);lv=cl((t+.02)/.62)*5;i=min(4,int(lv));u=lv-i;c_,s_=math.cos(rot),math.sin(rot);U=2.12*A([c_,s_,0]);Vv=2.12*A([-s_,c_,0]);on=ss(-1.05,-.35,tg);e=on*(1-ss(.45,.95,t))*1.0
        for j,w in((i,1-u),(min(5,i+1),u)):
            if w*e>.003:quad(F,sm[j],C,M,(0,0,0),U,Vv,w*e*(1+.8*min(1,lv/2)),add=True)
    if tg<-.2:                                                                          # the real dashboard
        cp=once('dash',lambda:Clip_('c/mk/64.mp4'));x=cp.raw(int(round(max(0,tg+3.15)*cp.fps))).astype(f32)/255;l_=x.max(2);wr=np.clip((x[...,2]-x[...,0])/(x[...,2]+.04)*1.35,0,1);x=l_[...,None]*((1-wr[...,None])*A([1,1,1.],f32)+wr[...,None]*A([.10,.07,1.],f32));x=x*1.25+np.clip(x-.4,0,1)*.4;k=1/173.7;tt=9
        fl=0 if tt<.42 else (.55 if tt<.48 else .12 if tt<.60 else .8 if tt<.66 else .35 if tt<.74 else mix(.6,1,ss(.74,1.2,tt)));x=np.dstack([x,np.ones(x.shape[:2],f32)]);fd=1-ss(-1.05,-.35,tg)
        q=np.zeros_like(F);quad(q,x,C,M,((640-691.5)*k,(360-347.5)*k,0),(1280*k,0,0),(0,720*k,0),1.);F+=q*fl*fd
    if -1.05<tg and t<.7:                                                                     # needle: ends as the first gleam on the record
        rp=np.interp(tg+3+.15,[1.0,1.5,1.7,2.0,2.2,2.5,2.7,2.9,3.2,3.7],[.99,1.83,2.52,3.43,4.09,5.0,5.41,5.6,5.62,5.62]);a=TH(rp)+rot;d_=A([-math.sin(a),math.cos(a),0]);n_=A([d_[1],-d_[0],0])
        nt=once('needle',lambda:(lambda y,x:(np.clip(1-np.abs(x)*1.05,0,1)[...,None]*np.clip((1-np.abs(y))*30,0,1)[...,None]*A([.92,.95,1.,0],f32)).astype(f32))(*np.mgrid[-1:1:400j,-1:1:24j]))
        o_=ss(-1.05,-.35,tg)*(1-ss(.1,.65,t));quad(F,nt,C,M,d_*.40,n_*(.03+.10*ss(0,.6,t)),d_*1.12,o_*1.1,add=True)
    if dial>0:
        hi,rm,_=once('holes',holes);U=2.12*A([math.cos(rot-HR),math.sin(rot-HR),0]);Vv=2.12*A([-math.sin(rot-HR),math.cos(rot-HR),0]);w=1-ss(4.96,5.14,t)
        quad(F,hi,C,M,(0,0,.002),U,Vv,dial*w,gain=.95);quad(F,rm,C,M,(0,0,.003),U,Vv,dial*w)
    # ---- Gangsta stands on the record
    if t<2.8:
        o=1-ss(2.15,2.6,t);put(F,'Gangsta',C,M,(.0,.30,.0),1.36,ZN,UPR,A([0,1.,0]),ss(.93,1.36,t),o,depth=.07,refl=.42,light=.55+.5*ss(1.0,1.5,t),blur=8*ss(1.9,2.4,t))
    # ---- Ice Cube steps out of the dark behind it
    pc=ss(1.75,2.65,t)*(1-ss(4.22,4.55,t))
    if pc>0:
        yw=math.atan2(C[0]-.02,C[1]+.62)*.85;R_=A([math.cos(yw),-math.sin(yw),0]);gl=.10+1.0*ss(2.15,2.80,t);n_=max(i for i,(a,_k) in enumerate(SEQ) if t>=a)
        q=M@(A([.02,-.62,HZ])-C);qx,qy=q[0]/q[2]*FC_+W/2,q[1]/q[2]*FC_+H/2;kick=max([math.exp(-(t-b)*7) for b in(2.39,2.72,3.02,3.36,3.62,3.99) if t>=b] or [0]);F+=np.exp(-(((gx_-qx)/520)**2+((gy_-qy)/440)**2))[...,None]*A([.030,.018,.46],f32)*pc*(.70+.55*kick)
        F+=smoke(t,1130,470,1.35,(.12,.10,.44),.30*pc)
        for m_ in range(max(0,n_-1),n_+1):                                    # real photos of one concert, changing on the beat; the last one leaves a red echo
            a0,k_=SEQ[m_];im_,gh_,w_,h_,ox,oz=once(('pose',k_),lambda:pose(k_));P_=A([.02,-.62,oz])+R_*ox
            if m_==n_:
                f_=1 if m_==0 else ss(a0-.0,a0+.10,t);z_=1+.035*math.exp(-max(0,t-a0)*9)*(m_>0);quad(F,im_.get(8)[::-1]*np.linspace(1,0,im_.get(8).shape[0],dtype=f32)[:,None,None]**2,C,M,P_*A([1,1,-1]),R_*w_,(0,0,-h_),pc*.30*f_,gain=gl*.7);quad(F,im_.get(8*(1-ss(1.9,2.5,t))),C,M,P_,R_*w_*z_,(0,0,-h_*z_),pc*f_,gain=gl)
            else:
                a1=SEQ[n_][0];u_=t-a1;f_=1-ss(a1+.02,a1+.12,t);quad(F,im_,C,M,P_,R_*w_,(0,0,-h_),pc*f_,gain=gl)
                for g_,d_ in((.55,.30),(.34,.62)):quad(F,gh_.get(8 if d_>.5 else 0),C,M,P_+R_*(d_*(1-math.exp(-u_*6)))*(-1 if n_%2 else 1),R_*w_,(0,0,-h_),pc,add=True,gain=g_*math.exp(-u_*4.5)*ss(.0,.13,u_)*gl)
        F+=smoke(t+2,900,900,1.5,(.26,.25,.34),.20*pc,True)
        L_=A([0,-.02,0.]);fr=A([math.sin(yw),math.cos(yw),0]);o3=1-ss(3.48,3.68,t);kw=dict(refl=.38)
        put(F,'and',C,M,L_+R_*-.50+A([0,0,.27]),.20,ZN,R_,fr,ss(2.55,2.75,t),pc*o3,g='w',depth=.02,glow=.9)
        put(F,'tit',C,M,L_,1.10,ZN,R_,fr,ss(2.66,3.10,t),pc*o3,txt='This Is The',depth=.05,**kw)
        put(F,'Thanks',C,M,L_+R_*-.10,.86,ZN,R_,fr,ss(3.62,3.86,t),pc,depth=.05,**kw);put(F,'iget',C,M,L_+R_*.50+fr*.12+A([0,0,.015]),.36,ZN,R_,fr,ss(3.88,4.02,t),pc,txt='i get?',g='w',depth=.025,glow=1.0,light=1.35)
    # ---- words lying on the disc
    o=1-ss(.62,.92,t);put(F,'i started',C,M,(-.05,-.10,.03),.86,UPV,UPR,ZN,ss(.14,.42,t),o,g=True,depth=.03,glow=.75);put(F,'This',C,M,(.0,.34,.03),.70,UPV,UPR,ZN,ss(.40,.60,t),o,depth=.05,glow=.75)
    o=1-ss(4.98,5.3,t);put(F,'Hello',C,M,(0,.15,.06),.90,UPV,UPR,ZN,ss(4.46,4.72,t),o,depth=.06,glow=.8)
    return F,C,M,rot
HR=.95**2*1.6+4.05*3.04-.9**2*1.6
from film import BT
BT=np.array(BT)
def bt(t):
    q=t-BT;q=q[(q>=0)&(q<1)];return float(np.exp(-q.min()*7)) if len(q) else 0.
def X_lights(hor):return once('xl',lambda:(rng.uniform(0,W,400000),hor+30+rng.random(400000)**1.7*(H-hor-30)))
def cloud():
    "every light has a place in the face, a depth, and a home among the city lights"
    x=load()['pac'].astype(f32);h,w=x.shape[:2];l=x[...,:3].mean(2);m=x[...,3];l=np.clip(l/np.maximum(m,.02),0,1);st=2.15/.70;ys,xs=np.mgrid[0:h:st,0:w:st];ys=(ys+rng.uniform(-.9,.9,ys.shape)).ravel();xs=(xs+rng.uniform(-.9,.9,xs.shape)).ravel();yi=np.clip(ys,0,h-1).astype(int);xi=np.clip(xs,0,w-1).astype(int);ok=m[yi,xi]>.5;ys,xs,yi,xi=ys[ok],xs[ok],yi[ok],xi[ok];b=l[yi,xi]
    e=np.clip(1-G(m,22),0,1)[yi,xi];cx=np.average(np.arange(w),weights=m[:int(h*.6)].sum(0));Y0=h*.42;ex=(xs-cx)/(w*.36);ey=(ys-Y0)/(h*.50);z=np.sqrt(np.clip(1-ex**2*.95-ey**2*.55,0,1))*300+(G(l,6)[yi,xi]-.4)*46
    n=len(xs);return dict(x=(xs-cx)*.70,y=ys*.70,z=z*.70,b=b,e=e,r=rng.random(n),q=rng.random(n),p=rng.uniform(0,6.28,n),fade=np.clip((.93-ys/h)/.30,0,1),n=n)
HORZ=752.
def ecg(x,t):
    "two beats of a heart on every bar of the picture"
    q=((x+1500*(t-6.62)+240)%720)/720.;o=np.zeros_like(q)
    for c,w,h in((.30,.030,46),(.415,.010,-52),(.450,.0125,400),(.490,.013,-150),(.64,.045,72)):o+=h*np.exp(-((q-c)/w)**2)
    return o
def portrait(F,t,lt):
    P=once('cloud',cloud);n=P['n'];hx0,hy0=lt[0][:n],lt[1][:n];b_=bt(t)
    # the head turns slowly, as a sculpture of light
    ya=math.radians(-24+44*cl((t-5.5)/1.2)+1.5*math.sin(t*2.3));pi_=math.radians(2.5*math.sin(t*1.7));c,s=math.cos(ya),math.sin(ya);X=P['x']*c+P['z']*s;Z=-P['x']*s+P['z']*c;Y=P['y']-Z*math.sin(pi_);k=1/(1-Z/2600);k*=.86+.40*cl((t-5.4)/1.3)
    amp=(3+26*b_*np.maximum(0,P['r']-.72)*3.5)*(1+0*P['q']);X=X*k+np.sin(t*5+P['p'])*1.1+np.cos(P['p'])*amp*.55*b_;Y=(Y-430)*k+430+np.cos(t*4.3+P['p']*2)*1.1+np.sin(P['p'])*amp*.55*b_
    tx,ty=W/2+X,-6+Y
    a0=5.28+.28*P['q']+.08*P['r'];u=np.clip((t-a0)/.46,0,1);u=u*u*u*(u*(6*u-15)+10);sw=np.sin(u*np.pi)*(60+130*P['r']);px=hx0+(tx-hx0)*u+np.cos(P['p']+u*4)*sw;py=hy0+(ty-hy0)*u+np.sin(P['p']+u*4)*sw*.7
    d=np.clip((t-6.40-.16*P['q']-.10*(1-P['b']))/.36,0,1);d=d*d*d*(d*(6*d-15)+10);lx=(P['r']*1.24-.12)*W;fl=1-ss(7.12,7.42,t);ly=HORZ-ecg(lx,t)*fl;th_=(P['q']-.5)*(5+3*b_)*fl+(P['p']-3.14)*.4;sw2=np.sin(d*np.pi)*(50+150*P['q']);px=px+(lx-px)*d+np.cos(P['p']*2+d*3)*sw2;py=py+(ly+th_-py)*d+np.sin(P['p']*2+d*3)*sw2*.6
    on=.40+.95*ss(6.0,6.12,t)+.22*b_;g=(.05+1.25*P['b']**1.35)*on*P['fade'];g=g*(1-u*0)*np.clip((t-a0)*8,0,1);g=g*(1-d)+d*(.50+.5*b_)*(1-ss(7.2,7.65,t));g=np.where(u<1,np.maximum(g,.35*np.clip((t-a0)*8,0,1)*(P['r']>.6)),g)
    red=np.clip(P['e']*2.2*(P['b']<.75)+(P['r']>.965)*.9+.25*(P['b']<.22),0,1);red=red*(1-d)+d*.55;blk=ss(5.75,6.05,t)*(1-ss(6.42,6.72,t))
    # darkness behind the lights keeps the face readable
    m=load()['pac'][...,3].astype(f32) if 'pm' not in _c else None
    if m is not None:_c['pm']=(G(m,10),float(np.average(np.arange(m.shape[1]),weights=m[:int(m.shape[0]*.6)].sum(0))))
    pm,cx=_c['pm'];mk=cv2.warpAffine(pm,f32([[.70,0,W/2-cx*.70],[0,.70,-6]]),(W,H));mk=mk*np.clip((880-gy_)/300,0,1);F=F*(1-.90*blk*mk[...,None])
    ix=np.floor(px).astype(int);iy=np.floor(py).astype(int);fx=px-ix;fy=py-iy;acc=np.zeros((H*W,3))
    for ax,ay,w in((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)):
        X_,Y_=ix+ax,iy+ay;ok=(X_>=0)&(X_<W)&(Y_>=0)&(Y_<H);id_=(Y_*W+X_)[ok];q=(w*g)[ok];rr=red[ok]
        for ch,(wc,rc) in enumerate(((.97,.07),(.97,.05),(1.,1.15))):acc[:,ch]+=np.bincount(id_,q*(wc*(1-rr)+rc*rr),H*W)
    I=acc.reshape(H,W,3).astype(f32);I=I*1.25+cv2.GaussianBlur(I,(0,0),1.0)*2.3;return F+I+G(I,7)*.22
def city(t,F,C,M,rot):
    "the ten holes stay behind as ten discs of light, spread, and focus into a city"
    u=ss(4.95,6.0,t)
    if u<=0:return F
    v=once('city',lambda:Clip_('c/mk/4183.mp4'));x=v.at(1+(t-4.9)*.8);x=x[:int(x.shape[0]*.80)];k=1.52*(1.16-.10*ss(4.9,8.,t)-.0);w0=W*k/1.52*1.04;l_=x.mean(2);x=np.dstack([np.clip((l_-.10)*1.25,0,1)]*3).astype(f32);s=w0/x.shape[1];oy=H-x.shape[0]*s+90*ss(5.2,8,t);X=cv2.warpAffine(x,f32([[s,0,(W-w0)/2],[0,s,oy]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);X=np.clip(X+.35*(X-G(X,1.6)),0,1)
    hor=oy+x.shape[0]*s*.545;yy=gy_
    sky=np.clip((hor+10-yy)/60,0,1)[...,None];pw=ss(5.97,6.16,t);wave=np.clip((mix(H+200,hor-320,ss(5.95,6.22,t))-yy)/-240,0,1)[...,None]
    bl=1-ss(5.05,6.0,t);rd=np.exp(-((yy-hor)/170)**2)[...,None];X=X*(1-sky)*(.42+.80*wave+1.0*bl)*(1-rd*A([.62,.68,0],f32))+X*sky*A([.10,.07,.95],f32)*(.30+.55*pw+.3*bl)
    X=lens(X,56*(1-ss(5.05,6.0,t))**1.15);out=X*ss(5.0,5.7,t)
    # the ten discs
    b=once('bk',bokeh);wA=ss(4.82,5.05,t)*(1-ss(5.55,6.05,t))
    if wA>0:
        for i,(hx0,hy0) in enumerate(HOLE):
            c_,s_=math.cos(rot-HR),math.sin(rot-HR);P=A([hx0*c_-hy0*s_,hx0*s_+hy0*c_,0.]);q=M@(P-C);px,py=q[0]/q[2]*FC_+W/2,q[1]/q[2]*FC_+H/2;R=.128/q[2]*FC_;e=ss(5.12,6.05,t);j_=int(np.argsort(np.argsort([h_[0]+.01*k_ for k_,h_ in enumerate(HOLE)]))[i]);tx_=W*(.06+.098*j_);ty_=hor+(40+((i*7)%10)*34);px,py=mix(px,tx_,e),mix(py,ty_,e);R=mix(R,16,e)
            x0,y0,x1,y1=int(px-R),int(py-R),int(px+R),int(py+R);X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x1),min(H,y1)
            if X1<=X0 or Y1<=Y0:continue
            sp=cv2.resize(b,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)[Y0-y0:Y1-y0,X0-x0:X1-x0,None];out[Y0:Y1,X0:X1]+=sp*(A([.95,.95,1.],f32)*(1-e*(i%2))+A([.10,.07,1.],f32)*e*(i%2))*wA*.85
    a=ss(5.3,5.6,t)
    if a>0 and t<7.8:
        gw=(1-ss(6.5,6.9,t))*np.exp(-(((gx_-W/2)/640)**2+((gy_-430)/430)**2))[...,None]*A([.030,.018,.42],f32)*(.10+.55*ss(6.0,6.3,t)+.25*bt(t));out+=gw*a*sky;out=portrait(out,t,X_lights(hor))
    # words lie over the city, on the axis of the picture
    CC=A([0,0,2.]);MM=np.stack([A([1.,0,0]),A([0,1.,0]),A([0,0,-1.])]);z=W/FC_*2/1920
    def tw(k,cx_,by,wid,a0,a1,o0,o1,**q):put(out,k,CC,MM,((cx_-W/2)*z,(by-H/2)*z,0.),wid*z,UPV,UPR,ZN,ss(a0,a1,t),1-ss(o0,o1,t),depth=.035,glow=1.7,light=1.15 if q.get('g') else 1.05,**q)
    tw('letem',560,1000,410,5.06,5.32,5.80,5.94,txt="let 'em",g=True);tw('Know',1130,1015,560,5.32,5.56,5.82,5.96)
    tw('its',750,1000,215,5.93,6.05,6.30,6.42,txt="it's",g=True);tw('On',1060,1015,310,5.99,6.12,6.32,6.44)
    tw('for',690,1005,250,6.42,6.56,7.18,7.38,g=True);tw('Life',1080,1015,470,6.54,6.80,7.18,7.38)
    return F*(1-u)+out
def post(F,n,t):
    s=cv2.resize(F,(W//4,H//4),interpolation=cv2.INTER_AREA);b=np.clip(s-.60,0,None);b=G(b,5)*.55+G(b,22)*.6;F=F+cv2.resize(b,(W,H));F=F*VG;F=F/(1+np.clip(F-.8,0,None)*.7);q=np.random.default_rng(n%8).normal(size=(H//2,W//2)).astype(f32);F=F+cv2.resize(q,(W,H))[...,None]*.013
    return np.uint8(np.clip(F*(.75+.25*cl((t+O)/.10))*(1-ss(10.62,10.9,t)),0,1)*255)
from west9 import west
def frame(n):
    t=n/FPS-O;C0,M0,*_=cam(t);C1,M1,*_=cam(t+.5/FPS);mv=np.linalg.norm(C1-C0)/_[1]*FC_ if t<5.2 else 0;m=1 if mv<5 else 2 if mv<14 else 3 if mv<32 else 5;o=0
    if t>7.9:m=5
    for j in range(m):
        q=t+.5*j/m/FPS;w=ss(7.02,7.50,q)
        if w<1:
            if q<5.95:F,C,M,rot=scene(q)
            else:F=np.zeros((H,W,3),f32);C,M,_,_=cam(q);rot=0
            F=city(q,F,C,M,rot) if q>4.8 else F
        if w>0:Q=west(q);F=Q if w>=1 else F*(1-w)+Q*w+0*F
        o=o+F
    return post(o/m,n,t)
if __name__=='__main__':
    if sys.argv[1]=='still':
        for a in map(float,sys.argv[2:]):cv2.imwrite(f'v9/f{a+O:05.2f}.jpg',frame(int(round((a+O)*FPS))),[1,93])
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]);p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -crf 12 -pix_fmt yuv420p v9/p{a:04d}.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(a,b):p.stdin.write(frame(n).tobytes())
        p.stdin.close();p.wait()
