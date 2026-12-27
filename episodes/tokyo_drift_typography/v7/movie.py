"The pictures change only where the big drum falls; every way of changing is used once; the whole rap can be read"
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
    if k.max()>.002:look(z/Zm*max(1.,rx*Zm/960,ry*Zm/540)**(1-u),960,540,cx,cy);I=fi(t)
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
SH_.update(hul=('hul',0.,1.03,.11,.5,.365,.5,.03),poi=('***',7.0,1.03,.06,.5,.46,.35,.05),neo=('***',23.6,1.03,.12,.47,.62,.5,None),gun=('***',27.1,1.05,.13,.5,.47,1.2,.05),han=('***',29.1,1.03,.06,.5,.40,.35,None),
 kan=('***',35.6,1.02,.08,.5,.47,.35,.05),dr=('**',36.2,1.02,.10,.547,.47,1.6,None),r34=('***',43.3,1.05,.07,.5,.52,1.,None),smi=('***',44.6,1.03,.07,.5,.33,.35,.05),fin=('***',46.0,1.02,.08,.5,.45,1.1,.05),duo=('***',50.3,1.03,.07,.5,.44,.35,None))
def m0(t):
    def tx(F):
        shade_top(F,.75,520);gl(F,'*****',262,185,440,t,.0,9,-420,a=-.04,col=RED,side=WHT*.95);gl(F,'*****',1430,185,560,t,.40,9,520,a=.04,col=RED,side=WHT*.95)
    return shot('hul',t,tx)
def m1(t):
    F=dk(t,((.60,1826),(2.50,1853)),((1826,1250),(1836,1190),(1842,1000),(1853,960)));shade_top(F,.6);nline(F,[('*',1.40),('******',1.72)],430,140,560,t,9);return F
_h=_q[_q.rindex('\ndef h1(t):')+1:];_h=_h[:_h.index('\ndef s5')]
i_=_h.index("    gl(F,'*****'");j_=_h.index("    foto(F,'por'")
_h=_h[:i_]+"    jp(F,'**',290,250,400,t,.42,9,BLK,RED);jp(F,'****',1640,250,470,t,.90,9,RED,BLK)\n"+_h[j_:]
_h=_h[:_h.rindex("    line(F,")]+"    line(F,[('**',.10),('***',.35),('****',.65)],290,480,390,t,9);line(F,[('***',1.04),('****',1.40)],1660,480,330,t,9);return F\n"
exec(_h.replace('def h1','def h1p'))
P0=2.20
def m2(t):return h1p(max(0.,t-P0))
def eye(t):q=max(0.,t-P0);e=math.exp(-5.4*q*q/(q+.13));z=.40*(1+2.35*e)*(1+.022*q)*(1+.016*bt(q,6.));return 960+(932-1126)*z,540-118*(1-e)+(1221-1220)*z
lampP=lambda t:hkp(max(0.,t-P0))[:2]
def v21(t):return pf('lift',t,36.7,1.03,.09,.5,.40,txt=lambda F:me(F,'**** **',t,36.86,968,215,720,WHT,BLK),par=.004)
def m9(t):
    x=pic('akh');h,w=x.shape[:2];s,v=akg(t);F=lay_full(x,s,w/2,v,hand(t,.4));shade_top(F,.35);jp(F,'***',960,190,760,t,22.71,23.12,RED,WHT*.95);jp(F,'**',960,190,560,t,23.20,99,WHT,BLK);return F
def akg(t):e=ss(22.15,22.95,t);h,w=pic('akh').shape[:2];return W/w*(1.03+.03*bt(t))*(1.12-.10*e)*(1+.05*max(0,t-22.9)),mix(.40,.738,e)*h
def akl(t):s,v=akg(t);h,w=pic('akh').shape[:2];o=hand(t,.4);return 960+o[0]+(.4175-.5)*w*s,540+o[1]+(.7150*h-v)*s
def m10(t):
    F=shot('neo',t);g=bt(t,6.);F+=(np.exp(-(np.hypot((wx()-960)/900,(wy()-820)/300))**2)*.28*g)[...,None]*A([.1,.05,1.],f32);shade_top(F,.92,520);jp(F,'**',1540,190,470,t,24.02,99,WHT,BLK);return F
