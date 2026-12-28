import sys;sys.path[:0]=['h7','h4','h3']
import eng,os;from eng import *
T0=13.09;END=57.9;N=int((END-T0)*FPS)
K=4/3;PG=A(.972,.978,.98);INK=A(.045,.04,.045);R_=A(.09,.05,.86);W_=A(.97,.98,.985)
KT=np.array([float(x) for x in open('h2/k.t')]);QT=np.array([float(x) for x in open('h2/q.t')]);OT={k:np.array([float(x) for x in open(f'h2/{k}.t')]) for k in 'abcde'}
@lru_cache(4)
def pic(n):
    x=cv2.imread(f'h3/u/{n}.jpg')
    if x is None:x=cv2.imread(f'h2/u/{n}.jpg')
    if x is None:x=cv2.imread(f'h2/{n[0]}/{int(n[1:5])+1:04d}.png')
    if x.shape[1]!=2560:x=cv2.resize(x,(2560,1920),interpolation=2)
    return x.astype(f32)/255
def grade(x,k=.80):
    "black, white and the warm colours: skin, gold, boots, red"
    g=x@A(.12,.38,.50);g=(cn((g-.03)/.90,0,1)**.92)[...,None];b,m,r=x[...,0],x[...,1],x[...,2];w=np.maximum(ss(0,.10,m-b)*ss(.02,.14,r-m),ss(.25,.45,r-m)*ss(.25,.45,r-b));e=np.ones((11,11),np.uint8);w=(np.minimum(w,G(cv2.dilate(cv2.erode(w,e),np.ones((17,17),np.uint8)),2.5))*k)[...,None];return (g*(1-w)+cn((x-.02)/.95,0,1)*w).astype(f32)
def dn(t):
    i=int(np.abs(OT['d']-t).argmin());q=OT['d'][i];return f'd{i-any(t<c-.001 and q>=c-.001 for c in(49.0907,50.9676))+any(t>=c-.001 and q<c-.001 for c in(49.0907,50.9676)):04d}'
def near(t):
    "never a frame from behind the next cut"
    i=int(np.abs(KT-t).argmin());return f'k{i-any(t<c-.001 and KT[i]>=c-.001 for c in(20.646,30.656,33.742,42.834,43.961)):04d}'
@lru_cache(4)
def layer(t):
    "picture and matte (None: white studio, laid on the page by multiplying)"
    if 21.897<=t<23.10:return clean(grade(pic(f'q{int(np.abs(QT-(t-16.70)).argmin()):04d}'))),None
    if 30.650<=t<33.08:return clean(grade(pic(f'q{int(np.abs(QT-(t-20.16)).argmin()):04d}'))),None
    for t0,t1,k,o in((20.646,21.897,'b',101.25),(33.08,33.7355,'a',30.03),(42.834,43.9605,'c',-38.74)):
        if t0-.004<=t<t1:return clean(grade(pic(f'{k}{int(np.abs(OT[k]-(t+o)).argmin()):04d}'))),None
    if t>=54.708:
        s=f'h4/x/{t:.4f}.jpg';e=t-54.71+92.843
        return clean(grade(cv2.imread(s).astype(f32)/255 if os.path.exists(s) else pic(f'e{int(np.abs(OT["e"]-e).argmin()):04d}'))),None
    if 49.0897<=t<50.9666:return clean(fire(pic(dn(t))),0),None
    if t>=50.9666:x=pic(dn(t));return clean(grade(x+(cn(x,0,1)**.74*.98-x)*LIFT),0),None
    n=near(t) if t<47.6 else dn(t)
    kind='hall' if 33.735<=t<35.90 else None
    if kind is None:return clean(grade(pic(n)),float(ss(-14,25,cam(t)[2]))),None
    # the corridor stays whole: its pink turns white, its red our red, the man black and white
    x=pic(n);a=cv2.resize(cv2.imread(f'h2/m/{n[1:]}.png',0),(2560,1920),interpolation=2).astype(f32)/255;a=G(ss(.15,.8,a),1.2)
    y=G(x,6.5);r=y[...,2];bg=ss(.10,.28,x[...,2]-x[...,1])*ss(.30,.55,x[...,2]);bg=bg*(1-a*ss(1333,1200,np.mgrid[0:1920,0:2560][0].astype(f32)))
    bg=np.maximum(bg,(1-ss(.0,.3,a))*ss(.05,.2,y[...,2]-y[...,1])*ss(.3,.5,r));p=ss(.42,1.0,y[...,0]/np.maximum(r,.2))[...,None];L=x@A(.12,.38,.5);g=(cn((L-.03)/.88,0,1)**.86)[...,None]
    red=R_*(.35+.72*(.5*x[...,2]+.5*r)[...,None])+.10*ss(.3,.8,L)[...,None];wh=(.78+.22*ss(.25,.9,.5*L+.5*(y@A(.12,.38,.5))))[...,None]*A(1,1,1)
    c=g*(1-bg[...,None])+bg[...,None]*(red*(1-p)+wh*p);return clean(cn(c,0,1),0),None
