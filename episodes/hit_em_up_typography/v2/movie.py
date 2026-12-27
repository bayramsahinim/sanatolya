import sys;sys.path[:0]=['h']
import eng,os;from eng import *
T0=13.09;END=51.0;N=int((END-T0)*FPS)
PG=A(.955,.965,.97);INK=A(.045,.04,.045);R_=A(.09,.05,.86);W_=A(.97,.98,.985)
KT=np.array([float(x) for x in open('h2/k.t')]);QT=np.array([float(x) for x in open('h2/q.t')]);OT={k:np.array([float(x) for x in open(f'h2/{k}.t')]) for k in 'abc'}
@lru_cache(4)
def pic(n):
    "enlarged edges, the film's own skin and cloth inside them"
    o=cv2.resize(cv2.imread(f'h2/{n[0]}/{int(n[1:5])+1:04d}.png'),(1920,1440),interpolation=4).astype(f32)/255
    x=cv2.imread(f'h2/u/{n}.jpg')
    if x is None:return cn(o,0,1)
    x=x.astype(f32)/255;o=o+(o-G(o,2.2))*.7;l=x.mean(2);e=cv2.dilate(cv2.absdiff(l,G(l,3.)),np.ones((7,7)));e=G(ss(.10,.22,e),2.)[...,None]
    w=.62*(1-e)+.12*e;return cn(x*(1-w)+o*w,0,1)
def grade(x,k=.80):
    "black, white and the warm colours: skin, gold, boots, red"
    g=x@A(.12,.38,.50);g=(cn((g-.03)/.90,0,1)**.92)[...,None];b,m,r=x[...,0],x[...,1],x[...,2];w=np.maximum(ss(0,.10,m-b)*ss(.02,.14,r-m),ss(.25,.45,r-m)*ss(.25,.45,r-b))[...,None]*k;return (g*(1-w)+cn((x-.02)/.95,0,1)*w).astype(f32)
def near(t):return f'k{int(np.abs(KT-t).argmin()):04d}'
@lru_cache(4)
def layer(t):
    "picture and matte (None: white studio, laid on the page by multiplying)"
    if 21.897<=t<23.10:return clean(grade(pic(f'q{int(np.abs(QT-(t-16.70)).argmin()):04d}'))),None
    if 30.650<=t<33.08:return clean(grade(pic(f'q{int(np.abs(QT-(t-20.16)).argmin()):04d}'))),None
    for t0,t1,k,o in((20.646,21.897,'b',101.25),(33.08,33.7355,'a',30.03),(42.834,43.9605,'c',-38.74)):
        if t0-.004<=t<t1:return clean(grade(pic(f'{k}{int(np.abs(OT[k]-(t+o)).argmin()):04d}'))),None
    n=near(t)
    if t>45.9 and not 46.46<=t<47.085:
        s=f'h2/x/{t:.4f}.jpg'
        if os.path.exists(s):return clean(grade(cv2.imread(s).astype(f32)/255)),None
    kind='hall' if 33.735<=t<35.905 else None
    if kind is None:return clean(grade(pic(n) if t<46.0 or 0 else pic(n)),t),None
    # the corridor stays whole: its pink turns white, its red our red, the man black and white
    x=pic(n);a=cv2.resize(cv2.imread(f'h2/m/{n[1:]}.png',0),(1920,1440),interpolation=2).astype(f32)/255;a=G(ss(.15,.8,a),1.2)
    y=G(x,5.);r=y[...,2];bg=ss(.10,.28,x[...,2]-x[...,1])*ss(.30,.55,x[...,2]);bg=bg*(1-a*ss(1000,900,np.mgrid[0:1440,0:1920][0].astype(f32)))
    bg=np.maximum(bg,(1-ss(.0,.3,a))*ss(.05,.2,y[...,2]-y[...,1])*ss(.3,.5,r));p=ss(.42,1.0,y[...,0]/np.maximum(r,.2))[...,None];L=x@A(.12,.38,.5);g=(cn((L-.03)/.88,0,1)**.86)[...,None]
    red=R_*(.35+.72*(.5*x[...,2]+.5*r)[...,None])+.10*ss(.3,.8,L)[...,None];wh=(.78+.22*ss(.25,.9,.5*L+.5*(y@A(.12,.38,.5))))[...,None]*A(1,1,1)
    c=g*(1-bg[...,None])+bg[...,None]*(red*(1-p)+wh*p);return clean(cn(c,0,1)),None
def clean(c,t=0):
    c=cn((c-.0)/.965,0,1);c[:20]=c[20:21];c[-6:]=c[-7:-6];c[:, :24]=c[:,24:25];c[:,-26:]=c[:,-27:-26];return c
# ------------------------------------------------ camera: time, scale, left, top
CAM=[(12.92,.86,-90,-40),(13.6,.87,-100,-50),(14.5,.87,-60,-165),(14.9,.88,-60,-170),(15.6,1.04,-38,-190),(17.6,1.06,-58,-215),(18.3,.99,-22,-150),(20.645,1.03,-24,-175),
(20.646,.80,-220,10),(21.896,.82,-240,4),(21.897,.90,-90,-90),(23.105,.93,-110,-105),(23.106,1.04,-38,-30),(25.1,1.06,-58,-45),(25.8,1.04,-38,-170),(27.7,1.06,-58,-200),(28.5,.80,40,-36),(29.3,.80,40,-36),(30.655,.92,-60,-140),
(30.656,.88,-26,-60),(32.3,.88,-26,-70),(33.079,.92,-26,-70),(33.08,.80,430,-50),(33.735,.82,410,-60),(33.736,1.04,-38,-130),(35.91,1.10,-96,-150),(35.911,1.04,-38,-130),(37.203,1.08,-77,-160),(37.204,1.04,-38,-270),(38.4,1.06,-58,-290),(39.2,1.04,-38,-190),(40.2,1.04,-38,-175),(42.833,1.08,-40,-200),
(42.834,.96,-340,-296),(43.96,1.0,-380,-330),(43.961,.86,60,-150),(45.1,.86,60,-150),(45.8,.88,-130,-190),(48.42,.98,-230,-330),(49.0,.90,-110,-190),(51.0,.90,-110,-150)]
def cam(t):
    j=max(i for i,c in enumerate(CAM) if c[0]<=t+1e-6);a=CAM[j]
    if j+1==len(CAM):return a[1:]
    b=CAM[j+1];u=(t-a[0])/(b[0]-a[0]);u=u*u*(3-2*u) if b[0]-a[0]<1.2 else u;return tuple(mix(p,q,u) for p,q in zip(a[1:],b[1:]))