def evw(t):
    h=hop(t);q=(t-KN(56))/BE;an=.055*math.sin(2*math.pi*(q%1.)) if q>0 else 0.;c,n=math.cos(an)*.8,math.sin(an)*.8;u,v=1211-1164,841-705;return 960+c*u-n*v,708-h+n*u+c*v
def setsun(fa,fb,t,a,b):
    "the red field draws in and becomes the sun behind the car"
    u=cl((t-a)/(b-a));u=u*u*(3-2*u);u0=u;u=cl(u/.80);R=mix(1240,380*(1+.04*bt(t)),u);B=fb(t)
    if R>1130:return fa(t)
    look();x,y=960,mix(540,620,u);A_=fa(t);m=disc(x,y,R,3)[...,None];g=np.clip((wy()-(y-R))/(2*R),0,1);S_=A_*(1-u)+u*(1.10-.25*g)[...,None]*RED*1.08;S_=S_*m+room()*(1-m);k=ss(.80,1,u0);return S_*(1-k)+B*k
def m12(t):
    F=shot('gun',t,lambda F:jp(F,'**',330,230,470,t,27.56,99,RED,WHT*.95));return F
def m14(t):
    F=shot('han',t);shade_bot(F,.75,400);nline(F,[('**',29.10),('***',29.25),('*****',29.37),('**',29.57),('**',29.80)],960,930,980,t,99);return F
_p=_q[_q.index('def p2(t):'):];_p=_p[:_p.index('\ndef p3')];exec(_p.replace('def p2','def m15').replace('F=full(BLK)','F=m14(t)*(1-.45*ss(30.9,31.3,t))'))
def gemp(t):a=.30*math.sin((t-31.4)*3.3+2.6)*math.exp(-.12*(t-31.5));e=eo(31.60,32.15,t);r=560+62;return 760+r*math.sin(a),-700*(1-e)+r*math.cos(a)+8
def m17(t):
    e=ss(33.4,34.5,t)
    def tx(F):notes(F,t,33.35,0,15,True);notes(F,t,33.8,40,47,False);notes(F,t,34.5,20,35,True)
    F=pf('sup',t,33.4,mix(1.22,1.02,e)+.07*max(0,t-34.4),0,.5,mix(.70,.365,e),txt=tx,par=.02);shade_bot(F,.6,360);nline(F,[('***',33.85),('****',34.23),('**',34.41)],370,920,560,t,34.66)
    nline(F,[('**',34.76),('**********',35.02)],400,930,680,t,99);red(F,'*****',1250,890,920,t,34.55,99,side=WHT,depth=17);return F
def hate(F,t):
    if not QW[0]:write(F,'**** **',960,905,900,t,35.90,36.30,col=WHT,side=BLK,depth=14)
    return F
def m19(t):return shot('kan',t) if C.z!=1. or QW[0] else hate(shot('kan',t),t)
def over(k):
    def q(fa,fb,t,a,b):F=np.asarray(k(fa,fb,t,a,b),f32).copy();PR[0]*=.35;look();return hate(F,t)
    q.port=1;return q
def m20(t):
    F=shot('dr',t);l=F.mean(2,keepdims=True);F=l*A([.16,.10,1.15],f32)+np.clip(l-.55,0,1)*1.2;me(F,'*** **',t,36.40,960,880,1000,WHT,BLK);return F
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
def m24(t):F=shot('smi',t);shade_bot(F,.6,360);nline(F,[('*****',44.92),('***',45.16)],960,950,680,t,99);return F
def m25(t):F=shot('fin',t);shade_bot(F,.55,330);write(F,'********',960,930,1150,t,46.30,99,col=RED,side=WHT,depth=15);return F
def m26(t):F=dk(t,((47.0,5545),(49.4,5592)),((5542,960),(5580,1080)));F*=.9;jp(F,'**',1660,200,400,t,47.72,99,RED,WHT);return F
def m27(t):
    F=ck(t,49.0,1240,1262,[(1240,960)],1.05,.60,sh=3.2);k=.3+.8*bt(t,5.);F+=(np.exp(-(np.hypot(wx()-960,wy()-540)/700)**2)*.12*k)[...,None]*A([.1,.05,1.],f32);return F