def fire(x):
    "the curtain our red, the flames white, the men black and white"
    y=G(x,5.);b,g,r=y[...,0],y[...,1],y[...,2];bg=np.maximum(ss(-.02,.09,b-g)*ss(.22,.42,r),ss(.44,.56,r-g)*ss(-.20,-.08,b-g)*ss(.45,.32,g));bg=G(cv2.morphologyEx(bg,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(45,45))),2.);L=x@A(.12,.38,.5);m=(cn((L-.05)/.80,0,1)**.95)[...,None];m=np.maximum(m,ss(.55,.85,x[...,1])[...,None])
    red=R_*(.30+.85*r)[...,None];return cn(m*(1-bg[...,None])+red*bg[...,None],0,1)
LIFT=ss(760,690,np.arange(1920,dtype=f32))[:,None,None]
FT=ss(36,130,np.arange(1920,dtype=f32))[:,None,None]
def clean(c,top=1):
    c=cn(c/.955,0,1);c[:27]=c[27:28];c[-8:]=c[-9:-8];c[:, :32]=c[:,32:33];c[:,-35:]=c[:,-36:-35]
    return 1-(1-c)*(1-top*(1-FT)) if top else c
# ------------------------------------------------ camera: time, scale, left, top
CAM=[(12.92,.86,-90,-40),(13.6,.87,-100,-50),(14.5,.87,-60,-165),(14.9,.88,-60,-170),(15.55,.98,-60,-120),(16.25,1.04,-38,160),(17.6,1.06,-58,140),(18.3,1.03,-30,130),(20.645,1.05,-44,130),
(20.646,.80,-220,10),(21.896,.82,-240,4),(21.897,.90,-90,-90),(23.098,.93,-110,-105),(23.099,1.04,-38,-16),(25.15,1.07,-68,-24),(25.62,1.04,-38,170),(27.7,1.06,-58,150),(28.5,.80,40,-36),(29.3,.80,40,-36),(30.655,.92,-60,-140),
(30.656,.88,-26,-60),(32.3,.88,-26,-70),(33.079,.92,-26,-70),(33.08,.80,430,-50),(33.735,.82,410,-60),(33.736,1.04,-38,-130),(35.90,1.10,-96,-150),(35.901,1.04,-38,-110),(37.194,1.07,-60,-122),(37.195,1.04,-38,-60),(38.2,1.05,-48,-60),(39.2,1.04,-38,60),(40.2,1.04,-38,130),(42.833,1.06,-50,140),
(42.834,.96,-340,-296),(43.96,1.0,-380,-330),(43.961,.86,60,-150),(45.1,.86,60,-150),(45.8,.88,-130,-190),(46.85,.93,-150,-240),(47.5,1.04,-38,130),(49.089,1.06,-58,120),(49.09,1.04,-38,-20),(50.966,1.08,-76,-50),(50.967,1.0,-330,0),(53.05,1.02,-355,0),(54.0,1.24,-725,-20),(54.707,1.27,-760,-24),(54.708,.98,-420,-250),(54.93,.98,-420,-250),(56.5,1.12,-610,-330)]
def cam(t):
    j=max(i for i,c in enumerate(CAM) if c[0]<=t+1e-6);a=CAM[j]
    if j+1==len(CAM):return a[1:]
    b=CAM[j+1];u=(t-a[0])/(b[0]-a[0]);u=u*u*(3-2*u) if b[0]-a[0]<1.2 else u;return tuple(mix(p,q,u) for p,q in zip(a[1:],b[1:]))
SP=np.cumsum(1-.55*ss(.2,.6,np.arange(0,4,.001)))*.001
def film(t):
    "one steady run; only the last picture slows down"
    return t if t<54.71 else 54.71+float(np.interp(t-54.71,np.arange(0,4,.001),SP))