def film(t):
    "the end runs in slow motion"
    if t<45.90:return t
    if t<48.42:u=(t-45.90)/2.52;return 45.90+.56*u
    if t<49.05:return 46.46+(t-48.42)
    return 47.09+(t-49.05)*.17
def shot(F,t,dx=0,dy=0,z=1.):
    c,a=layer(round(t,4));s,x,y=cam(t);k=z*(1+.010*hit(t,BT));x=960+(x-960)*k;y=540+(y-540)*k;s*=k;m=A((s,0,x+dx),(0,s,y+dy));fl=cv2.INTER_AREA if s<.9 and 0 else cv2.INTER_CUBIC
    P=cv2.warpAffine(c,m,(W,H),flags=fl,borderMode=0,borderValue=(1,1,1));return F*cn(P,0,1)
BT=[13.11+.6303*k for k in range(-1,54)]
# one white studio: at a cut the camera runs on to the next men
RUN=[(20.646,-1,0),(21.897,0,1),(30.656,-1,0),(33.08,0,-1),(33.736,0,1),(42.834,-1,0),(43.961,1,0)]
def page():return full(PG)
def base(t):
    t=film(t)
    for tc,dx,dy in RUN:
        if tc-.13<=t<tc+.17:
            n=19;O=0
            for i in range(n):
                q=t+(i/(n-1)-.5)/FPS*.9;F=page()
                u=(q-(tc-.13))/.30;v=u*u*(3-2*u);A_=(v,min(t,tc-.002));B_=(v-1,max(t,tc+.002))
                if v<.97:F=shot(F,A_[1],dx*v*2000,dy*v*1500)
                if v>.03:F=shot(F,B_[1],dx*(v-1)*2000,dy*(v-1)*1500)
                O=O+F/n
            return O
    return shot(page(),t)
# ------------------------------------------------ the words
P=[]
def say(t1,ws,cx,cy,size,wid=None,col=INK,**k):P.append((ws[0][0],t1,ws,cx,cy,size,wid,col,k))
r=R_
exec(open('h2/words.py').read())
OUT=lambda c:INK if c[1]>.5 else W_
def words(F,t):
    f=film(t);run=[(tc,dx,dy) for tc,dx,dy in RUN if tc-.13<=f<tc+.17]
    for t0,t1,ws,cx,cy,size,wid,col,k in P:
        if t0-.03<=t<t1:
            x=y=0;o=1-ss(t1-.05,t1,t)
            if run:
                tc,dx,dy=run[0];u=(f-(tc-.13))/.30;v=u*u*(3-2*u)
                if t0<tc-.12:x,y=dx*v*2000,dy*v*1500
                else:x,y=dx*(v-1)*2000,dy*(v-1)*1500
            line(F,t,ws,cx+x,cy+y,size*(1+.02*(t-t0)),col,wid=wid,out=OUT,op=o,pop=.22,**k)
def frame(t):
    F=base(t);words(F,t)
    if t>=49.05:
        z=1+.35*math.exp(-(t-49.05)*13);logo(F,1330,560,240*z*(1+.012*(t-49.05)),INK,eo(49.03,49.13,t))
    elif t<48.42:logo(F,1752,1030,46,INK,.75)
    return F
def logo(F,cx,cy,size,col,op):
    a,b,c=width('godrap',size,'r'),size*.17,width('tv',size,'r');x=cx-(a+b*2+c)/2;K=dict(op=op,out=W_)
    put(F,'godrap',x+a/2,cy,size,col,'r',**K);put(F,'tv',x+a+b*2+c/2,cy,size,col,'r',**K);put(F,'.',x+a+b,cy,size,R_,'r',op=op)
def post(F,t):
    F=F*(1-.10*(np.hypot((X_-960)/1100,(Y_-540)/700)**2).clip(0,1.4)*.6)[...,None];k=ss(50.25,50.95,t);F=F*(1-k)
    return np.uint8(cn(F+((grain(int(t*24)%7)*(.005+.012*ss(.02,.10,F.mean(2))*(1-ss(.55,.9,F.mean(2))))))[...,None],0,1)*255+.5)
if __name__=='__main__':
    if sys.argv[1]=='s':
        for a in sys.argv[2:]:cv2.imwrite(f'h/st/{float(a):.2f}.jpg',cv2.resize(post(frame(float(a)),float(a)),(960,540),interpolation=3),[1,93])
    else:
        import subprocess;a,b=int(sys.argv[2]),int(sys.argv[3]);p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24000/1001','-i','-','-c:v','libx264','-preset','faster','-crf','11','-pix_fmt','yuv444p',f'h2/r/x{a:04d}.mp4'],stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(post(frame(T0+i/FPS),T0+i/FPS).tobytes())
        p.stdin.close()
        if p.wait()==0:os.replace(f'h2/r/x{a:04d}.mp4',f'h2/r/r{a:04d}.mp4')