def m28(t):return shot('duo',t)
def m29(t):
    F=dk(t,((51.7,264),(52.5,284),(53.3,304),(54.0,319)),((264,900),(279,825),(290,800),(300,960),(311,1120)));shade_top(F,.5);jp(F,'****',960,180,820,t,52.44,99,RED,WHT*.95);return F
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

import json
# ---------------------------------------------------------------- the beat as it is played, not as it is counted
KICK=[k for k,v in json.load(open('td7/kick.json')) if v>=.6 or k>57];e11.BT=A(KICK)
SH_.update(hul=('hul',0.,1.03,.035,.5,.365,.35,.012),han=('***',28.2,1.03,.030,.5,.40,.3,None),kan=('***',35.6,1.02,.045,.5,.47,.3,.012),r34=('***',43.2,1.04,.045,.5,.52,1.,None),fin=('***',45.2,1.02,.045,.5,.45,.6,.02),drf=('***',24.0,1.012,.030,.5,.578,.4,.006))
@lru_cache(None)
def jm(txt,size=190):
    f=ImageFont.truetype(CJ,size);b=f.getbbox(txt,stroke_width=5);w,h=int(f.getlength(txt))+40,size+70;im=Image.new('L',(w,h));ImageDraw.Draw(im).text((20,20),txt,font=f,fill=255,stroke_width=5,stroke_fill=255);return A(im).astype(f32)/255
@lru_cache(None)
def jb(txt):m=jm(txt);m=cv2.copyMakeBorder(m,40,40,40,40,cv2.BORDER_CONSTANT);return np.clip(G(m,16)*1.9,0,1)
def jl(F,parts,cx,cy,sz,t,t1):
    "a line of the rap: every word comes when it is said; (word, time, red or not)"
    if t<parts[0][1]-.05 or t>t1+.15:return
    k=sz/190.;L=[jm(p[0]).shape[1]-40 for p in parts];x=cx-sum(L)*k/2;o1=1-ss(t1,t1+.15,t)
    for (p,l) in zip(parts,L):
        q=t-p[1]+.04
        if q>0:
            m=jm(p[0]);h,w=m.shape;o=cl(q/.07)*o1;s=k*(1+.22*math.exp(-q*15));X,Y=x+l*k/2,cy+10*math.exp(-q*14);b=jb(p[0]);stamp(F,b,mat(X,Y,s,s,0,b.shape[1],b.shape[0]),BLK,o*.92)
            if len(p)>2:
                for j in range(4,0,-1):stamp(F,m,mat(X+1.2*j,Y+2*j,s,s,0,w,h),WHT*.95,o)
            stamp(F,m,mat(X,Y,s,s,0,w,h),RED if len(p)>2 else WHT*1.03,o)
        x+=l*k
# ---------------------------------------------------------------- ways of changing
def gauge(P):
    P=A(P,float);E=[]
    for i in range(len(P)):
        a,b=P[i],P[(i+1)%len(P)];n=A([b[1]-a[1],a[0]-b[0]]);c=n@a;E.append(n/c)
    return lambda X,Y:np.max([e[0]*X+e[1]*Y for e in E],0)