# photographs: scale, left, top (px), the point the camera nears, from, to, the ghost behind (shift, scale), the words it answers
PH={'l':(.84,215,0,800,300,21.8,23.1,(1150,1.5),(22.44,22.86)),'b':(1.20,1090,-10,1760,330,25.8,27.45,(-1500,1.55),(26.22,26.80)),'d':(1.02,-40,-520,663,655,23.0,24.7,None,(23.28,23.70,24.22)),'g':(.70,30,-60,900,420,24.5,25.8,(1500,1.5),(24.92,25.48)),
't':(.405,290,22,1240,500,35.9,37.7,(0,1.5),(35.98,36.30,36.52,37.04)),'w':(1.0,-40,-62,640,480,37.6,39.7,(1250,1.5),(38.34,38.88,39.20)),'n':(.305,-130,-4,620,700,47.6,49.2,(1300,1.5),(48.34,48.66)),'z':(.5,10,-78,900,420,50.0,51.0,(1450,1.4),(50.20,50.77)),'c':(.5,510,78,1280,800,11.5,13.2,None,(11.849,12.164,12.479)),'f':(.76,-40,45,760,300,37.6,39.7,(1150,1.45),(38.34,38.88,39.20)),'k':(.87,-90,-60,760,560,50.0,51.0,None,(50.20,50.77))}
def warm(x,k):
    g=x@A(.12,.38,.50);g=(cn((g-.03)/.92,0,1)**.92)[...,None];w=G(ss(.03,.13,x[...,2]-x[...,0]),1.5)[...,None]*k;return g*(1-w)+cn((x-.02)/.94,0,1)*w
# drawn corrections of the masks, in pixels of the pictures as sent
SUB={'m':[[(99,276),(122,262),(164,358),(151,366)]],'r':[[(868,390),(1069,380),(1069,562),(1000,552),(968,538),(940,520),(858,462)]],'c':[[(235,233),(206.5,300),(217,304),(217,314),(211,322),(212,328),(204,338),(188,362),(285,362),(285,200),(236,200)]],'z':[[(517,192),(508,206),(502,230),(500,262),(565,262),(565,190)]]}
ADD={'m':[[(396,150),(398,128),(410,108),(430,97),(455,94),(470,101),(479,107),(500,104),(517,107),(523,116),(515,119),(500,116),(492,121),(500,134),(504,150),(507,165),(506,195),(500,220),(480,250),(440,250),(410,200),(394,205),(388,185),(391,172)],
  [(390,232),(388,262),(366,264),(350,273),(327,292),(319,330),(325,368),(352,396),(400,430),(500,480),(560,560),(600,560),(614,510),(620,430),(624,390),(622,330),(607,270),(595,243),(555,231),(505,219),(497,225),(470,250),(440,262),(425,236)],
  [(240,480),(560,480),(610,600),(640,705),(655,800),(668,905),(684,936),(684,960),(592,975),(540,968),(480,955),(425,948),(362,950),(330,950),(262,925),(230,925),(222,870),(262,770),(300,690)],
  [(625,556),(640,566),(675,570),(706,577),(709,590),(709,626),(726,638),(728,655),(712,671),(696,668),(697,700),(698,788),(688,788),(668,765),(650,730),(640,700),(610,600)]],
 'r':[[(-20,254),(60,254),(140,256),(300,262),(395,271),(420,330),(560,420),(690,452),(742,420),(768,411),(860,472),(962,540),(1000,556),(1069,572),(1100,575),(1100,1100),(-20,1100)]],'c':[[(319,290),(307,297),(299,310),(298,321),(301,332),(307,338),(314,333),(322,312)]],
 'n':[[(845,598),(905,618),(930,636),(915,700),(850,700)],[(990,495),(1062,478),(1062,530),(990,545)],[(1040,1020),(1078,1030),(1092,1098),(1080,1150),(1068,1210),(1030,1210)]],
 'z':[[(478,146),(497,147),(512,154),(516,175),(513,195),(505,207),(500,232),(499,264),(488,277),(478,270)],[(478,285),(486,267),(505,261),(520,274),(542,275),(560,291),(572,322),(572,345),(478,345)],[(556,374),(590,371),(607,384),(621,400),(628,418),(632,442),(612,458),(556,472)],[(578,358),(620,362),(655,373),(678,391),(692,420),(699,455),(703,490),(703,517),(688,534),(640,510),(596,450),(590,400)],[(556,455),(590,480),(602,560),(609,628),(590,628),(556,560)],[(345,345),(380,333),(495,375),(540,400),(562,480),(562,560),(330,560),(320,420)]]}
