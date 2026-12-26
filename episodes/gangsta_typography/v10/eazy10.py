"Eazy-E's verse and the ending. One circle again: loudspeaker, tunnel, street lamp, pool of light, record, buckle, coin, headlight, sun"
import sys,math,os,subprocess,numpy as np,cv2
import west10 as Wt
from west10 import *
from west10 import M9,say,paste,palms,disc,noise,WHT,RED,CC,MM,Z,UPV,UPR,ZN,FAR,MIDP,ground,tyre
once,ss,cl,mix,G,quad,Tex,put,bt,gx_,gy_,Clip_,rgba,wd=[getattr(M9,k) for k in'once ss cl mix G quad Tex put bt gx_ gy_ Clip_ rgba wd'.split()]
W,H=1920,1080;f32=np.float32;A=np.asarray;GRN=A([.30,.95,.35],f32);r0=np.random.default_rng(5)
def spring(t,t0,f=3.2,d=6.):q=t-t0;return 0. if q<=0 else 1-math.exp(-d*q)*math.cos(2*math.pi*f*q)
def cuts():return np.load('v10/cut.npz')
def who(k):
    "real photos, cut out, only faded towards the bottom"
    if k=='ezb':x=cuts()['ezb'].astype(f32);x=x[110:1150,215:910]
    elif k=='ezs':x=cuts()['ezs'].astype(f32);x=x[110:1230,90:925];x=x*np.clip((x.shape[1]-1-np.arange(x.shape[1]))/90,0,1)[None,:,None].astype(f32)
    h=x.shape[0];y=np.arange(h)/h;x=x*(np.clip((1-y)/.22,0,1)**1.2)[:,None,None].astype(f32);l=x[...,:3].mean(2);g=x*0;g[...,:3]=(l*1.5+.12*x[...,3])[...,None]*A([.06,.04,1.],f32);return x,g
def man(F,k,cx,by,h,t,gl=1.,op=1.,ang=0.,t0=None,echo=None,glow=.5):
    "t0: moment he takes this pose; echo: the pose before, leaving in red"
    x,g=once(('who',k),lambda:who(k));cy=by-h/2;s=h/x.shape[0]
    if glow>0:F+=np.exp(-(((gx_-cx)/(h*.62))**2+((gy_-cy+h*.12)/(h*.60))**2))[...,None]*RED*glow*op*(.55+.5*bt(t))*min(1,gl)
    if t0 is not None and t>=t0:
        q=t-t0;s*=1+.05*math.exp(-q*9)
        if echo:
            e,ge=once(('who',echo),lambda:who(echo));se=h/e.shape[0];f=1-ss(t0,t0+.12,t);paste(F,e,cx,cy,se,ang,op*f);
            for a,d in((.6,.16),(.35,.33)):paste(F,ge,cx+h*d*(1-math.exp(-q*6)),cy,se,ang,op,add=True,gain=a*math.exp(-q*4.5)*ss(0,.13,q))
            op=op*ss(t0,t0+.10,t)
    paste(F,x,cx,cy,s,ang,op,gain=gl) if gl>=.999 else pasteg(F,x,cx,cy,s,ang,op,gl)
def pasteg(F,x,cx,cy,s,ang,op,g):
    y=x.copy();y[...,:3]*=g;paste(F,y,cx,cy,s,ang,op)
def tilt(F,k,cx,by,wid,u,op=1.,rz=0.,rx=0.,zoom=1.,light=1.05,**q):
    "word that can turn in its plane (rz) and lie back (rx)"
    c,s=math.cos(rz),math.sin(rz);R_=A([c,s,0.]);U0=A([s,-c,0.]);U_=U0*math.cos(rx)+A([0,0,-1.])*math.sin(rx);N_=np.cross(U_,R_);N_=N_ if N_[2]>0 else -N_;put(F,k,CC,MM,A([(cx-960)*Z,(by-540)*Z,0.]),wid*zoom*Z,U_,R_,N_,u,op,depth=.035,glow=1.5,light=light,**q)