GEM=gauge([(-1,-.30),(-.55,-.80),(.55,-.80),(1,-.30),(0,1.)]);WIN=gauge([(-1,-.86),(.96,-1),(.90,.62),(.55,1),(-.86,1)])
def through(p,rx,ry,Zm,shape,roll=0.):
    "into a stone or out of a window: the hole has the form of the thing"
    def k(fa,fb,t,a,b):
        u=_e(cl((t-a)/(b-a)));x,y=p(t);_r(Zm,t,a,b,x,y,u);z=math.exp(math.log(Zm)*u);cx,cy=mix(x,960,u),mix(y,540,u);g=max(shape(X/(rx*Zm),Y/(ry*Zm)) for X in(-960,960) for Y in(-540,540))
        d=shape((gx_-cx)/(rx*z),(gy_-cy)/(ry*z))/(1+max(0.,g/.90-1)*ss(.45,1,u));m=np.clip((1-d)*min(rx,ry)*z/5+.5,0,1)*ss(.04,.34,u);F=I=0
        if m.min()<.998:look(z,x,y,cx,cy);F=fa(t)
        if m.max()>.002:look(z/Zm*(1.45*max(1.,rx*Zm/960,ry*Zm/540))**(1-u),960,540,cx,cy);I=fb(t)
        look();m=m[...,None];return F*(1-m)+I*m
    k.port=1;return k
def tored(fa,fb,t,a,b):
    "the camera leans into the red door until everything is red; the red is the sun of the next picture"
    u=cl((t-a)/(b-a));e=u*u*(3-2*u);x,y=tab((4.9,1180,640),(5.7,1060,700))(t);z=math.exp(1.9*e);look(z,x,y,mix(x,960,e),mix(y,540,e));F=fa(t);look();_r(6.6,t,a,b,x,y,u);k=ss(.45,.96,u);return F*(1-k)+k*RED*1.0
tored.port=1
def swap(fa,fb,t,a,b):
    "he stays, the place behind him changes; then he steps out of the picture"
    u=cl((t-a)/(b-a));F=fa(t)
    if u<=0:return F
    B=fb(t).copy();look();k=ss(0,.45,u)[()] if False else ss(0,.45,u);F=F*(1-k)+B*k;man(F,t,-1500*ei(.30,1.,u));return F
swap.port=18
def bloom(fa,fb,t,a,b):
    "the lamps come on, the light eats the picture, and out of the light looks the next car"
    u=cl((t-a)/(b-a));h=.62
    if u<h:q=u/h;F=fa(t);l=F.max(2,keepdims=True);return F*(1+3.2*q*q)+q**3*1.15+np.clip(l-.5,0,1)*q*2.2
    q=(u-h)/(1-h);F=fb(t);return F*(1+2.6*(1-q)**2)+(1-q)**2.4*1.15
def band(fa,fb,t,a,b):
    "a look through a slit, and the slit opens"
    u=cl((t-a)/(b-a));F=fa(t)*(1-.75*ss(0,.7,u));B=fb(t);h=mix(0,96,eo(0,.45,u))+1000*ei(.42,1,u);c=mix(500,540,u);y=np.abs(gy_-c);m=np.clip(h-y+.5,0,1)*np.clip((gx_-960+0*c)/1e9+1,0,1);w=eo(0,.40,u)*1000;m=m*np.clip((w-np.abs(gx_-960))/60,0,1) if u<.42 else m
    e=np.clip(3-np.abs(y-h),0,1)*(u<.98);return F*(1-m[...,None])+B*m[...,None]+(e*.9)[...,None]*(np.abs(gx_-960)<w)[...,None]