@lru_cache(None)
def alpha(n):
    if n=='d':
        a=ss(.35,.95,G(np.load('h7/p/da.npy').astype(f32),1.2));k=np.zeros(a.shape,np.uint8);p=np.array([(286,255),(274,266),(271,285),(270,305),(269,325),(272,337),(284,345),(300,350),(312,354),(345,345),(345,250)],f32)*4;cv2.fillPoly(k,[np.int32(p)],1);a=a*(1-ss(.35,.65,G(k.astype(f32),7.)));q=a.shape;z=np.zeros(q,np.uint8);cv2.fillPoly(z,[np.int32(np.array([(-20,-20),(334,-20),(334,352),(349,372),(357,396),(359.5,425),(358,470),(352,520),(345,570),(-20,570)])*4)],255);return (a*ss(.3,.75,G(z.astype(f32)/255,5.))).astype(f32)
    h,w=cv2.imread(f'h7/p/{n}2.png').shape[:2];a=np.load(f'h7/p/{n}s.npy').astype(f32);b=np.uint8(a>0)
    b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));c,l,q,_=cv2.connectedComponentsWithStats(b);b=np.uint8(l==1+q[1:,4].argmax());c,l,q,_=cv2.connectedComponentsWithStats(1-b,connectivity=4)
    for j in range(1,c):
        if q[j,4]<700:b[l==j]=1
    m=np.where((b>0)==(a>0),cn(a*.35+.5,0,1),b).astype(f32);m=cv2.resize(m,(w,h),interpolation=2);r=ss(.46,.86,G(m,w/a.shape[1]*1.0)).astype(f32);kk=w/cv2.imread(f'h7/p/{n}0.jpg').shape[1]
    def area(L,q=1.6):
        z=np.zeros((h,w),np.uint8)
        for p in L:cv2.fillPoly(z,[np.int32(np.array(p)*kk)],255)
        return ss(.42,.72,cv2.GaussianBlur(z,(0,0),q*kk).astype(f32)/255)
    if n in SUB:r=r*(1-area(SUB[n],.7))
    if n in ADD:r=np.maximum(r,area(ADD[n],1.1 if n in'mr' else 1.6))
    if n=='c':
        g=cv2.cvtColor(cv2.imread('h7/p/c2.png'),6).astype(f32)/255;c=area([[(460,612),(475,606),(533,745),(503,745)]],.5);r=r*(1-c)+c*ss(.36,.56,G(g,1.2))
    return r.astype(f32)
