import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
RED=(22,20,226);CREAM=(214,232,244);BLK=(10,10,12)  # BGR
F={'goth':'fonts/UnifrakturCook-Bold.ttf','pir':'fonts/PirataOne-Regular.ttf','mark':'fonts/PermanentMarker-Regular.ttf','anton':'fonts/Anton-Regular.ttf','sedg':'fonts/SedgwickAveDisplay-Regular.ttf'}
def noise(h,w,s,seed,oct=4):
    r=np.random.default_rng(seed);o=np.zeros((h,w),np.float32);a=1;t=0
    for i in range(oct):
        n=r.random((max(2,int(h/s)+2),max(2,int(w/s)+2)),np.float32)
        o+=a*cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC);t+=a;a*=.5;s=max(1,s/2)
    return o/t
def tmask(txt,font,size,pad=60,sp=0):
    f=ImageFont.truetype(F[font],size)
    if sp:
        w=sum(f.getlength(c)+sp for c in txt)
    b=f.getbbox(txt);W=int((w if sp else b[2]-b[0])+2*pad);H=int(b[3]-b[1]+2*pad)
    im=Image.new('L',(W,H));d=ImageDraw.Draw(im);x=pad-b[0]
    if sp:
        for c in txt: d.text((x,pad-b[1]),c,255,font=f);x+=f.getlength(c)+sp
    else: d.text((x,pad-b[1]),txt,255,font=f)
    return np.asarray(im).astype(np.float32)/255
def rgba(bgr,a): 
    if isinstance(bgr,tuple): bgr=np.ones(a.shape+(3,),np.float32)*np.array(bgr,np.float32)/255
    return np.dstack([bgr,np.clip(a,0,1)]).astype(np.float32)   # straight alpha 0..1
def over(d,s):
    a=s[...,3:];o=a+d[...,3:]*(1-a)
    c=(s[...,:3]*a+d[...,:3]*d[...,3:]*(1-a))/np.maximum(o,1e-5)
    return np.dstack([c,o])
def chrome(txt,font='goth',size=420,seed=1,warm=0):
    m=tmask(txt,font,size,80);b=(m>.5).astype(np.uint8)
    dt=cv2.distanceTransform(b,cv2.DIST_L2,5);R=size*.05
    h=np.sqrt(np.clip(1-(1-np.clip(dt/R,0,1))**2,0,1))*R
    h=cv2.GaussianBlur(h,(0,0),size*.005)
    gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8;gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8
    nz=1/np.sqrt(1+gx**2+gy**2);nx=-gx*nz;ny=-gy*nz
    H,W=m.shape;yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    # reflected environment: banded studio, shifts across face
    e=ny*1.1+nx*.35+.30*np.sin((xx*.8+yy*1.6)/size*5.2)+.12*noise(H,W,size*.25,seed)
    v=np.interp(e,[-1.2,-.7,-.42,-.2,0,.14,.2,.42,.7,1.1],[1,.95,.45,.8,1,.72,.16,.3,.62,.2])
    hatch=.5+.5*np.sin((xx+yy*.35)*2*np.pi/5); v=v-(.13*hatch*(v<.55))
    ed=np.clip(1-dt/(size*.012),0,1); v=v*(1-.75*ed)
    v=np.clip(v,0,1.0)[...,None]
    c=v*np.array([.97,.985,1.],np.float32)
    k=cv2.GaussianBlur(m,(0,0),1)
    d=int(size*.03);ext=np.zeros_like(m)
    for i in range(1,d): ext=np.maximum(ext,np.roll(m,(i,int(i*.6)),(0,1)))
    out=rgba((14,12,16),cv2.dilate(ext,np.ones((5,5))))
    sh=cv2.GaussianBlur(np.roll(ext,(d,d),(0,1)),(0,0),size*.03)*.8
    out=over(rgba((0,0,0),sh),out)
    return over(out,rgba(c.astype(np.float32),k))
def spray(txt,col=RED,font='sedg',size=300,seed=2,drips=7):
    m=tmask(txt,font,size,120);H,W=m.shape;r=np.random.default_rng(seed)
    a=m.copy()
    ys,xs=np.where(m>.5);y1=np.percentile(ys,70);c=np.where(ys>y1)[0]
    for i in r.choice(c,drips):
        x,y=int(xs[i]),int(ys[i]);L=int(r.uniform(.1,.32)*size);cv2.line(a,(x,y),(x,min(H-8,y+L)),1.,int(r.integers(4,8)),cv2.LINE_AA);cv2.circle(a,(x,min(H-8,y+L)),5,1.,-1,cv2.LINE_AA)
    for i in range(260):
        j=r.integers(len(xs));s=r.normal(0,size*.13,2);cv2.circle(a,(int(xs[j]+s[0]),int(ys[j]+s[1])),int(abs(r.normal(0,2.6)))+1,1.,-1,cv2.LINE_AA)
    n=noise(H,W,7,seed);a=a*np.clip((n-.27)*14,.12,1)
    ov=cv2.GaussianBlur(m,(0,0),size*.05)*.25*(r.random((H,W))>.6)
    return rgba(col,np.maximum(a,ov))
def stamp(txt,fg=CREAM,bg=None,font='anton',size=200,seed=3,sp=0):
    m=tmask(txt,font,size,int(size*.28),sp);H,W=m.shape
    w=np.clip((noise(H,W,9,seed)-.25)*12,.0,1)
    if bg is None: return rgba(fg,m*w)
    o=rgba(bg,torn(H,W,seed,5,6)); return over(o,rgba(fg,m*w))