def zoomF(F,s,cx,cy,px=None,py=None,blur=True):
    px=cx if px is None else px;py=cy if py is None else py;F=cv2.warpAffine(F,f32([[s,0,px-cx*s],[0,s,py-cy*s]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    if blur:
        for k in(1.01,1.02,1.04):F=.5*F+.5*cv2.warpAffine(F,f32([[k,0,px*(1-k)],[0,k,py*(1-k)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    return F
# ---- oh Yeah, let's take
def talk(F,t,px,py,R):
    z=ss(10.78,11.38,t);o=1-ss(10.50,10.66,t)
    if z>0:F=zoomF(F,math.exp(3.6*z**1.2),px,py)
    k=math.exp(1.5*z)
    if t>9.95:man(F,'ezb',1420+900*z**1.3,1110+300*z,900*k,t,gl=ss(9.98,10.30,t)*1.05,op=ss(9.95,10.15,t),glow=.45*(1-z))
    say(F,'oh',330,470,250,ss(9.88,10.0,t),o,g='w');say(F,'Yeah',620,760,820,ss(9.98,10.22,t),o,zoom=1+.05*bt(t),light=1.08)
    tilt(F,"let's take",620,680,860,ss(10.60,10.92,t),1-ss(11.05,11.25,t),zoom=1+1.2*z,g='w')
    w=ss(10.98,11.36,t)
    if w>0:F=F*(1-w)+tunnel(t)*w
    return F
# ---- A Trip
def tunnel(t):
    cx=960+150*math.sin((t-10.9)*2.2);cy=540+60*math.sin((t-10.9)*3.1+1);q=max(0,t-10.9);trav=5.5*q+3.2*q*q
    bx=960+(cx-960);dx,dy=gx_-bx,gy_-cy;r=np.hypot(dx,dy)+1;d=640/r;ox=np.exp(-r/330.)*150*math.sin((t-10.9)*2.2+.8);dx=dx+ox;r=np.hypot(dx,dy)+1;d=640/r;th=np.arctan2(dy,dx)+.25*q+.05*d;v=d*1.0+trav
    fog=np.exp(-d/7.);rib=(.5+.5*np.cos(v*2*np.pi*5))**2;li=.55+.45*np.cos(th*2+.8);base=(.035+.11*rib*li)*fog
    F=base[...,None]*(WHT*.8+RED*.5)
    def ring(ph,w):x=(v+ph)%2.;x=np.minimum(x,2-x);return np.exp(-(x/w)**2)
    F+=(ring(0,.035)*fog*1.5)[...,None]*RED+(ring(0,.30)*fog*.28)[...,None]*RED+(ring(1.,.022)*fog*1.1)[...,None]*WHT
    sec=(th/(2*np.pi)*6)%1.;st=np.exp(-((sec-.5)/.018)**2)*(((v*1.5)%1)<.55);F+=(st*fog*1.1)[...,None]*WHT;F+=(np.exp(-((sec-.5)/.09)**2)*fog*.10)[...,None]*RED
    F+=np.exp(-(r/120)**1.2)[...,None]*RED*.55
    zz=.25+.75*ss(11.18,11.5,t)+2.2*max(0,t-11.85)**2*4;tilt(F,'A Trip',960+(cx-960)*.4,650,900,ss(11.16,11.32,t),1-ss(12.02,12.2,t),zoom=zz,rz=.05*math.sin(t*3))
    e=ss(11.78,12.42,t)
    if e>0:                                                              # the end of the tunnel opens on the sky
        R=12*math.exp(math.log(1250/12)*e);dd=disc(cx*(1-e)+960*e,cy*(1-e)+540*e,R,2+R*.01);S=sky(t);F=F*(1-dd[...,None])+S*dd[...,None];rr=np.hypot(gx_-(cx*(1-e)+960*e),gy_-(cy*(1-e)+540*e));F+=np.exp(-((rr-R)/(5+R*.03))**2)[...,None]*(RED*.9+WHT*.25)*(1-e)
    return F
# ---- just Sit Back: looking up from the seat
def lampxy(t):
    u=(1.0+(t-12.0)*1.5)*23.976/256;fx=np.interp(u,[.1,.5,.85],[.428,.354,.283]);fy=np.interp(u,[.1,.5,.85],[.395,.27,.172]);return fx*1280,fy*720
def sky(t):
    v=once('palmv',lambda:Clip_('c/mk/50163.mp4'));x=v.at(1.0+(t-12.0)*1.5);l=x.max(2);gn=np.clip((x[...,1]-x[...,0])*5,0,1);hot=np.clip((l-.55)*2.6,0,1.2);y=(np.clip((l-.10)*1.7,0,1)*(1-gn*.75))[...,None]*RED*.60*(1-np.clip(hot,0,1))[...,None]+hot[...,None]*WHT;y=y.astype(f32)
    a=ss(12.2,12.75,t);k=1.62+.10*(t-12.);lx,ly=lampxy(t);an=math.radians(-7*a);c,s=math.cos(an)*k,math.sin(an)*k;px,py=mix(560,600,a),mix(230,300,a);m=f32([[c,-s,px-(c*lx-s*ly)],[s,c,py-(s*lx+c*ly)]]);F=cv2.warpAffine(y,m,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT);F=np.clip(F+.4*(F-G(F,2)),0,1.4)
    rr=np.hypot(gx_-px,gy_-py);F+=(np.exp(-(rr/60)**1.2)*.9)[...,None]*WHT+(np.exp(-(rr/330)**1.1)*.35)[...,None]*RED
    z=ss(12.84,13.22,t);man(F,'ezs',1370+700*z,1150+80*z,1000*(1+.5*z),t,gl=ss(12.1,12.5,t),op=1,ang=math.radians(7*spring(t,12.3,1.2,5)),glow=.25)
    say(F,'just',300,720,250,ss(12.10,12.28,t),1-ss(12.90,13.05,t),g='w');tilt(F,'Sit Back',530,960,800,ss(12.28,12.62,t),1-ss(12.90,13.06,t),rx=.75*spring(t,12.42,1.3,5),rz=-.05*a)
    if z>0:F=zoomF(F,math.exp(2.2*z),px,py,mix(px,960,z),mix(py,430,z))
    return F
# ---- Light, don't Slip
def lamp(t):
    p=ss(14.42,15.12,t);g=ss(12.95,13.3,t);R=mix(420,74,ss(13.10,13.62,t));lx=960;ly=mix(430,96,ss(13.10,13.62,t))-1250*p;fl=1+.05*math.sin(t*31)*math.sin(t*17);b=bt(t)
    F=np.exp(-((gy_-620)/420)**2)[...,None]*RED*.10+0*gx_[...,None]
    py,rx,ry=mix(965,540,p),mix(560,330,p),mix(105,330,p);on=ss(13.12,13.55,t)
    # beam and wet floor
    yy=np.clip((gy_-ly)/(py-ly),0,1.0);hw=mix(R*.9,rx,yy);beam=np.exp(-(np.abs(gx_-960)/(hw+1))**5)*(gy_>ly)*(gy_<py+ry)*(1-.55*yy)*(1-p)
    F+=(beam*.20*on*fl)[...,None]*WHT+(beam*.16*on)[...,None]*RED+M9.smoke(t,960,560,1.2,(.30,.28,.34),.35*on*(1-p))
    ho=mix(850,-400,p);fm=np.clip((gy_-ho)/30,0,1);n=once('nz',noise);nn=cv2.remap(n,((gx_*.45)%512).astype(f32),(((gy_-ho)*1.6+t*26)%512).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);e=np.hypot((gx_-960)/rx,(gy_-py)/ry);po=np.clip((1.06-e)/.12,0,1);F=F*(1-fm[...,None]*.8)+((fm*(.012+.010*np.clip(nn,0,2)+np.exp(-(e/1.5)**2)*.10))[...,None]*RED+(po*(.34+.10*nn*(1-p)))[...,None]*mix(WHT,RED*1.6,.35))*on*fm[...,None]
    x,_=once(('who','ezs'),lambda:who('ezs'))
    sw=t>=13.76;k,oy=('ezb','ezs') if sw else('ezs',None);up=1500*p**1.3;gl=(.25+.85*on)
    # mirror in the wet floor
    L=np.zeros((H,W,3),f32);y,_=once(('who',k),lambda:who(k));hh=900;paste(L,y[::-1]*np.linspace(1,.0,y.shape[0],dtype=f32)[:,None,None],960,1010+hh/2+(-420*p),hh/y.shape[0],0,1);mp=(gx_+ (5+16*p)*np.sin(gy_*.05+t*9)+6*nn).astype(f32);L=cv2.remap(L,mp,gy_,cv2.INTER_LINEAR);F+=L*(.30*on*fm*(1-ss(14.75,15.05,t)))[...,None]
    man(F,k,960,1035-up,900,t,gl=gl,op=on,t0=13.76 if sw else None,echo=oy,glow=.35*(1-p))
    if R>0 and ly>-300:rr=np.hypot(gx_-lx,gy_-ly);dd=disc(lx,ly,R,2.5)[...,None];F+=((np.exp(-(rr/(R*1.5))**1.2)*.8)[...,None]*WHT+(np.exp(-(rr/(R*4.5))**1.1)*.26)[...,None]*RED)*fl;F=F*(1-dd)+WHT*1.2*dd
    say(F,'Light',960,1010-900*p,760,ss(13.10,13.42,t),1-ss(14.22,14.40,t),light=1.12,zoom=1+.03*b)
    q=t-14.70;sl=0 if q<0 else 900*(math.exp(-q*3.4)*math.cos(q*5.2));o=1-ss(15.12,15.28,t)
    say(F,"don't",330,330,330,ss(14.34,14.52,t),o,g='w')
    if q>0:
        for d,a in((70,.18),(35,.32),(0,1.)):tilt(F,'Slip',960+sl*(1+d/300),700+.10*sl,820,1.,o*a*cl(q*14),rz=math.radians(-13*math.exp(-q*3.)*math.cos(q*5.2)))
    return F
# ---- funky Dope Track, Jump Back
def eqdata():
    if not os.path.exists('v10/eq.npy'):
        R=22050;x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','mix10.wav','-f','f32le','-ac','1','-ar',str(R),'-'],capture_output=True).stdout,f32);N=2048;E=[];fq=np.geomspace(45,8500,41);f=np.fft.rfftfreq(N,1/R)
        for i in range(int(len(x)/R*60)):
            c=int(i/60*R);s=x[max(0,c-N//2):c+N//2];s=np.pad(s,(0,N-len(s)));m=np.abs(np.fft.rfft(s*np.hanning(N)));E.append([m[(f>=a)&(f<max(b,a+12))].max() for a,b in zip(fq[:-1],fq[1:])])
        E=np.log1p(np.array(E)*1.);E=E/np.percentile(E,97,axis=0);np.save('v10/eq.npy',np.clip(E,0,1.2))
    return np.load('v10/eq.npy')
def recS():
    N=1400;y,x=np.mgrid[0:N,0:N].astype(f32);x=(x-N/2)/(N/2);y=(y-N/2)/(N/2);r=np.hypot(x,y);th=np.arctan2(y,x);a=np.clip((.995-r)/.004,0,1);n=np.interp(r.ravel(),np.linspace(0,1,1400),G(r0.normal(size=(1,1400)).astype(f32),.8)[0]).reshape(r.shape);gr=(.75+.35*n)*np.where((r>.36)&(r<.97),1,.35);gr*=1-.7*np.clip(1-np.abs(((r-.36)*6.2)%1-.5)/.03,0,1)*0
    for q in(.47,.60,.74,.86):gr=gr*(1-.75*np.exp(-((r-q)/.0045)**2))
    s1=np.abs(np.cos(th+.75))**26+.35*np.abs(np.cos(th+.75))**6;s2=np.abs(np.cos(th-.65))**30;c=(.030+gr*.62*s1)[...,None]*WHT+(gr*.95*s2)[...,None]*RED;return np.dstack([c*a[...,None],a]).astype(f32)
def eqring(F,cx,cy,R,t,op,rot):
    E=once('eq',eqdata);e=E[min(len(E)-1,int(t*60))]*.6+E[max(0,int(t*60)-2)]*.4;L=np.zeros((H,W,3),f32)
    for i in range(80):
        v=e[i if i<40 else 79-i];a=2*math.pi*(i+.5)/80+rot;l=R*(.05+.66*max(0,v)**1.7);c=WHT if i%4==0 else RED;p0=(int((cx+math.cos(a)*R*1.05)*16),int((cy+math.sin(a)*R*1.05)*16));p1=(int((cx+math.cos(a)*(R*1.05+l))*16),int((cy+math.sin(a)*(R*1.05+l))*16));cv2.line(L,p0,p1,[float(q) for q in c],max(2,int(R*.042)),cv2.LINE_AA,4)
    F+=(L+G(L,14)*.7)*op
def track(t):
    jp=spring(t,16.33,2.1,5.5);jp2=.10*(spring(t,16.62,3.,8)-(t>16.62));s=mix(1.0+.10*max(0,t-15.2),.80,jp)+jp2 if t>16.33 else 1.0+.10*max(0,t-15.2);b=bt(t);cx=960;cy=mix(540,430,jp);R=330*s*(1+.02*b);a=ss(14.98,15.36,t)
    F=(np.exp(-(np.hypot(gx_-cx,gy_-cy)/(R*2.1))**2)*(.34+.22*b))[...,None]*RED+A([.008,.006,.02],f32)
    eqring(F,cx,cy,R,t,a,.35*(t-15));paste(F,once('recS',recS),cx,cy,R/700,0,1);lb=once('label',M9.label);paste(F,lb.get(0),cx,cy,R*.36/420*1.0,(t-15)*3.4,1)
    o=1-ss(16.20,16.32,t);say(F,'funky',560,400,420,ss(15.24,15.50,t),o,g='w');say(F,'Dope Track',960,680,1220,ss(15.56,16.02,t),o,zoom=1+.03*b)
    if t>16.28:
        k=mix(1.9,1.,jp);man(F,'ezb',960,1130,960*k,t,gl=1.05,op=ss(16.30,16.40,t),glow=.0)
        o=1-ss(16.92,17.05,t);say(F,'Jump Back',960,1010,1180,ss(16.28,16.40,t),o,zoom=mix(2.0,1.,jp),oy=800)
    return F
# ---- Strapped, fat Sack
def strap():
    h,w=190,2600;y,x=np.mgrid[0:h,0:w].astype(f32);c=.050+.022*np.sin((x+y)*.9)*np.sin((x-y)*.9)+.10*np.exp(-((y-28)/10)**2);o=np.zeros((h,w,4),f32);o[...,:3]=c[...,None]*WHT;e=(np.abs(y-20)<7)|(np.abs(y-h+20)<7);o[e,:3]=RED*.85;st=((np.abs(y-46)<2.5)|(np.abs(y-h+46)<2.5))&((x%34)<20);o[st,:3]=WHT*.8;o[...,3]=np.clip(np.minimum(y,h-1-y)/1.5,0,1);o[...,:3]*=o[...,3:];return o
def buckle():
    N=640;y,x=np.mgrid[0:N,0:N].astype(f32);x=(x-N/2)/(N/2);y=(y-N/2)/(N/2);r=np.hypot(x,y);th=np.arctan2(y,x);a=np.clip((.985-r)/.01,0,1);v=.30+.45*np.abs(np.cos(th*1.+.8))**3*(r>.80)+.10*np.cos(th*2);v=np.where(r>.80,v+.35*np.sin((r-.80)/.185*np.pi),v*.45+.16*(1-r)+.12*np.exp(-((x+y+.4)/.22)**2));o=v[...,None]*WHT;rd=np.clip(1-np.abs(r-.74)/.018,0,1);o=o*(1-rd[...,None])+rd[...,None]*RED
    from PIL import Image,ImageDraw,ImageFont
    im=Image.new('L',(N,N),0);d=ImageDraw.Draw(im);f=ImageFont.truetype(M9.ROCK,390);b=f.getbbox('E');d.text((N/2-(b[0]+b[2])/2,N/2-(b[1]+b[3])/2),'E',font=f,fill=255);m=np.asarray(im);m=m.astype(f32)/255;gm=G(m,5);bv=np.clip((cv2.Sobel(gm,5,0,1)+cv2.Sobel(gm,5,1,0))*4,-.5,.5);o=o*(1-m[...,None])+m[...,None]*RED*(.95+bv[...,None]);return np.dstack([o*a[...,None],a]).astype(f32)
def straps(F,t):
    S=once('strap',strap);out=ss(17.78,18.02,t)
    for i,(an,ox,oy,t0,dr) in enumerate(((-24,0,-330,16.96,1),(22,0,300,17.02,-1),(-20,0,330,17.08,1),(26,0,-300,17.14,-1),(0,0,0,17.20,1))):
        q=spring(t,t0,1.6,9);a=math.radians(an);off=dr*(2700*(1-q)+3000*out);paste(F,S,960+ox+math.cos(a)*off,540+oy+math.sin(a)*off,1.,a,1)
    k=spring(t,17.28,2.4,8);
    if k>0:paste(F,once('buckle',buckle),960,540,(.72*k)*(1+.04*bt(t))*(1-out*.75)+1e-3,-(1-k)*2.5+out*3,1-ss(17.92,18.02,t))
def sack():
    x=cv2.imread('v3/p/sackfat.png',-1).astype(f32)/255;m=x[...,3];l=x[...,:3].mean(2);l=np.clip((l-.12)*1.25,0,1);e=np.clip(1-G(m,34),0,1)*m;o=l[...,None]*WHT*.95+e[...,None]*RED*1.1;return np.dstack([o*m[...,None],m]).astype(f32)
def coin():
    N=640;y,x=np.mgrid[0:N,0:N].astype(f32);x=(x-N/2)/(N/2);y=(y-N/2)/(N/2);r=np.hypot(x,y);th=np.arctan2(y,x);from PIL import Image,ImageDraw,ImageFont
    h=np.where(r>.84,1.,.45)+.5*((r>.70)&(r<.80)&(np.sin(th*48)>.2));im=Image.new('L',(N,N),0);d=ImageDraw.Draw(im);f=ImageFont.truetype(M9.ROCK,400);b=f.getbbox('$');d.text((N/2-(b[0]+b[2])/2,N/2-(b[1]+b[3])/2),'$',font=f,fill=255);h=h+np.asarray(im)/255.*.8;h=G(h.astype(f32),2.2);s=np.clip((cv2.Sobel(h,5,1,0)+cv2.Sobel(h,5,0,1))*1.3,-.5,.6);v=.42+.18*np.cos(th*2+1)+s+.25*np.exp(-((x+y)/.25)**2);a=np.clip((.985-r)/.01,0,1);return np.dstack([np.clip(v,0,1.1)[...,None]*WHT*a[...,None],a]).astype(f32)
CO=[(r0.uniform(-900,900),r0.uniform(1250,1950),r0.uniform(.13,.30),r0.uniform(5,14),r0.uniform(0,6),r0.uniform(0,.22)) for _ in range(34)]
def coins(F,t):
    c=once('coin',coin)
    for vx,vy,s,w,p,d in CO:
        q=t-18.20-d
        if q<=0:continue
        x=960+vx*q;y=330-vy*q+1900*q*q
        if y>H+150:continue
        sx=math.cos(w*q+p);paste(F,c if abs(sx)>.05 else c*.6,x,y,s,vx*.0006*q,1.,sx=max(.06,abs(sx)))
def fat(t):
    k=spring(t,17.92,1.7,5.0);b=bt(t);fa=1+.30*(spring(t,18.22,2.0,5) if t>18.22 else 0);F=(np.exp(-(np.hypot(gx_-960,(gy_-560))/620)**2)*(.45+.25*b))[...,None]*RED+A([.008,.006,.02],f32)
    fl=np.clip((gy_-900)/160,0,1);F+=(fl*np.exp(-((gx_-960)/600)**2)*.10)[...,None]*RED;F*=1-(.85*np.exp(-((gx_-960)/(420*fa))**2-((gy_-985)/26)**2))[...,None]*min(1,k)
    coins(F,t) if t<18.45 else None
    s=.60*max(.02,k);x=once('sack',sack);paste(F,x,960,mix(540,990-650*s,cl(k*1.1)),s,0.02*math.sin(t*9)*math.exp(-max(0,t-18.2)*3),1,sx=fa*(1+.03*b))
    coins(F,t) if t>=18.45 else None
    o=1-ss(18.90,19.06,t);say(F,'fat',400,420,330,ss(17.86,18.02,t),o,g='w');say(F,'Sack',960,860,900,ss(18.18,18.42,t),o,zoom=1+.05*b+.0,light=1.1)
    return F
# ---- '78 'Lac, Clean, gangsta Lean
LP=[(392,447),(525,452),(1172,562),(1290,572)]
def flare(F,x,y,g,c=None,s=1.):
    x0,x1,y0,y1=[int(v) for v in(max(0,x-520*s),min(W,x+520*s),max(0,y-300*s),min(H,y+300*s))]
    if x1<=x0 or y1<=y0 or g<=0:return
    X,Y=gx_[y0:y1,x0:x1]-x,gy_[y0:y1,x0:x1]-y;r=np.hypot(X,Y)/s;ed=np.clip(1-np.abs(X)/(520*s),0,1)*np.clip(1-np.abs(Y)/(300*s),0,1);F[y0:y1,x0:x1]+=((np.exp(-(r/34)**1.3)*1.4+np.exp(-(Y/s/5)**2)*np.exp(-np.abs(X)/s/130)*.8)*g*ed)[...,None]*WHT+((np.exp(-(r/120)**1.1)*.6)*g*ed)[...,None]*(RED if c is None else c)
def night(t,cx=960,hor=800,Rs=400):
    b=bt(t);F=(np.exp(-np.maximum(hor-gy_,0)/330)*.26)[...,None]*RED+A([.008,.006,.02],f32);rr=np.hypot(gx_-cx,gy_-(hor-250));F+=(np.exp(-(rr/620)**1.6)*(.24+.1*b))[...,None]*RED;d=disc(cx,hor-250,Rs*(1+.012*b))[...,None];F=F*(1-d)+RED*.88*d;palms(F,FARL,120*(t-19),1.,t)
    g=np.clip((gy_-hor)/2,0,1);n=once('nz',noise);u=(((gx_-cx)/(gy_*0+np.maximum(gy_-hor,0)+30)*90)%512).astype(f32);v=((6000/(np.maximum(gy_-hor,0)+30)+t*5)%512).astype(f32);q=cv2.remap(n,u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);fl=(.016+.10*np.clip(q-.2,0,2)*np.exp(-((gx_-cx)/520)**2)+.12*np.exp(-((gx_-cx)/420)**2)*np.exp(-np.maximum(gy_-hor,0)/170));return F*(1-g[...,None])+(fl*g)[...,None]*RED*1.1
FARL=[(x,h,806,k,.6,2500) for x,h,k in((-1100,330,0),(-820,430,1),(-600,300,2),(640,380,3),(900,470,0),(1130,320,1))]
def star(F,x,y,s,g):
    if g<=0:return
    x0,x1,y0,y1=[int(v) for v in(max(0,x-s),min(W,x+s),max(0,y-s),min(H,y+s))]
    if x1<=x0 or y1<=y0:return
    X,Y=np.abs(gx_[y0:y1,x0:x1]-x)/s,np.abs(gy_[y0:y1,x0:x1]-y)/s;F[y0:y1,x0:x1]+=(np.clip(1-(X*Y*260+(X+Y)*1.0),0,1)**1.6*g*1.6)[...,None]*WHT
def shine(x,t,t0,t1):
    q=(t-t0)/(t1-t0)
    if not 0<q<1:return x
    h,w=x.shape[:2];X=np.arange(w,dtype=f32)[None,:]+.55*np.arange(h,dtype=f32)[:,None];c=-200+q*(w+h*.55+400);g=np.exp(-((X-c)/70)**2)+.5*np.exp(-((X-c+170)/26)**2);y=x.copy();y[...,:3]+=(g*x[...,3]*.75)[...,None]*WHT;return y
def laccut():
    x=cuts()['lac'].astype(f32);l=x[...,:3].mean(2);m=np.zeros(l.shape,f32);m[640:790,720:970]=1;m=G(m,4)*np.clip((l-.5)*4,0,1);x[...,:3]*=(1-.80*G(m,2))[...,None];return x
def lac(t):
    z=ss(19.12,19.86,t);ln=spring(t,21.52,1.5,4.5);b=bt(t);hp=34*abs(math.sin(max(0,t-19.75)*math.pi/.645))*math.exp(-max(0,t-19.75)*.9) if t>19.75 else 0
    F=night(t);x=once('lac',laccut);h,w=x.shape[:2];sc=math.exp(mix(math.log(7.5),math.log(1.0+.03*max(0,t-19.7)),z));an=math.radians(mix(0,-8.5,z)+13*ln);cxe,cye=mix(960,860,ss(21.0,21.5,t)),580-hp;lx,ly=LP[0];c,s=math.cos(an)*sc,math.sin(an)*sc;ex,ey=cxe+c*(lx-w/2)-s*(ly-h/2),cye+s*(lx-w/2)+c*(ly-h/2);px,py=mix(960,ex,z),mix(540,ey,z);ox,oy=px-(c*(lx-w/2)-s*(ly-h/2)),py-(s*(lx-w/2)+c*(ly-h/2))
    if z>.6:                                                             # mirrored on the wet ground
        m=x[::-1]*np.linspace(1,0,h,dtype=f32)[:,None,None]**1.5;L=np.zeros((H,W,3),f32);paste(L,m,ox,oy+h*sc*.80+hp*2,sc,-an,1);L=cv2.remap(L,(gx_+5*np.sin(gy_*.07+t*6)).astype(f32),gy_,cv2.INTER_LINEAR);F+=L*.34*ss(.6,1,z)*np.clip((gy_-800)/20,0,1)[...,None]
    sh=np.exp(-((gy_-960)/26)**2-((gx_-ox)/560)**2)*ss(.7,1,z);F*=1-.8*sh[...,None]
    X=shine(shine(x,t,20.46,20.98),t,21.6,22.0);paste(F,X,ox,oy,sc,an,1)
    on=.25+.75*ss(19.0,19.12,t);tilted=[(ox+c*(a-w/2)-s*(d-h/2),oy+s*(a-w/2)+c*(d-h/2)) for a,d in LP]
    for i,(a,d) in enumerate(tilted):flare(F,a,d,(on*(1. if i==0 else ss(19.45,19.6,t))*(.55+.35*b)),s=min(2.2,sc**.6)*(1.25 if i%2==0 else .9))
    if 20.46<t<21.4:
        for i,(a,d,q0) in enumerate(((620,250,20.52),(880,300,20.62),(330,640,20.70),(1210,640,20.80),(760,420,20.74),(1000,760,20.92))):q=(t-q0)/.42;star(F,ox+c*(a-w/2)-s*(d-h/2),oy+s*(a-w/2)+c*(d-h/2),150,math.sin(math.pi*cl(q)) if 0<q<1 else 0)
    if t>21.0:man(F,'ezs',1450+0*ln,1130,1000,t,gl=ss(21.02,21.3,t)*1.05,op=ss(21.0,21.15,t),ang=math.radians(9*ln),glow=.35)
    say(F,"'78",640,1035,400,ss(19.06,19.30,t),1-ss(20.30,20.48,t));say(F,"'Lac",1230,1035,540,ss(19.28,19.55,t),1-ss(20.30,20.48,t))
    say(F,'Clean',960,1035,800,ss(20.48,20.78,t),1-ss(21.02,21.14,t),light=1.15)
    o=1-ss(22.0,22.1,t);tilt(F,'gangsta',300,985,440,ss(21.06,21.42,t),o,rz=math.radians(9*ln),g='w');tilt(F,'Lean',830,1030,560,ss(21.50,21.74,t),o,rz=math.radians(9*ln))
    if ln!=0:                                                            # the whole street leans
        a=math.radians(-4.5*ln);k=1+.09*abs(ln);c_,s_=math.cos(a)*k,math.sin(a)*k;F=cv2.warpAffine(F,f32([[c_,-s_,960-c_*960+s_*540],[s_,c_,540-s_*960-c_*540]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    return F
# ---- i got Green
def bills():
    x=cv2.imread('v3/p/usd_19.jpg').astype(f32)/255;B=[]
    for a,b,c,d in((0,0,545,232),(557,0,1100,232),(0,243,545,475),(557,243,1100,475)):
        y=x[b:d,a:c];l=np.clip((y.mean(2)-.12)*1.2,0,1);o=l[...,None]*A([.62,1.0,.66],f32)*.92;m=np.ones(l.shape,f32);B.append(Tex(np.dstack([o,m]),(0,3,8)))
    return B
BL=[(r0.uniform(-3.2,3.2),r0.uniform(-6.5,-1.2),r0.uniform(-2.2,.95),r0.uniform(1.8,3.2),r0.uniform(0,6.28,3),r0.uniform(-3.5,3.5,3),i%4) for i in range(80)];BL.sort(key=lambda q:q[2])
def rot3(a,b,c):
    ca,sa,cb,sb,cc,sc=math.cos(a),math.sin(a),math.cos(b),math.sin(b),math.cos(c),math.sin(c);return A([[cc,-sc,0],[sc,cc,0],[0,0,1.]])@A([[1,0,0],[0,ca,-sa],[0,sa,ca]])@A([[cb,0,sb],[0,1,0],[-sb,0,cb]])
def money(F,t,op=1.):
    B=once('bills',bills);q=math.floor(t*30+1e-4)/30-21.93
    for x,y,z,v,p,w,k in BL:
        yy=y+v*q*1.35+.30*q*q
        if yy>3.2 or yy<-3:continue
        m=rot3(p[0]+w[0]*q,p[1]+w[1]*q*.6,p[2]+w[2]*q*.3);n=m[:,2];l=.35+.70*abs(n[2])+.15*max(0,-n[1]);quad(F,B[k],CC,MM,(x+.16*math.sin(q*3+p[0]),yy,z),m[:,0]*.86,m[:,1]*.366,op,blur=5 if z>.6 else 0,gain=l)
def words_green(F,t):
    o=1-ss(22.86,23.04,t);say(F,'i got',470,420,430,ss(21.94,22.06,t),o,g='w')
    M9._c.setdefault('wgreen',M9.word('Green',M9.ROCK,400,(.34,.95,.40),(.05,.28,.06)));say(F,'green',1010,720,1080,ss(22.02,22.22,t),o,zoom=1+.05*bt(t),light=1.1)
# ---- ending: one frame each, one after the other, then the title
def panel(k):
    w,h=500,760;yy,xx=np.mgrid[0:h,0:w].astype(f32);bg=np.exp(-(((xx-w/2)/330)**2+((yy-h*.42)/360)**2))[...,None]*RED*.95+RED*.07;F=bg.copy()
    if k=='cube':x=M9.load()['c12'].astype(f32);hx,hy,hs=.475,.29,.27
    elif k=='pac':x=M9.load()['pac'].astype(f32);hx,hy,hs=.5,.36,.42
    else:x,_=who('ezb');hx,hy,hs=.27,.20,.36
    hh=x.shape[0];s=330/(hs*hh);m=f32([[s,0,w/2-hx*x.shape[1]*s],[0,s,h*.36-hy*hh*s]]);im=cv2.warpAffine(x,m,(w,h),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC);F=F*(1-im[...,3:])+im[...,:3]*1.08;F*=(1-.65*np.clip((yy-h*.70)/(h*.3),0,1))[...,None];b=12;o=np.zeros((h+2*b,w+2*b,4),f32);o[...,3]=1;o[...,:3]=.93;o[b:-b,b:-b,:3]=F;return o
def final(t):
    b=max([0]+[math.exp(-(t-q)*5) for q in(23.04,23.66,24.32,24.95,25.62,26.24,26.91) if t>=q]);F=night(t,Rs=430+60*ss(22.6,24,t))
    e=ss(26.55,26.95,t)
    for i,(k,nm,t0) in enumerate((('cube','Ice Cube',23.04),('pac','2Pac',24.32),('ez','Eazy-E',25.62))):
        q=spring(t,t0-.10,1.5,6.5)
        if q<=0:continue
        x=360+600*i;y=470+1100*(1-q);s=1+.025*b*(t<26.9)+.05*math.exp(-max(0,t-t0)*6);y=y-55*e;pasteg(F,once(('panel',k),lambda:panel(k)),x,y,s*.98,math.radians((-2.,0,2.)[i]*q),1.,(.80+.35*math.exp(-max(0,t-t0)*3)+.12*b)*(1-.22*e))
        say(F,nm,x,955,(400,300,390)[i],ss(t0+.02,t0+.34,t),1-ss(26.52,26.70,t),g='w' if i!=1 else 'w',light=1.1)
    if t>26.6:say(F,'Gangsta',960,1010,1500,ss(26.62,26.90,t),1,zoom=1+.05*math.exp(-max(0,t-26.91)*5),light=1.12)
    c=ss(27.44,27.92,t)
    if c>0:                                                              # the circle closes
        R=1300*(1-c)**1.6;rr=np.hypot(gx_-960,gy_-540);F=F*disc(960,540,R,3)[...,None];F+=(np.exp(-((rr-R)/7)**2)*.95+np.exp(-(np.abs(rr-R)/70))*.25)[...,None]*RED*(1-ss(27.84,27.92,t))
    return F
def eazy(t):
    if t<12.45:return tunnel(t)
    if t<15.36:
        w=ss(13.02,13.24,t);F=sky(t) if w<1 else 0
        if w>0:F=F*(1-w)+lamp(t)*w
        w=ss(14.98,15.34,t)
        return F*(1-w)+track(t)*w if w>0 else F
    if t<18.1:
        F=track(t) if t<17.8 else fat(t);F=F*(1-.45*ss(16.98,17.3,t)*(1-ss(17.8,18.0,t))) if t>16.98 else F
        if t>16.95:straps(F,t);say(F,'Strapped',960,900,1150,ss(16.96,17.30,t),1-ss(17.72,17.86,t),zoom=1+.03*bt(t),light=1.1)
        return F
    if t<19.42:                                                          # one coin comes to us, stays, and is the headlight
        w=ss(18.84,19.14,t);F=fat(t) if w<1 else 0
        if w>0:F=F*(1-w)+lac(t)*w
        q=ss(18.58,18.96,t);k=1-ss(19.10,19.36,t);z=ss(19.12,19.86,t)
        if q>0 and k>0:sc=mix(.12,.98,q**1.4)*math.exp(-1.2*z);paste(F,once('coin',coin),mix(1180,960,q),mix(-80,540,q),sc,0,k,sx=max(.08,abs(math.cos((1-q)*9))))
        return F
    if t<22.12:
        F=lac(t);w=0
        if t>21.93:money(F,t);words_green(F,t)
        return F
    w=ss(22.12,22.62,t);F=lac(t)*(1-w)+final(t)*w if w<1 else final(t)
    if t<23.7:money(F,t,1-ss(23.05,23.65,t));words_green(F,t) if t<23.1 else None
    return F