@lru_cache(None)
def photo(n):
    rd=lambda p:cv2.imread(p).astype(f32)/255
    if n=='l':x=rd('h4/p/l2.png');a=np.load('h4/p/c.npy')[0:936,168:792];a=ss(.25,.92,G(cv2.resize(a,(x.shape[1],x.shape[0]),interpolation=2),1.))[...,None];return cn(warm(x,.88)*1.10,0,1)*a+1-a
    if n=='f':x=rd('h5/p/f2.png');a=ss(.35,.95,G(np.load('h5/p/fa.npy').astype(f32),1.2))[...,None];return cn(warm(x,.86)*1.08,0,1)*a+1-a
    if n=='d':
        x=cn((rd('h6/p/d2.png')-A(.05,.012,.02))/A(.90,.95,.94),0,1);x=cn(warm(x,.9)*1.06,0,1);return x*alpha('d')[...,None]+1-alpha('d')[...,None]
    if n in'cnzmr':
        x=rd(f'h7/p/{n}2.png')
        if n=='n':   # white fur keeps no dark rim
            z=np.zeros(x.shape[:2],f32);kk=x.shape[1]/1200;cv2.circle(z,(int(1047*kk),int(577*kk)),int(112*kk),1,-1);cv2.fillPoly(z,[np.int32(np.array([(900,400),(945,400),(945,628),(885,628)])*kk)],1);w=(G(z,3.)*(1-ss(.10,.22,x[...,2]-x[...,1])))[...,None];x=x*(1-w)+np.maximum(x*.97,A(.76,.75,.74))*w
        x=cn(warm(x**(.80 if n=='z' else .86 if n=='m' else .92 if n=='r' else 1.),0. if n in'mr' else .9)*(1.04 if n=='n' else 1.06),0,1);a=alpha(n)[...,None];return x*a+1-a
    if n in'gt':
        x=rd(f'h6/p/{n}2.png');a=np.load(f'h6/p/{n}s.npy').astype(f32);b=np.uint8(a>0);b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));c,l,q,_=cv2.connectedComponentsWithStats(b);b=np.uint8(l==1+q[1:,4].argmax());i=1-b;c,l,q,_=cv2.connectedComponentsWithStats(i,connectivity=4)
        for j in range(1,c):
            if q[j,4]<900:b[l==j]=1
        a=cn(a*.35+.5,0,1)*cv2.dilate(b,np.ones((3,3),np.uint8));a=np.maximum(a,cv2.erode(b,np.ones((5,5),np.uint8)));a=cv2.resize(a,(x.shape[1],x.shape[0]),interpolation=2);a=ss(.42,.92,G(a,5.))[...,None]
        if n=='t':x=cn(warm(x,.92)*1.12,0,1)
        else:y=cn((x@A(.2,.5,.3)-.05)/.78,0,1);x=(y*y*(3-2*y)*.45+y*.55)[...,None]*A(1,1,1)
        return x*a+1-a
    if n=='w':x=rd('h4/p/w2.png');a=ss(.35,.95,G(np.load('h6/p/wa.npy').astype(f32),1.2))[...,None];return cn(warm(x,.86)*1.06,0,1)*a+1-a
    if n=='k':x=cn((rd('h5/p/k2.png')[:1872]@A(.2,.5,.3)-.075)/.86,0,1);h,w=x.shape;e=ss(0,160,np.minimum(np.arange(w),w-1-np.arange(w)).astype(f32))*ss(0,90,np.arange(h,dtype=f32))[:,None]*ss(h-1,h-90,np.arange(h,dtype=f32))[:,None];return np.repeat((x*e)[...,None],3,2)
    return cn(rd('h4/p/b0.jpg')/.985,0,1)
@lru_cache(None)
def faint(n):return G(cv2.resize(photo(n),None,fx=.5,fy=.5,interpolation=3),3.)
def rs(k,deg,ax,ay,dx,dy):
    c,q=k*math.cos(math.radians(deg)),k*math.sin(math.radians(deg));return np.array([[c,-q,ax-c*ax+q*ay+dx],[q,c,ay-q*ax-c*ay+dy],[0,0,1]],f32)
def still(F,n,t,dx=0,dy=0,deg=0):
    "a photograph on the page: it breathes, steps nearer on the words, a pale copy drifts behind it"
    s,x,y,ax,ay,t0,t1,gh,hits=PH[n];u=(t-t0)/(t1-t0);k=(1+.05*u)*(1+.016*hit(t,BT))
    for h in hits:
        if t>h-.02:k*=1+.055*eo(h-.02,h+.12,t)+.03*math.exp(-max(t-h,0)*11)
    dg=deg+.55*math.sin((t-t0)*2.6);M=rs(k,dg,ax,ay,dx*K+10*math.sin((t-t0)*3.1),dy*K)
    warp=lambda im,m,bv=(1,1,1):cv2.warpAffine(im,m[:2],(W,H),flags=cv2.INTER_CUBIC,borderMode=0,borderValue=bv)
    if n in'k':
        c=cn(warp(photo(n),M@np.array([[s,0,x],[0,s,y],[0,0,1]],f32),(0,0,0)),0,1)
        return F*cn(warp(c,np.array([[1,0,dx*K*0],[0,1,dy*K],[0,0,1]],f32)),0,1) if dy else F*c
    if gh:
        g=gh[1]*s*2;m=rs(1+.05*u,-dg,ax,ay,dx*K*.8+(1 if gh[0]<0 else -1)*70*u,dy*K*.8)@np.array([[g,0,x+gh[0]*1.-(gh[1]-1)*300],[0,g,y-140],[0,0,1]],f32);F=F*(1-(1-cn(warp(faint(n),m),0,1))*.085*ss(t0+.02,t0+.25,t))
    c=photo(n);return F*cn(warp(c if s*k>.95 else G(c,.4),M@np.array([[s,0,x],[0,s,y],[0,0,1]],f32)),0,1)