def slices(H_3,sl=.30,alt=(1,-1,1)):
    "one piece of the next picture for every stroke of the drum"
    def k(fa,fb,t,a,b):
        F=fa(t).copy();B=fb(t);look();X=gx_+sl*(gy_-540)
        for j,h in enumerate(H_3):
            e=1-ei(h-.13,h,t)
            if e>=1:continue
            d=int(alt[j]*e*1120);I=np.roll(B,-d,0) if d else B;w=int(3*cl((t-h+.13)/.13)**2*1120/.13*.022/12) if d else 0;I=cv2.blur(I.astype(f32),(1,w+1)) if w>2 else I;m=np.clip((X-(-400 if j==0 else 640*j))/2+.5,0,1)*np.clip(((2500 if j==2 else 640*(j+1))-X)/2+.5,0,1)
            if d>0:m=m*(gy_<1080-d)
            elif d<0:m=m*(gy_>=-d)
            m=m[...,None];F=F*(1-m)+I*m
            if j<2:ed=np.clip(3.2-np.abs(X-640*(j+1)),0,1)*(1-ss(H_3[2]-.02,H_3[2]+.12,t));F=F*(1-ed[...,None])+ed[...,None]*WHT*(1 if d==0 else 0)+F*ed[...,None]*(0 if d==0 else 1)
            q=t-h
            if 0<=q<.2:F=F+(m*.30*math.exp(-q*22))
        return F
    k.port=12;return k
def match(fa,fb,t,a,b):
    "the sun stays where it is; the world around it changes"
    k=ss(0,1,(t-a)/(b-a));return fa(t)*(1-k)+fb(t)*k
def sink(fa,fb,t,a,b):
    u=cl((t-a)/(b-a));A_=fa(t);return np.maximum(A_*(1-ss(0,.95,u)),fb(t)*ss(.05,.70,u))
def strips(H_3):
    def k(fa,fb,t,a,b):
        F=fa(t).copy();B=fb(t)
        for j,h in enumerate(H_3):
            e=1-ei(h-.15,h,t);x=int(e*W);y=j*360;w=int(3*cl((t-h+.15)/.15)**2*W/.15*.022/12) if e>0 else 0;P=cv2.blur(B[y:y+360].astype(f32),(w+1,1)) if w>2 else B[y:y+360]
            if x>=W:continue
            if j%2:F[y:y+360,x:]=P[:,:W-x]
            else:F[y:y+360,:W-x]=P[:,x:]
            if 0<=t-h<.2:F[y:y+360]+=.35*math.exp(-(t-h)*22)
        return F
    k.port=12;return k
def gate(fa,fb,t,a,b):
    "the garage door falls on the drum and goes up on the last of three strokes"
    F=fa(t) if t<39.2 else fb(t);y=1100*cl((t-38.46)/.48)**2.4 if t<39.34 else 1100*(1-ss(39.34,39.80,t));q=t-38.94
    if 0<q<.4:y-=34*abs(math.sin(q*15))*math.exp(-q*11)
    if y<=0:return F
    v=(gy_-y)%64;l=.055+.10*np.clip(1-np.abs(v-16)/16,0,1)+.03*np.clip(1-np.abs(v-46)/12,0,1);n=once('sh',lambda:fbm(H,W,55,128));B=(l*(.75+.5*n))[...,None]*A([1.,1.,1.02],f32)*np.ones((1,1,3),f32);e=np.exp(-np.clip(y-gy_,0,None)/7);B=B+e[...,None]*.18;look()
    C.y=y-1100;write(B,"***'* *** **",960,560,1500,t,38.0,99,col=RED,side=WHT*.9,depth=16);look();m=np.clip((y-gy_)/2+.5,0,1)[...,None];return F*(1-m)+B*m
gate.port=1
# ---------------------------------------------------------------- the pictures, long and slow
def b0(t):
    def tx(F):
        shade_top(F,.75,520);gl(F,'*****',262,185,440,t,.47,99,-420,a=-.04,col=RED,side=WHT*.95);gl(F,'*****',1430,185,560,t,.93,99,520,a=.04,col=RED,side=WHT*.95)
    F=shot('hul',t,tx);shade_bot(F,.80,380);nline(F,[('*',1.60),('******',1.80),('**',2.33),('***',2.55),('****',2.79)],820,960,900,t,99);return F
def b1(t):
    F=dk(t,((2.9,1826),(5.75,1853)),((1826,1250),(1836,1190),(1842,1000),(1853,960)),sh=.5);shade_bot(F,.8,420);shade_top(F,.5);nline(F,[('***',3.32),('****',3.52),('****',3.96),('**',4.20)],760,950,760,t,4.80);red(F,'*****',960,190,900,t,4.40,99,side=WHT*.95,depth=16);return F
