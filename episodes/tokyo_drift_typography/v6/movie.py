"Every change is a way through something that is in the picture: a glass, an eye, a lamp, a wheel, a plate, a stone, a letter, a door"
import sys
_q=open('td5/movie.py').read();_q=_q[:_q.rindex("\nif __name__=='__main__'")];exec(_q)
T=lambda s:s/BE
# ---------------------------------------------------------------- the way through
def flat(f):
    "for pictures that do not know the camera"
    def g(t):
        z,x,y=C.z,C.x,C.y;look();F=f(t);C.z,C.x,C.y=z,x,y
        return F if z==1. and abs(x)+abs(y)<1e-6 else cv2.warpAffine(F.astype(f32),f32([[z,0,x],[0,z,y]]),(W,H),flags=1 if z>.8 else cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
    return g
def port(fo,fi,t,u,px,py,rx,ry,Zm,kind='',roll=0.):
    "u=0: outer picture; u=1: we are through, only the inner one is left"
    z=math.exp(math.log(Zm)*u);cx,cy=mix(px,960,u),mix(py,540,u);d=np.hypot((gx_-cx)/(rx*z),(gy_-cy)/(ry*z))/(1+max(0.,math.hypot(960/(rx*Zm),540/(ry*Zm))/.74-1)*ss(.45,1,u));k=np.clip((1-d)*5,0,1);k=k*k*(3-2*k);k=k*(ss(.06,.42,u) if kind in('lamp','red') else ss(.05,.38,u));F=I=0
    if k.min()<.998:look(z,px,py,cx,cy);F=fo(t)
    if k.max()>.002:look(z/Zm,960,540,cx,cy);I=fi(t)
    look();k=k[...,None];F=F*(1-k)+I*k
    if kind=='red':g=np.exp(-((d-1)/.12)**2)*(1-ss(.85,1,u))*.9*ss(0,.12,u);F=F*(1-g[...,None])+g[...,None]*RED*1.15
    elif kind=='lamp':g=np.exp(-np.clip(d-.25,0,None)**2*1.1)*(1-ss(.30,.85,u))*ss(0,.14,u)+np.exp(-((d-1)/.16)**2)*.7*(1-ss(.75,1,u))*ss(0,.14,u);F=F+g[...,None]*1.05
    elif kind=='rim':g=np.exp(-((d-1)/.05)**2)*(1-ss(.8,1,u))*ss(.05,.3,u)*.55;F=F+g[...,None]
    if roll:
        a=roll*math.sin(math.pi*u)**2;c,n=math.cos(a),math.sin(a);q=1+.10*abs(a);F=cv2.warpAffine(np.asarray(F,f32),f32([[c*q,-n*q,960-q*(c*960-n*540)],[n*q,c*q,540-q*(n*960+c*540)]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    return F
PR=[0.,960.,540.]
def _r(Zm,t,a,b,x,y,u):q=cl((t-a)/(b-a));PR[:]=[math.log(Zm)*(.62+2.28*q*(1-q))/(b-a),mix(x,960,u),mix(y,540,u)]
def soft(F,m):
    'the steps between the exposures of one frame melt into each other'
    if PR[0]:
        for h in(.5,.25):z=math.exp(PR[0]*.55/FPS/m*h);F=(F+cv2.warpAffine(F,f32([[z,0,PR[1]*(1-z)],[0,z,PR[2]*(1-z)]]),(W,H),borderMode=cv2.BORDER_REPLICATE))*.5
    PR[0]=0.;return F
_e=lambda q:.62*q+.38*q*q*(3-2*q)
def into(p,rx,ry,Zm,kind='',roll=0.):
    "p(t): where the hole is in the picture that goes"
    def k(fa,fb,t,a,b):
        u=_e(cl((t-a)/(b-a)));x,y=p(t);_r(Zm,t,a,b,x,y,u);return port(fa,fb,t,u,x,y,rx,ry,Zm,kind,roll)
    k.port=1;return k
def outof(p,rx,ry,Zm,kind='',roll=0.):
    "the picture that goes was inside the next one all along"
    def k(fa,fb,t,a,b):
        u=1-_e(cl((t-a)/(b-a)));x,y=p(t);_r(Zm,t,a,b,x,y,u);return port(fb,fa,t,u,x,y,rx,ry,Zm,kind,roll)
    k.port=1;return k
SH_={}
def at(n,U,V,front=False):
    "a point of a photograph on the screen; U,V from 0 to 1"
    def p(t):
        k,t0,z0,z1,cx,cy,sh,par=SH_[n];x=pic(k);h,w=x.shape[:2];q=t-t0;b=max(W/w,H/h);z=max(1.012,z0+z1*q+.022*bt(t,7.));s=b*z;u=min(max(cx*w,W/2/s),w-W/2/s);v=min(max(cy*h,H/2/s),h-H/2/s);o=hand(t,sh)
        if front:X=fgp(k)[1];g=s*(1.004+par*max(0,q));return 960+o[0]+(X-u)*s+(U*w-X)*g,540+o[1]+(h-v)*s+(V*h-h)*g
        return 960+o[0]+(U*w-u)*s,540+o[1]+(V*h-v)*s
    return p
def shot(n,t,txt=None):
    k,t0,z0,z1,cx,cy,sh,par=SH_[n]
    return pf(k,t,t0,z0,z1,cx,cy,sh=sh,txt=txt,par=par) if par is not None else pho(k,t,t0,z0,z1,cx,cy,sh=sh)[0]
tab=lambda *P:lambda t:(float(np.interp(t,[p[0] for p in P],[p[1] for p in P])),float(np.interp(t,[p[0] for p in P],[p[2] for p in P])))
# ---------------------------------------------------------------- the pictures
SH_.update(hul=('hul',0.,1.03,.11,.5,.365,.5,.03),poi=('poi',7.0,1.03,.06,.5,.46,.35,.05),neo=('neo',23.6,1.03,.12,.47,.62,.5,None),gun=('gun',27.1,1.05,.13,.5,.47,1.2,.05),han=('han',29.1,1.03,.06,.5,.40,.35,None),
 kan=('kan',35.6,1.02,.08,.5,.47,.35,.05),dr=('dr',36.2,1.02,.10,.547,.47,1.6,None),r34=('r34',43.3,1.05,.07,.5,.52,1.,None),smi=('smi',44.6,1.03,.07,.5,.33,.35,.05),fin=('fin',46.0,1.02,.08,.5,.45,1.1,.05),duo=('duo',50.3,1.03,.07,.5,.44,.35,None))
def m0(t):
    def tx(F):
        shade_top(F,.75,520);gl(F,'*',262,185,440,t,.0,9,-420,a=-.04,col=RED,side=WHT*.95);gl(F,'*',1430,185,560,t,.40,9,520,a=.04,col=RED,side=WHT*.95)
    return shot('hul',t,tx)
def m1(t):
    F=dk(t,((.60,1826),(2.50,1853)),((1826,1250),(1836,1190),(1842,1000),(1853,960)));shade_top(F,.6);nline(F,[('*',1.40),('*',1.72)],430,140,560,t,9);return F
_h=_q[_q.rindex('\ndef h1(t):')+1:];_h=_h[:_h.index('\ndef s5')]
i_=_h.index("    gl(F,'*'");j_=_h.index("    foto(F,'por'")
_h=_h[:i_]+"    jp(F,'*',290,250,400,t,.42,9,BLK,RED);jp(F,'*',1640,250,470,t,.90,9,RED,BLK)\n"+_h[j_:]
_h=_h[:_h.rindex("    line(F,")]+"    line(F,[('*',.10),('*',.35),('*',.65)],290,480,390,t,9);line(F,[('*',1.04),('*',1.40)],1660,480,330,t,9);return F\n"
exec(_h.replace('def h1','def h1p'))
P0=2.20
def m2(t):return h1p(max(0.,t-P0))
def eye(t):q=max(0.,t-P0);e=math.exp(-5.4*q*q/(q+.13));z=.40*(1+2.35*e)*(1+.022*q)*(1+.016*bt(q,6.));return 960+(932-1126)*z,540-118*(1-e)+(1221-1220)*z
lampP=lambda t:hkp(max(0.,t-P0))[:2]
def v21(t):return pf('lift',t,36.7,1.03,.09,.5,.40,txt=lambda F:me(F,'*',t,36.86,968,215,720,WHT,BLK),par=.004)
def m9(t):
    x=pic('akh');h,w=x.shape[:2];s,v=akg(t);F=lay_full(x,s,w/2,v,hand(t,.4));shade_top(F,.35);jp(F,'*',960,190,760,t,22.71,23.12,RED,WHT*.95);jp(F,'*',960,190,560,t,23.20,99,WHT,BLK);return F
def akg(t):e=ss(22.15,22.95,t);h,w=pic('akh').shape[:2];return W/w*(1.03+.03*bt(t))*(1.12-.10*e)*(1+.05*max(0,t-22.9)),mix(.40,.738,e)*h
def akl(t):s,v=akg(t);h,w=pic('akh').shape[:2];o=hand(t,.4);return 960+o[0]+(.4175-.5)*w*s,540+o[1]+(.7150*h-v)*s
def m10(t):
    F=shot('neo',t);g=bt(t,6.);F+=(np.exp(-(np.hypot((wx()-960)/900,(wy()-820)/300))**2)*.28*g)[...,None]*A([.1,.05,1.],f32);shade_top(F,.92,520);jp(F,'*',1540,190,470,t,24.02,99,WHT,BLK);return F
def evw(t):
    h=hop(t);q=(t-KN(56))/BE;an=.055*math.sin(2*math.pi*(q%1.)) if q>0 else 0.;c,n=math.cos(an)*.8,math.sin(an)*.8;u,v=1211-1164,841-705;return 960+c*u-n*v,708-h+n*u+c*v
def setsun(fa,fb,t,a,b):
    "the red field draws in and becomes the sun behind the car"
    u=cl((t-a)/(b-a));u=u*u*(3-2*u);u0=u;u=cl(u/.80);R=mix(1240,380*(1+.04*bt(t)),u);B=fb(t)
    if R>1130:return fa(t)
    look();x,y=960,mix(540,620,u);A_=fa(t);m=disc(x,y,R,3)[...,None];g=np.clip((wy()-(y-R))/(2*R),0,1);S_=A_*(1-u)+u*(1.10-.25*g)[...,None]*RED*1.08;S_=S_*m+room()*(1-m);k=ss(.80,1,u0);return S_*(1-k)+B*k
def m12(t):
    F=shot('gun',t,lambda F:jp(F,'*',330,230,470,t,27.56,99,RED,WHT*.95));return F
def m14(t):
    F=shot('han',t);shade_bot(F,.75,400);nline(F,[('*',29.10),('*',29.25),('*',29.37),('*',29.57),('*',29.80)],960,930,980,t,99);return F
_p=_q[_q.index('def p2(t):'):];_p=_p[:_p.index('\ndef p3')];exec(_p.replace('def p2','def m15').replace('F=full(BLK)','F=m14(t)*(1-.45*ss(30.9,31.3,t))'))
def gemp(t):a=.30*math.sin((t-31.4)*3.3+2.6)*math.exp(-.12*(t-31.5));e=eo(31.60,32.15,t);r=560+62;return 760+r*math.sin(a),-700*(1-e)+r*math.cos(a)+8
def m17(t):
    e=ss(33.4,34.5,t)
    def tx(F):notes(F,t,33.35,0,15,True);notes(F,t,33.8,40,47,False);notes(F,t,34.5,20,35,True)
    F=pf('sup',t,33.4,mix(1.22,1.02,e)+.07*max(0,t-34.4),0,.5,mix(.70,.365,e),txt=tx,par=.02);shade_bot(F,.6,360);nline(F,[('*',33.85),('*',34.23),('*',34.41)],370,920,560,t,34.66)
    nline(F,[('*',34.76),('*',35.02)],400,930,680,t,99);red(F,'*',1250,890,920,t,34.55,99,side=WHT,depth=17);return F
def hate(F,t):
    if not QW[0]:write(F,'*',960,905,900,t,35.90,36.30,col=WHT,side=BLK,depth=14)
    return F
def m19(t):return shot('kan',t) if C.z!=1. or QW[0] else hate(shot('kan',t),t)
def over(k):
    def q(fa,fb,t,a,b):F=np.asarray(k(fa,fb,t,a,b),f32).copy();PR[0]*=.35;look();return hate(F,t)
    q.port=1;return q
def m20(t):
    F=shot('dr',t);l=F.mean(2,keepdims=True);F=l*A([.16,.10,1.15],f32)+np.clip(l-.55,0,1)*1.2;me(F,'*',t,36.40,960,880,1000,WHT,BLK);return F
def lift_(fa,fb,t,a,b):
    "the doors of the lift open, and the two of them go with the doors"
    u=cl((t-a)/(b-a));u=u*u*(3-2*u);A_=fa(t);x=int(966*1);d=int(1000*u);look(1.30-.30*u,960,540,960,540);B=fb(t);look();F=B*(.35+.65*u)
    if x-d>0:F[:,:x-d]=A_[:,d:x]
    if x+d<W:F[:,x+d:]=A_[:,x:W-d]
    for c in(x-d,x+d):F*=(1-.65*np.exp(-np.abs(gx_-c)/26)*(1-u))[...,None]
    return F
v19,v20=m19,m20
_v=open('td2/movie.py').read();_v=_v[_v.index('def v23(t):'):];_v=_v[:_v.index('\ndef ',5)]
exec(_v.replace("        if e>=1:continue\n","        if e>=1 or j==3:continue\n").replace("    b=1+.03*bt(t);F=cv2","    e=ss(37.62,37.98,t);I=once('q3',lambda:quiet(v22,37.7));I=I*e+v22(min(t,37.7))*(1-e) if e<1 else I;z=mix(1,.5-6/W,e);k=cv2.resize(I,(int(W*z),int(H*z)),interpolation=3);F[H-k.shape[0]:,W-k.shape[1]:]=k\n    b=1+.03*bt(t);F=cv2",1))
nn2=n2
_n=_q[_q.index('def n3(t):'):];_n=_n[:_n.index('return F')+8];exec(_n.replace('def n3','def m23'))
def r34p(U,V):
    def p(t):
        q=max(0,t-43.94);a=list(SH_['r34']);a[6]=1.+2.6*math.exp(-1.6*(q%(2*BE)))*(t>43.94);SH_['r34_']=tuple(a);return at('r34_',U,V)(t)
    return p
def m24(t):F=shot('smi',t);shade_bot(F,.6,360);nline(F,[('*',44.92),('*',45.16)],960,950,680,t,99);return F
def m25(t):F=shot('fin',t);shade_bot(F,.55,330);write(F,'*',960,930,1150,t,46.30,99,col=RED,side=WHT,depth=15);return F
def m26(t):F=dk(t,((47.0,5545),(49.4,5592)),((5542,960),(5580,1080)));F*=.9;jp(F,'*',1660,200,400,t,47.72,99,RED,WHT);return F
def m27(t):
    F=ck(t,49.0,1240,1262,[(1240,960)],1.05,.60,sh=3.2);k=.3+.8*bt(t,5.);F+=(np.exp(-(np.hypot(wx()-960,wy()-540)/700)**2)*.12*k)[...,None]*A([.1,.05,1.],f32);return F
def m28(t):return shot('duo',t)
def m29(t):
    F=dk(t,((51.7,264),(52.5,284),(53.3,304),(54.0,319)),((264,900),(279,825),(290,800),(300,960),(311,1120)));shade_top(F,.5);jp(F,'*',960,180,820,t,52.44,99,RED,WHT*.95);return F
def lanein(fa,fb,t,a,b):
    A_,B=fa(t),fb(t);F=A_.copy()
    for j in range(3):
        e=1-eo(a+.07*j,b-.07*(2-j),t);x=int(e*W);y=j*360
        if x>=W:continue
        if j%2:F[y:y+360,x:]=B[y:y+360,:W-x]
        else:F[y:y+360,:W-x]=B[y:y+360,x:]
    return F
OPEN=[(0,m0,None,0,0),(T(.96),m1,into(at('hul',.4325,.366,True),43,24,34,'',-.10),.34,.36),(T(2.38),m2,outof(eye,31,31,30,'rim',.16),.34,.36),(T(3.78),s2,into(lampP,33,28,26,'lamp'),.32,.32),(9.8,lambda t:s2x(t) if t<5.16 else s3(t),None,0,0),(14.8,lambda t:s3(t) if t<7.0 else s5(t),None,0,0),
 (17,g2,outof(tab((7.6,985,254),(7.95,985,254),(8.15,945,205),(8.35,985,270),(8.6,985,330)),190,105,6.5),.30,.34),(T(8.98),g3,into(tab((8.6,975,810),(8.75,968,850),(8.95,964,884),(9.15,998,926),(9.4,1005,960)),62,34,14,'lamp'),.26,.32)]
MID=[(43,g5,outof(tab((19.9,1130,435),(20.15,1104,435),(20.35,1023,427),(20.6,964,435)),56,56,17,'lamp'),.32,.34),(T(22.24),m9,into(tab((21.9,2250,440),(22.15,1653,478),(22.45,960,584),(22.6,900,600)),70,74,13,'rim',.30),.30,.30),(50,m10,into(akl,36,40,24,'red'),.32,.32),(52,v9,into(at('neo',.587,.667),58,82,13,'rim',-.30),.30,.32),
 (54,v10,'sun',.34,.16),(55.6,v11,setsun,.24,.22),(T(27.36),m12,into(evw,74,100,9.5,'rim',.35),.30,.30),(T(28.36),g6,into(at('gun',.333,.443),30,34,26,'lamp'),.26,.30),(T(29.36),m14,'smk',.30,.30),(T(30.86),flat(m15),None,0,0),(T(31.70),flat(v16),into(lambda t:PC,38,42,13,'red'),.26,.30),(T(33.54),m17,into(gemp,60,46,15,'rim',.12),.32,.34),
 (T(35.86),m19,over(outof(at('kan',.571,.425,True),26,26,32,'rim',-.14)),.28,.28),(T(36.40),m20,over(into(at('kan',.364,.479,True),26,24,34)),.16,.16),(T(36.86),v21,into(at('dr',.632,.54),60,76,12,'rim',.30),.16,.16),(T(37.32),v22,lift_,.14,.20),(T(37.62),v23,None,0,0),(81.2,v24,None,0,0),(84,n1,None,0,0),(88,n2,'smk',.24,.24),
 (92,m23,into(tab((43.1,1014,796),(43.2,1012,800),(43.36,1008,806),(43.5,958,808),(43.7,930,810)),44,26,26,'lamp'),.30,.32),(T(44.90),m24,into(r34p(.842,.617),96,130,8,'rim',.35),.32,.30),(T(46.22),m25,into(at('smi',.267,.3115),32,38,27,'lamp'),.28,.28),(T(47.28),m26,into(at('fin',.50,.27),120,80,7.2),.28,.32),(104,m27,into(tab((48.7,1370,816),(49.1,1610,816),(49.4,1800,816)),44,40,20,'lamp'),.32,.34),
 (T(50.56),m28,into(tab((50.0,1332,690),(51,1332,690)),120,120,8,'rim',.35),.32,.34),(T(51.98),m29,into(at('duo',.667,.81),48,70,17,'rim',-.35),.34,.34),(T(53.70),n11,lanein,.24,.24)]
PC=(1602.,827.)
S=OPEN+[s for s in S if 19<s[0]<=40]+MID+[s for s in S if s[0]>118]
S=[s for i,s in enumerate(S)]
_f=_f.replace("d=-1 if k.endswith('-')","d=0\n        if callable(k):return k(*p)\n        d=-1 if k.endswith('-')")
_f=_f.replace("p=(g,f,t,T0-a,T0+b);d=0","p=(g,f,t,T0-a,T0+b)")
i_=_f.index('    for a,b,k in(')
_f=_f[:i_]+"    for a,b,k in BL:"+_f[_f.index('\n        if a<=t<b:m=k'):]
BL=[(n*BE-a,n*BE+b,8 if hasattr(k,'port') else 5) for n,f,k,a,b in S if callable(k)]+[(0,.10,4),(.40,.60,5),(2.9,3.4,8),(4.84,5.18,4),(6.08,6.5,4),(7.08,7.54,6),(16.9,18.5,3),(18.5,19.3,8),(38.4,38.7,5),(39.2,39.64,3),(26.6,27.0,3),(43.9,44.5,3),(52.3,52.7,3),(53.94,55.2,3),(56.09,56.69,6),(57.57,59.1,7)]
assert _f.count('for j in range(m))/m;')==1;_f=_f.replace('for j in range(m))/m;','for j in range(m))/m;F=soft(np.asarray(F,f32),m);')
exec(_f)
if __name__=='__main__':
    if _a[1]=='s':
        for a in map(float,_a[2:]):cv2.imwrite(f'td6/st/{a:06.3f}.jpg',frame(int(round(a*FPS))),[1,92])
    else:
        a,b=int(_a[2]),min(N,int(_a[3]));p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -crf 13 -pix_fmt yuv420p td6/r/x{a:04d}.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(a,b):p.stdin.write(frame(n).tobytes())
        p.stdin.close();p.wait();os.rename(f'td6/r/x{a:04d}.mp4',f'td6/r/r{a:04d}.mp4')