def bulk(w,n):
    "only the large pieces"
    b=cv2.morphologyEx(np.uint8(w>.4),cv2.MORPH_OPEN,np.ones((13,13),np.uint8));c,l,q,_=cv2.connectedComponentsWithStats(b,connectivity=4);return G(cv2.dilate(np.uint8(np.isin(l,[j for j in range(1,c) if q[j,4]>n])),np.ones((17,17),np.uint8)).astype(f32),2.)
def coat(t,dx=0.):
    "the man in the red coat, alone on the white page"
    n=min(max(int(round((t-27.08)*FPS)),0),32);x=cv2.imread(f'h7/x/{n:03d}.png')
    if x is None:x=cv2.imread('h7/g/c%03d.png'%min(int(n*.43),14))
    x=G(x.astype(f32)/255,.8);y=G(x,1.5);w=ss(.20,.34,y[...,2]-y[...,1])*ss(.42,.6,y[...,2]);w=(w*bulk(w,14000))[...,None];L=x@A(.12,.38,.5)
    c=warm(x,.86)*(1-w)+w*(.72*R_*(.24+.90*x[...,2:3]**1.35)+.28*cn(x*A(.72,.72,1.)-.02,0,1)+.10*ss(.66,.97,L)[...,None]);wh=ss(.93,.995,x.min(2))[...,None];c=c*(1-wh)+wh
    u=(t-27.08)/1.3;jx,jy=jolt(t);k=(1+.05*u)*(1+.018*hit(t,BT))
    for h in(27.52,27.82,28.04):
        if t>h-.02:k*=1+.03*eo(h-.02,h+.12,t)
    m=rs(k,.6*math.sin(u*3),760,520,jx*K+dx,jy*K)@np.array([[1.16,0,20],[0,1.16,-125],[0,0,1]],f32);return cn(cv2.warpAffine(c,m[:2],(W,H),flags=cv2.INTER_CUBIC,borderMode=0,borderValue=(1,1,1)),0,1)
@lru_cache(None)
def big():
    x=cn(cv2.imread('h4/p/b0.jpg').astype(f32)/255/.985,0,1);a=ss(.3,.95,G(np.load('h6/p/ba.npy').astype(f32),1.))
    x[a>.98]=x[a>.98]*1.;return x,a
def man(F,cx,cy,k,deg=0.,op=1.):
    "the small one: centre of the lower edge, size; laid over what is there"
    x,a=big();h,w=a.shape;q=math.radians(deg);c,s_=k*math.cos(q),k*math.sin(q);m=np.array([[c,-s_,cx-c*w/2+s_*h],[s_,c,cy-s_*w/2-c*h]],np.float64);paste(F,x,a,m,op)
ROW=[(1280,26.22,0.),(720,26.62,0.),(1840,26.74,0.),(160,26.86,0.),(2400,26.98,0.)]
def biggie(F,t):
    "large on his name, small on 'small'; the juniors pop up beside him"
    if t<26.22:return still(F,'b',t)
    u=t-26.22;v=1-math.exp(-u*15)*math.cos(u*24) if u<.6 else 1.;e=cl(v,0,1.25)
    if t<26.40:e=min(e,eo(26.22,26.34,t)*1.1)
    k=mix(1.27,.53,e);x=mix(1090+1.2*600+60,1280,e);y=mix(-10+1.2*1455+60,1510,e)
    for n in(3,4,1,2):
        cx,tt,_=ROW[n]
        if t>tt-.01:o=t-tt;h=min(1.05,1-math.exp(-o*13)*math.cos(o*17));man(F,cx,1505+(1-h)*760,.46)
    man(F,x,y,k*(1+.03*hit(t,BT)),2.2*math.sin(u*9)*min(1,u*3));return F
def sweep(F,t):
    "he runs in from the left; each one he meets flies off the page"
    X=-1750*(1-eo(27.06,27.36,t));front=1330+X+80
    O=0;ns=15
    for i in range(ns):
        q=t+(i/(ns-1)-.5)/FPS*.7;E=F.copy()
        for n in(3,1,0,2,4):
            cx=ROW[n][0];tm=min(27.06+.30*(1-(1-cl((cx+480)/1750))**(1/3)),27.24+.02*n);o=max(0.,q-tm);man(E,cx+3900*o+2600*o*o,1505-(1900+240*n)*o+5200*o*o,.46 if n else .53,(330+60*n)*o)
        O=O+E/ns
    F=O
    c=coat(t,X);b=np.uint8(c.min(2)<.9);b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8));n,l,q,_=cv2.connectedComponentsWithStats(1-b,connectivity=4)
    for j in range(1,n):
        if q[j,4]<9000:b[l==j]=1
    a=G(cv2.erode(b,np.ones((3,3),np.uint8)).astype(f32),1.)[...,None];return np.minimum(F*(1-a)+c*a,np.maximum(c,F*0+a*0)*0+1)