def man(F,t,dx=0.):
    q=t-5.67;z=.41*(1+.018*q);foto(F,'por',z,1126,1220,960+dx,552+760*(1-eo(5.44,5.98,t)))
def b2(t):
    F=room();q=max(0,t-5.60);sun(F,960,450,mix(1320,402,eo(5.58,5.98,t))*(1+.035*bt(t)))
    red(F,'****',300,330,430,t,5.68,99,side=BLK,depth=14);line(F,[('**',5.95)],305,490,130,t,99);line(F,[('****',6.12),('***',6.40)],1625,235,320,t,99);blk(F,'****',1625,390,440,t,6.60,99,depth=14);line(F,[('**',6.88)],1630,550,130,t,99)
    man(F,t)
    for sd in(-1,1):smoke(F,(960+sd*470,1010),t,5.2,7.9,vx=sd*60,vy=-70,rate=13,size=400,life=1.5,op=.75*ss(5.6,6.0,t),gain=1.08,seed=20+sd)
    return F
def b3(t):
    F=dk(t,((7.0,1385),(7.9,1388),(9.2,1411)),((1385,935),(1392,900),(1410,880)));shade_top(F,.5);nline(F,[('***',7.90),('****',8.08),('**',8.32)],400,170,560,t,8.95);write(F,'**',1480,300,560,t,8.54,9.3,col=RED,side=WHT*.95,depth=15);return F
@lru_cache(3)
def cfl(i):
    a,b=(cv2.cvtColor(cv2.resize(cv2.imread(f'td/ni/{k:05d}.jpg'),(960,404),interpolation=3),cv2.COLOR_BGR2GRAY) for k in(i,i+1));D_=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);return [cv2.resize(cv2.GaussianBlur(D_.calc(p,q,None),(0,0),2.),(1920,808))*2 for p,q in((a,b),(b,a))]
_cy,_cx=np.mgrid[0:808,0:1920].astype(np.float32)
@lru_cache(4)
def ctw(i,k):
    k/=8.;g=lambda j:cv2.imread(f'td/ni/{j:05d}.jpg').astype(f32)/255
    if k==0:return g(i)
    f,h=cfl(i);return cv2.remap(g(i),_cx-f[...,0]*k,_cy-f[...,1]*k,1,borderMode=cv2.BORDER_REPLICATE)*(1-k)+cv2.remap(g(i+1),_cx-h[...,0]*(1-k),_cy-h[...,1]*(1-k),1,borderMode=cv2.BORDER_REPLICATE)*k