def torn(H,W,seed,amp=16,inset=18):
    r=np.random.default_rng(seed);p=[]
    def e(n):
        t=cv2.GaussianBlur(r.normal(0,1,(1,n)).astype(np.float32),(0,0),2)[0]*2.0+r.normal(0,.35,n);return np.clip(t*amp*.5,-inset+1,inset)
    nx=max(8,W//9);ny=max(8,H//9);x=np.linspace(inset,W-inset,nx);y=np.linspace(inset,H-inset,ny)
    p+=list(zip(x,inset+e(nx)));p+=list(zip(W-inset+e(ny)-1,y));p+=list(zip(x[::-1],H-inset+e(nx)-1));p+=list(zip(inset+e(ny),y[::-1]))
    m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.array(p,np.int32)],255,cv2.LINE_AA);return m.astype(np.float32)/255
def neon(txt,col,font='sedg',size=260):
    m=tmask(txt,font,size,130);core=cv2.GaussianBlur(m,(0,0),1.2)
    g=sum(cv2.GaussianBlur(m,(0,0),s)*w for s,w in((6,.6),(20,.6),(48,.5)))
    a=np.clip(core+g,0,1);c=np.array(col,np.float32)/255
    e=cv2.GaussianBlur(cv2.erode(m,np.ones((5,5))),(0,0),2.5)[...,None]
    return rgba((c*(1-e*.85)+e*.85).astype(np.float32),a)
def halftone(g,p=7,ang=45,lo=(12,10,12),hi=CREAM,mix=.45):
    H,W=g.shape;yy,xx=np.mgrid[0:H,0:W].astype(np.float32);t=np.deg2rad(ang)
    u=(xx*np.cos(t)+yy*np.sin(t))*2*np.pi/p;v=(-xx*np.sin(t)+yy*np.cos(t))*2*np.pi/p
    s=(np.cos(u)+np.cos(v))*.25+.5
    k=np.clip((g-s)*4+.5,0,1);k=(k*mix+g*(1-mix))[...,None]
    return (np.array(lo,np.float32)*(1-k)+np.array(hi,np.float32)*k)/255
def paper(H,W,col=RED,seed=5,spl=90):
    n=noise(H,W,260,seed)*.55+noise(H,W,14,seed+1)*.45
    im=np.array(col,np.float32)/255*(.62+.75*(n[...,None]))
    r=np.random.default_rng(seed)
    cr=np.zeros((H,W),np.float32)
    for i in range(5):
        if r.random()<.5: x=r.integers(W);pts=[(x+int(r.normal(0,3)),y) for y in range(0,H+20,20)]
        else: y=r.integers(H);pts=[(x,y+int(r.normal(0,3))) for x in range(0,W+20,20)]
        cv2.polylines(cr,[np.array(pts,np.int32)],False,1.,1,cv2.LINE_AA)
    cr=(cr+cv2.GaussianBlur(cr,(0,0),4)*1.2)*(noise(H,W,20,seed+3)>.42);im=im+cr[...,None]*.35
    k=np.zeros((H,W),np.float32)
    for i in range(spl*4): cv2.circle(k,(int(r.integers(W)),int(r.integers(H))),int(abs(r.normal(0,3.6)))+1,float(r.uniform(.4,.95)),-1,cv2.LINE_AA)
    im*=1-k[...,None]*.9
    return np.clip(im,0,1).astype(np.float32)
def brush(H,W,seed=1,col=BLK):
    "dry-brush band filling the canvas horizontally"
    r=np.random.default_rng(seed);a=np.zeros((H,W),np.float32)
    y0=cv2.GaussianBlur(r.normal(0,1,(H,1)).astype(np.float32),(0,0),1.5)*W*.03
    l=np.linspace(-1,1,H);dens=np.clip(1.25-abs(l)**5*1.3,0,1)
    st=noise(H,8,3,seed)[:,:1];lo=cv2.resize(noise(H,60,6,seed+2),(W,H))
    for y in range(H): a[y,int(max(0,W*.03+y0[y,0])):int(W*.97+y0[y,0])]=1
    a*=np.clip((dens[:,None]+(st-.5)*1.2+(lo-.5)*.9-.35)*7,0,1)
    return rgba(col,a)
def crown(size=300,col=CREAM):
    S=size*2;m=np.zeros((S,S),np.float32)
    P=np.array([(.12,.42),(.24,.8),(.8,.74),(.86,.3),(.66,.55),(.5,.22),(.36,.58),(.12,.42)])*S
    cv2.polylines(m,[P.astype(np.int32)],False,1.,int(S*.035),cv2.LINE_AA)
    for q in P[[0,3,5]]: cv2.circle(m,tuple(int(v) for v in q),int(S*.04),1.,-1,cv2.LINE_AA)
    cv2.line(m,(int(.25*S),int(.89*S)),(int(.8*S),int(.83*S)),1.,int(S*.03),cv2.LINE_AA)
    n=noise(S,S,9,4);return cv2.resize(rgba(col,m*np.clip((n-.27)*14,.2,1)),(size,size),interpolation=cv2.INTER_AREA)
def show(im,bg=(40,30,160)):
    b=np.ones(im.shape[:2]+(3,),np.float32)*np.array(bg,np.float32)/255;a=im[...,3:];return np.uint8(np.clip(b*(1-a)+im[...,:3]*a,0,1)*255)