SW=[13.82,19.90,27.82,28.04,39.86,43.24,51.20]
def jolt(t):
    j=sum(math.exp(-(t-q)*13)*math.sin((t-q)*70) for q in SW if 0<=t-q<.5);return 11*j,6*j
def shot(F,t,dx=0,dy=0,z=1.):
    for n,a,b in(('l',21.897,23.0985),('d',23.0985,24.64),('g',24.64,25.74),('t',35.97,37.72),('f',37.72,39.60),('n',47.66,49.0897)):
        if a<=t<b:return still(F,n,t,dx,dy)
    if 25.74<=t<27.04:return biggie(F,t)
    if 27.04<=t<27.50:return sweep(F,t)
    if 27.50<=t<28.36:return F*coat(t,dx*K)
    if 49.0897<=t<50.12:return still(F,'f',t,dx,dy)
    if 50.12<=t<50.9666:return still(F,'z',t,dx,dy)
    jx,jy=jolt(t);dx+=jx;dy+=jy
    c=layer(round(t,4))[0];s,x,y=cam(t)
    for q0 in(13.82,14.24):   # on the hard words red copies fan out behind him
        if q0-.01<=t<q0+.40 and t<14.62:
            e=t-q0;d=cn((.80-c.min(2))/.35,0,1).astype(f32);own=1-ss(.12,.5,cv2.warpAffine(G(d,5.),A((s,0,(x+dx)*K),(0,s,(y+dy)*K)),(W,H)))[...,None]
            for j in(3,2,1):
                for sd in(-1,1):
                    o=(.62-.15*j)*math.exp(-e*5.2)*min(1,(.40-e)*9);z_=cv2.warpAffine(d,A((s,0,(x+dx+sd*j*(150*(1-math.exp(-e*16)))) *K),(0,s,(y+dy)*K)),(W,H))[...,None]*o*own;F=F*(1-z_)+R_*1.08*z_
    k=z*(1+.013*hit(t,BT));x=960+(x-960)*k;y=540+(y-540)*k;s*=k;m=A((s,0,(x+dx)*K),(0,s,(y+dy)*K))
    if s<.9:q=max(.3,.45*(1/s-1));c=G(c,q)
    return F*cn(cv2.warpAffine(c,m,(W,H),flags=cv2.INTER_CUBIC,borderMode=0,borderValue=(1,1,1)),0,1)
BT=[13.11+.6303*k for k in range(-1,66)]
# one white studio: at a cut the camera runs on to the next men
RUN=[(28.36,-1,0),(30.656,-1,0),(33.08,0,-1),(33.736,0,1),(42.834,-1,0),(39.60,1,0),(43.961,1,0),(54.71,-1,0)]
def page():return full(PG)
def base(t0):
    "the words lie on the page, the men stand in front of them"
    t=film(t0)
    for tc,dx,dy in RUN:
        if tc-.13<=t<tc+.17:
            n=25;O=0
            for i in range(n):
                q=t+(i/(n-1)-.5)/FPS*.8;F=page();u=(q-(tc-.13))/.30;v=u*u*(3-2*u)
                if v<.97:F=shot(F,min(t,tc-.002),dx*v*2000,dy*v*1500)
                if v>.03:F=shot(F,max(t,tc+.002),dx*(v-1)*2000,dy*(v-1)*1500)
                O=O+F/n
            words(O,t0);return O
    if 33.735<=t<35.90:F=shot(page(),t);words(F,t0);return F
    if t0<13.085:return opening(t0)
    F=page();words(F,t0)
    return shot(F,t)