def b4(t):
    f=float(np.interp(t,(18.3,22.9),(908,968)));q=int(round(f*8));F=lay_full(ctw(q//8,q%8),1080/808*(1.10+.012*bt(t,5.)),960,396,hand(t,.5));shade_bot(F,.80,480);return F
def akg(t):e=ss(22.2,23.9,t);h,w=pic('akh').shape[:2];return W/w*(1.03+.02*bt(t))*(1.12-.10*e)*(1+.02*max(0,t-23.)),mix(.42,.738,e)*h
def b5(t):
    x=pic('akh');h,w=x.shape[:2];s,v=akg(t);F=lay_full(x,s,w/2,v,hand(t,.3));shade_bot(F,.85,480);return F
def b6(t):
    def tx(F):
        shade_top(F,.5);r=432*eo(25.24,25.70,t);r and sun(F,960,mix(560,620,ss(26.0,26.45,t)),mix(r,380,ss(26.0,26.45,t))*(1+.03*bt(t)))
        red(F,'*****',960,165,800,t,24.58,25.20,side=WHT*.95,depth=15);jp(F,'**',960,228,400,t,25.34,99,WHT,BLK)
    F=shot('drf',t,tx);write(F,'*******',960,950,760,t,25.62,26.10,col=RED,side=WHT*.95,depth=13);return F
def b7(t):
    return v11(t)
def b8(t):
    F=shot('han',t);shade_bot(F,.80,430);nline(F,[('**',29.10),('***',29.25),('*****',29.37),('**',29.57),('**',29.80)],960,935,980,t,30.75)
    for l,x,q in(('V',700,31.06),('I',950,31.22),('P',1190,31.40)):write(F,l,x,900,{'V':230,'I':96,'P':200}[l],t,q,99,col=RED,side=WHT*.95,depth=14)
    return F
def b10(t):
    e=ss(33.5,34.9,t)
    def tx(F):notes(F,t,33.6,0,15,True);notes(F,t,34.0,40,47,False);notes(F,t,34.6,20,35,True)
    F=pf('sup',t,33.4,mix(1.20,1.03,e)+.03*max(0,t-34.8),0,.5,mix(.66,.365,e),txt=tx,par=.01);shade_bot(F,.6,360);nline(F,[('***',33.98),('****',34.25),('**',34.37)],370,920,560,t,34.66);nline(F,[('**',34.74),('**********',34.97)],400,930,680,t,99);red(F,'*****',1250,890,920,t,34.50,99,side=WHT,depth=17);return F
def b11(t):
    F=shot('kan',t);q=min((t-h for h in(35.95,36.40,36.88,37.38) if t>=h),default=9);F=F*(1+.30*math.exp(-q*12));shade_bot(F,.55,420)
    for w,x,y,h,c in(('**** **',330,250,35.95,1),('*** **',1590,250,36.40,0),('**** **',340,800,36.88,0),('*** **',1590,800,37.38,1)):
        if not QW[0]:write(F,w,x,y,570,t,h,99,col=RED if c else WHT,side=WHT*.95 if c else BLK,depth=14)
    nline(F,[('***',37.70),('**',37.88),('***',37.96),('*****',38.10)],960,985,620,t,99);nline(F,[('*****',38.44),('***',38.64)],960,120,420,t,99);return F
def b12(t):
    F=dk(t,((39.2,2618),(41.3,2645),(43.6,2677)),((2618,980),(2636,1040),(2651,1020),(2664,1110),(2677,1150)),sh=.6);shade_top(F,.6)
    ln9_(F,[('*',39.52),("***'*",39.80),('****',40.12),('**',40.30)],400,150,680,t,41.35);red(F,'*******',1370,175,840,t,40.62,41.35,side=WHT*.9,depth=15);ln9_(F,[('*******',41.50),('**',41.92)],330,140,460,t);red(F,'************',1235,170,1180,t,42.26,99,side=WHT*.9,depth=15);return F
_n=_q[_q.index('def n3(t):'):];_n=_n[:_n.index('return F')+8];_n=_n.replace('def n3','def b13').replace("43.3,1.05,.07,.5,.52","43.2,1.04,.045,.5,.52").replace("('****',43.44),('***',43.72)","('****',43.30),('***',43.58)").replace("t,43.94,99","t,43.80,99").replace('43.94','43.80').replace('return F',"shade_bot(F,.7,360);ln9_(F,[('*****',44.74),('***',44.98)],960,960,560,t);return F");exec(_n)
def b14(t):
    F=shot('fin',t);shade_bot(F,.65,420);nline(F,[('******',45.30),('****',45.72),('**',45.90)],360,900,560,t,99);write(F,'********',1230,890,980,t,46.16,99,col=RED,side=WHT,depth=15);return F
def b15(t):F=dk(t,((46.7,5545),(51.2,5592)),((5542,960),(5580,1080)),sh=.5);F*=.9;jp(F,'**',1660,200,400,t,49.14,99,RED,WHT);return F
def b16(t):
    F=dk(t,((50.6,264),(52.0,284),(53.4,304),(54.6,319)),((264,900),(279,825),(290,800),(300,960),(311,1120)),sh=.6);shade_top(F,.5);jp(F,'****',960,180,820,t,52.91,99,RED,WHT*.95);return F
DRb=(54.06-23.66,54.44-23.66,54.79-23.66);exec(tx9_)
S0_=S
S=[(0,b0,None,0,0),(T(3.79),b1,into(at('hul',.4325,.366,True),43,24,34),1.10,.02),(T(5.60),b2,tored,.46,.0),(T(7.57),b3,swap,.36,.40),(19,g3,'zoom',.16,.20),(28,g4,'smk',.34,.30),(35.9,sk1,'smk',.36,.30),(40,b4,'nest2',.36,.34),
 (T(22.60),b5,'carw:rx',.34,.34),(T(24.54),b6,slices((23.83,24.21,24.54)),.86,.14),(T(26.45),b7,match,.22,.04),(T(28.33),b8,'fld2',.52,.12),(T(32.0),flat(v16),sink,.46,.30),(T(34.03),b10,through(gemp,74,74,13,GEM),.80,.04),(T(35.91),b11,band,.46,.06),(T(39.2),b12,gate,.74,.62),
 (T(43.44),b13,bloom,.42,.22),(T(45.34),b14,'whip',.34,.10),(T(47.25),b15,through(at('fin',.500,.275,True),150,150,8.2,WIN),.80,.04),(T(51.03),b16,'smk',.40,.24),(T(54.2),n11,strips((54.06,54.44,54.79)),.34,.80)]+[s for s in S0_ if s[0]>118]
BL=[(n*BE-a,n*BE+b,(lambda q:8 if q==1 else q)(getattr(k,'port',5))) for n,f,k,a,b in S if callable(k)]+[(.30,1.1,4),(5.58,6.0,6),(7.9,8.3,3),(16.9,18.5,3),(18.5,19.3,8),(26.45,27.0,3),(35.9,37.6,2),(43.75,44.6,3),(45.0,45.5,4),(54.0,55.3,3),(56.09,56.69,6),(57.57,59.1,7)]
_f=_f.replace("d=-1 if k.endswith('-')","d=0\n        if callable(k):return k(*p)\n        d=-1 if k.endswith('-')")
_f=_f.replace("p=(g,f,t,T0-a,T0+b);d=0","p=(g,f,t,T0-a,T0+b)")
i_=_f.index('    for a,b,k in(')
_f=_f[:i_]+"    for a,b,k in BL:"+_f[_f.index('\n        if a<=t<b:m=k'):]
assert _f.count('for j in range(m))/m;')==1;_f=_f.replace('for j in range(m))/m;','for j in range(m))/m;F=soft(np.asarray(F,f32),m);')
exec(_f.replace('b=1+.008*bt(t,9.)','b=1+(.020 if t>18.9 else .008)*bt(t,6.)'))
film0=film
def film(t):
    F=np.asarray(film0(t),f32).copy();look()
    jl(F,[('**',18.30),('***',18.68),('****',19.22,1),('**',19.82)],960,900,114,t,20.18)
    jl(F,[('*****',20.30),('**',21.16),('******',21.42,1)],960,900,114,t,22.20);jl(F,[('***',22.36,1),('****',23.00),('***',23.60),('***',23.98,1)],960,900,114,t,24.50)
    jl(F,[('**',27.12),('****',27.32),('**',27.70,1)],960,990,104,t,28.10)
    nline(F,[('**',4.92),('***',5.20)],960,930,300,t,5.58);nline(F,[('****',7.10),('***',7.30),('****',7.53)],960,975,520,t,7.84);return F
if __name__=='__main__':
    if _a[1]=='s':
        for a in map(float,_a[2:]):cv2.imwrite(f'td7/st/{a:06.3f}.jpg',frame(int(round(a*FPS))),[1,92])
    else:
        a,b=int(_a[2]),min(N,int(_a[3]));p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -crf 13 -pix_fmt yuv420p td7/r/x{a:04d}.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(a,b):p.stdin.write(frame(n).tobytes())
        p.stdin.close();p.wait();os.rename(f'td7/r/x{a:04d}.mp4',f'td7/r/r{a:04d}.mp4')