# ------------------------------------------------ the words
P=[]
def say(t1,ws,cx,cy,size,wid=None,col=INK,**k):P.append((ws[0][0],t1,ws,cx,cy,size,wid,col,k))
r=R_
exec(open('h7/words.py').read())
def words(F,t,front=0):
    f=film(t);run=[(tc,dx,dy) for tc,dx,dy in RUN if tc-.13<=f<tc+.17]
    for t0,t1,ws,cx,cy,size,wid,col,k in P:
        if max(t0-.03,k.get('v0',0))<=t<t1 and front==k.get('front',0):
            x=y=0;o=1-ss(t1-.05,t1,t)
            if 'auto' in k:dk=None if t<24.08 else np.maximum(ss(.82,.66,cv2.GaussianBlur(cv2.resize(cn(F,0,1).mean(2),(320,180),interpolation=3),(0,0),4)),ss(24.29,24.36,t))
            else:dk=None
            if 'go' in k:x=float(np.interp(t,*k['go']))-cx
            if run:
                tc,dx,dy=run[0];u=(f-(tc-.13))/.30;v=u*u*(3-2*u)
                if t0<tc-.12:x,y=dx*v*2000,dy*v*1500
                else:x,y=dx*(v-1)*2000,dy*(v-1)*1500
            if dk is None:line(F,t,ws,(cx+x)*K,(cy+y)*K,size*K*(1+.02*(t-t0)),col,wid=wid and wid*K,op=o,pop=.18)
            else:   # white where it stands on something dark
                Q=F.copy();line(F,t,ws,cx*K,cy*K,size*K*(1+.02*(t-t0)),col,wid=wid*K,op=o,pop=.18);line(Q,t,ws,cx*K,cy*K,size*K*(1+.02*(t-t0)),W_,wid=wid*K,op=o,pop=.18);dk=cv2.resize(dk.astype(f32),(W,H),interpolation=1)[...,None];F[:]=F*(1-dk)+Q*dk
def fr(t):
    F=base(t);words(F,t,1);return F
exec(open('h7/trans.py').read())
exec(open('h7/end.py').read())
exec(open('h7/begin.py').read())
def frame(t):
    F=None
    for a,b,fn in TR:
        if a<=t<b:F=fn(t)
    if F is None:F=fr(t)
    if t>=54.83:
        z=1+.30*math.exp(-(t-54.83)*13);logo(F,1330,560,240*z*(1+.012*(t-54.83)),eo(54.81,54.91,t))
    elif t<54.60:logo(F,1770,1036,40,.8)
    return F
def logo(F,cx,cy,size,op):
    "no edge around it: black on the page, white where it meets black cloth"
    cx,cy,size=cx*K,cy*K,size*K;a,b,c=width('godrap',size,'r'),size*.17,width('tv',size,'r');x=cx-(a+b*2+c)/2;s=(slice(max(0,int(cy-size)),min(H,int(cy+size))),slice(max(0,int(x-30)),min(W,int(x+a+b*2+c+30))))
    q=F[s].mean(2);q=ss(.38,.52,cv2.blur(q,(41,41)))[...,None] if size<100 else 1.;M=np.zeros_like(F);put(M,'godrap',x+a/2,cy,size,A(1,1,1),'r');put(M,'tv',x+a+b*2+c/2,cy,size,A(1,1,1),'r');m=M[s]*op;F[s]=F[s]*(1-m)+m*(INK*q+W_*(1-q));put(F,'.',x+a+b,cy,size,R_,'r',op=op)
def post(F,t):
    F=F*(1-.10*(np.hypot((X_-1280)/1467,(Y_-720)/933)**2).clip(0,1.4)*.35)[...,None];k=ss(57.15,57.8,t);F=F*(1-k)
    return np.uint8(cn(F+((grain(int(t*24)%7)*(.003+.007*ss(.02,.10,F.mean(2))*(1-ss(.55,.9,F.mean(2))))))[...,None],0,1)*255+.5)
if __name__=='__main__':
    if sys.argv[1]=='s':
        for a in sys.argv[2:]:cv2.imwrite(f'h/st/{float(a):.2f}.jpg',cv2.resize(post(frame(float(a)),float(a)),(1280,720),interpolation=3),[1,93])
    else:
        import subprocess;a,b=int(sys.argv[2]),int(sys.argv[3]);p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','2560x1440','-r','24000/1001','-i','-','-c:v','libx264','-preset','faster','-crf','9','-pix_fmt','yuv444p',f'h7/r/x{a+100:04d}.mp4'],stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(post(frame(13.09+i/FPS),13.09+i/FPS).tobytes())
        p.stdin.close()
        if p.wait()==0:os.replace(f'h7/r/x{a+100:04d}.mp4',f'h7/r/r{a+100:04d}.mp4')
