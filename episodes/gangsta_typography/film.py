from scenes import *
import librosa
_y,_sr=librosa.load('a.wav',sr=None);BT=librosa.beat.beat_track(y=_y,sr=_sr,units='time')[1]
def beat(t):
    d=t-BT;d=d[d>=0];return math.exp(-d.min()*9) if len(d) else 0.
class Pre(L): pass
def cam(keys,t,amp=1.):
    "keys: (t,x,y,zoom,roll) smooth flights with fast middle, plus hand-held drift"
    if t<=keys[0][0]:k=keys[0][1:]
    elif t>=keys[-1][0]:k=keys[-1][1:]
    else:
        for a,b in zip(keys,keys[1:]):
            if a[0]<=t<b[0]:
                u=(t-a[0])/(b[0]-a[0]);u=u*u*u*(u*(6*u-15)+10);k=[p+(q-p)*u for p,q in zip(a[1:],b[1:])];break
    x,y,z,r=k
    return (x+amp*(9*math.sin(t*1.9)+5*math.sin(t*3.7+1)),y+amp*(7*math.sin(t*2.3+2)+4*math.sin(t*4.1)),z*(1+.012*beat(t)),r+amp*.35*math.sin(t*1.3))
def wd(w,*a,**k):
    "word behind subject + thin outline to draw in front"
    return Word(w,*a,**k),Word(w,*a,outline=True,**k)
def pump(k,base=0.):return lambda t:{'k':1+k*beat(t)}
@memo
def bgpaper(seed=5,dk=.5,w=3400,h=1700):
    p=paper(h,w,seed=seed)*dk;return full(p.astype(np.float32))
@memo
def silhouette():
    c=court();l=cv2.GaussianBlur(cv2.cvtColor(c,cv2.COLOR_BGR2GRAY),(0,0),.8);a=np.clip((.20-l)/.08,0,1);a[:380,:2150]=0
    return rgba(tone(c)*.8,a)
@memo
def disc():
    d=deck();cx,cy,R=750,733,692;im=d[max(0,cy-R):cy+R,cx-R:cx+R];y,x=np.mgrid[0:im.shape[0],0:im.shape[1]];r=np.hypot(x-R,y-min(cy,R))
    return im,r,R
@memo
def label(sz=460):
    y,x=np.mgrid[0:sz,0:sz].astype(np.float32);r=np.hypot(x-sz/2,y-sz/2)/(sz/2);p=paper(sz,sz,seed=9,spl=10)
    P=[];
    for i in range(10):
        a=-math.pi/2+i*math.pi/5;q=sz*(.40 if i%2==0 else .165);P.append((sz/2+q*math.cos(a),sz/2+q*math.sin(a)))
    s=np.zeros((sz,sz),np.uint8);cv2.fillPoly(s,[np.int32(P)],255,cv2.LINE_AA);s=(s/255.)[...,None]*np.clip((noise(sz,sz,8,3)[...,None]-.25)*12,0,1)
    p=p*(1-s)+np.array(CREAM)/255*s;p[r<.045]=0;return rgba(p.astype(np.float32),np.clip((.985-r)*90,0,1))
@memo
def halo(): # spinning record as the "moon" behind 2Pac
    n=1300;y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j].astype(np.float32);r=np.hypot(x,y);th=np.arctan2(y,x)
    g=.075+.03*np.sin(r*620)+.02*np.sin(r*171)+.38*np.clip(np.cos(2*(th-.7)),0,1)**14*(.6+.4*np.sin(r*300))*(r>.36)
    im=np.repeat(g[...,None],3,2)*np.array([.85,.9,1.15]);return rgba(im.astype(np.float32),np.clip((.985-r)*200,0,1))
@memo
def poster(k,name,seed):
    w,h=1120,1000;c=tone(court());x0={'cube':0,'eazy':1000,'pac':1330}[k];b=cv2.resize(c[700:1800,x0:x0+1230],(w,h))*.8
    p=full(b.astype(np.float32));sm=smoke(w,h,seed,d=.8);p=over(p,sm)
    a=art(k,{'cube':1010,'eazy':1080,'pac':1120}[k]);H1,W1=a.shape[:2]
    ys,xs=np.where(a[...,3]>.9);cx=int((xs.min()+xs.max())/2);x=w//2-cx;y={'cube':90,'eazy':70,'pac':70}[k]
    pad=np.zeros((h,w,4),np.float32);sx=max(0,-x);dx=max(0,x);ww=min(W1-sx,w-dx);hh=min(H1,h-y);pad[y:y+hh,dx:dx+ww]=a[:hh,sx:sx+ww];p=over(p,pad)
    t=tmask(name,'sedg',250,70);t=cv2.resize(t,None,fx=min(1,1000/t.shape[1]),fy=min(1,1000/t.shape[1]));th_,tw=t.shape;n=noise(th_,tw,7,seed);t*=np.clip((n-.25)*14,.15,1)
    sh=np.zeros((h,w),np.float32);y0=h-th_-10;x0=(w-tw)//2;sh[y0:y0+th_,x0:x0+tw]=t
    p=over(p,rgba((0,0,0),cv2.GaussianBlur(np.roll(sh,(10,10),(0,1)),(0,0),9)*1.4));p=over(p,rgba((34,30,240),sh))
    e=torn(h,w,seed,14,16);i=torn(h,w,seed+1,8,34);p=over(rgba(tuple(int(v*.93) for v in CREAM),e),rgba(p[...,:3],i))
    B=70;o=np.zeros((h+2*B,w+2*B,4),np.float32);o[B:-B,B:-B]=p;s=cv2.GaussianBlur(np.roll(o[...,3],(22,18),(0,1)),(0,0),20)*.8;return over(rgba((0,0,0),s),o)
@memo
def W_(t,f='goth',s=400,tex='chrome',seed=1):return word(t,f,s,tex,seed)
@memo
def Sp(t,s=200,c=CREAM,seed=2):return spray(t,c,'sedg',s,seed,4)
def blur_(im,s):
    p=cv2.copyMakeBorder(im,60,60,60,60,cv2.BORDER_CONSTANT);q=p.copy();q[...,:3]*=q[...,3:];q=cv2.GaussianBlur(q,(0,0),s);q[...,:3]/=np.maximum(q[...,3:],1e-4);return q
# ------------------------------------------------------------------ scenes
def S1():
    g,go=wd(W_('Gangsta',s=440,tex='rust'),640,600,.76,-5,t0=1.02,step=.05)
    th,_=wd(W_('Thanks',s=400),2560,420,.92,-4,t0=3.78,step=.03);ig,_=wd(W_('I get?',s=330,tex='rust'),2700,770,.9,-4,t0=4.05,step=.03)
    ls=[L(bgpaper(),W/2+350,H/2,1.,z=.45),L(glowdisc(2200,1500,(40,60,255)),1300,520,z=.5,op=.6),
     L(smoke(1900,1100,3),700,700,z=.6,op=.8,anim=lambda t:{'x':-30*t}),
     L(blur_(boom(),2.5),3350,700,.62,8,z=.8,anim=pump(.02)),
     L(Sp('I started this',150),590,300,1.,-6,z=.95,t0=.3,inn='fade',d=.18),g,
     L(art('cube',1080),1500,660,1.03,1.5),go,L(crown(230),1405,130,1.,-8,z=1.03,t0=1.55,inn='slam',d=.16),
     L(Sp('and this is the',140),2420,190,1.,-5,z=.98,t0=2.72,inn='fade',d=.2),th,ig,
     L(blur_(smoke(1700,900,8,(90,90,170)),14),200,1010,1.1,z=1.55,op=.95,anim=lambda t:{'x':40*t}),L(blur_(smoke(1700,900,12,(70,70,150)),14),2700,1040,1.1,z=1.5,op=.9,anim=lambda t:{'x':-30*t})]
    K=[(0,-420,260,1.5,-7),(.42,-60,0,1.04,0),(1.9,40,0,1.10,1),(2.45,60,0,1.12,1),(3.0,1640,40,1.0,-2),(4.35,1700,30,1.09,0),(4.95,1760,30,1.7,5)]
    return ls,lambda t:cam(K,t)
def S2():
    io,ioo=wd(W_("It's on",s=400),1230,330,.95,-4,z=.8,t0=6.06,step=.05,t1=7.35)
    ws,wso=wd(W_('West Side',s=520,tex='rust'),1730,400,.84,-3,z=.62,t0=7.55,step=.055,vis=6.95,inn='fade',d=.3)
    c=tone(court());bg=full(c)
    ls=[L(bg,1450,300,1.12,z=.5),L(glowdisc(2000,1300,(70,130,255)),1500,900,z=.5,op=.45),io,ws,L(silhouette(),1450,300,1.12,z=.5),
     L(Sp('tonight',250),2060,700,1.,-5,z=.75,t0=8.32,inn='pop'),
     L(smoke(2200,900,21),1500,960,1.2,z=.8,op=.85,anim=lambda t:{'x':-40*(t-5)}),
     L(art('eazy',1130),470,660,1.05,-1.5),ioo,
     L(blur_(smoke(1800,900,31,(80,80,170)),14),1250,1090,1.1,z=1.5,op=.9,anim=lambda t:{'x':40*(t-5)})]
    K=[(4.95,-60,-260,1.45,4),(5.55,-20,0,1.04,0),(6.8,40,0,1.10,-1),(7.5,1180,-60,1.02,1.5),(8.7,1230,-70,1.09,0),(9.12,1260,520,1.25,-3)]
    return ls,lambda t:cam(K,t)
def S3():
    oy,oyo=wd(W_('Oh yeah',s=360),960,230,1.0,-3,t0=9.95,step=.05)
    # words orbit the speaker
    ls=[L(bgpaper(11,.33),W/2,H/2,1.,z=.4),L(glowdisc(2600,1700,(30,40,255)),960,560,z=.5,op=.75),L(smoke(2300,1200,41),960,620,z=.6,op=.8,anim=lambda t:{'x':25*(t-9)}),
     oy,L(boom(),960,740,.80,0,anim=lambda t:{'k':1+.022*beat(t),'r':.7*math.sin(t*4.8)*beat(t)}),oyo,
     Word(W_("Let's take",s=330),560,600,.88,-7,z=1.12,t0=10.6,step=.03,t1=11.95,vis=10.35,inn='fade',d=.2),Word(W_('a trip',s=400,tex='rust'),1400,850,.95,-6,z=1.18,t0=11.33,step=.03,t1=11.98,vis=10.35,inn='fade',d=.2),
     L(blur_(smoke(1700,800,44,(70,70,160)),14),350,1060,1.1,z=1.5,op=.9)]
    K=[(9.08,0,-620,1.3,3),(9.6,0,-40,1.0,0),(11.55,0,-15,1.07,-1),(12.22,2,318,6.2,12)]
    return ls,lambda t:cam(K,t,amp=1. if t<11.6 else .1)
def S4():
    d=crisp(deck(),.4);d=np.clip(d*np.array([.72,.76,1.08])*.92,0,1).astype(np.float32);dk=full(d)
    sb,_=wd(W_('Sit back',s=360),960,300,1.05,-4,z=1.12,t0=12.32,step=.045)
    ds,dso=wd(W_("Don't slip",s=360,tex='rust'),3400,330,.78,-5,t0=14.42,step=.03,t1=16.33)
    f1,f1o=wd(W_('Funky',s=330),3330,590,1.0,-5,t0=15.32,step=.04,t1=16.33);f2,f2o=wd(W_('dope track',s=270,tex='rust'),3420,850,.98,-5,t0=15.72,step=.045,t1=16.33)
    jb=W_('Jump back',s=460)
    c0=1.25;ox,oy=960+ (960-750)*c0,560+(738-733)*c0
    ls=[L(bgpaper(17,.45,4600,1900),W/2+900,H/2,1.,z=.45),L(dk,ox,oy,c0,0),L(label(),960,560,c0,anim=lambda t:{'r':-200*t}),
     sb,L(glowdisc(2300,1700,(40,60,255)),4050,500,z=.95,op=.8),L(halo(),4080,470,.86,z=.93,anim=lambda t:{'r':-200*t}),L(label(),4080,470,.86,z=.93,anim=lambda t:{'r':-200*t}),
     L(smoke(1900,1100,53),3500,800,z=.9,op=.7,anim=lambda t:{'x':-30*(t-14)}),ds,f1,f2,
     L(art('pac',1330),4130,730,1.0,1),dso,f1o,f2o,L(crown(210),4030,-30,1.,-6,t0=15.32,inn='slam',d=.16),
     L(blur_(smoke(1700,800,57,(80,80,170)),14),3350,1090,1.1,z=1.45,op=.9),
     Word(jb,4400,930,1.2,-4,z=1.25,t0=16.33,step=.02,vis=16.3,inn='slam',d=.16)]
    K=[(12.2,0,20,3.4,-40),(12.75,0,0,1.0,0),(13.85,20,-10,1.10,3),(14.42,2760,0,1.02,-1),(16.2,2800,0,1.12,1),(16.42,2780,0,.80,0),(16.75,2780,0,.82,0),(17.05,4300,0,1.3,6)]
    return ls,lambda t:cam(K,t)
def S5():
    c=tone(court())
    st=Word(W_('Strapped',s=360),560,150,.85,-4,z=1.1,t0=17.05,step=.03,t1=18.5)
    ls=[L(full(c),1900,360,1.5,z=.35),L(silhouette(),1900,360,1.5,z=.35),L(smoke(2400,1200,61),1900,700,1.6,z=.5,op=.7),
     L(poster('cube','Ice Cube',71),700,560,1,-3),L(poster('eazy','Eazy-E',73),1960,540,1,2),L(poster('pac','2Pac',77),3220,560,1,-2),st,
     Word(W_('Gangsta',s=560),1230,1500,1.28,-2,z=1.15,t0=21.1,step=.035,vis=20.3,inn='up',d=.4),Word(W_('Lean',s=560,tex='rust'),3120,1470,1.28,-2,z=1.15,t0=21.6,step=.04,vis=20.4,inn='up',d=.4),
     L(blur_(smoke(2400,900,64,(80,80,170)),14),1900,1330,1.7,z=1.3,op=.8,anim=lambda t:{'x':30*(t-17)})]
    K=[(17.0,-500,-150,1.5,-6),(17.5,-260,-45,1.0,0),(18.35,-230,-40,1.04,1),(18.78,1010,0,1.05,-1),(19.62,1035,0,1.10,1),(20.05,2255,10,1.05,1),(20.62,2270,10,1.09,0),(21.12,1010,190,.50,0),(21.6,1010,190,.505,-1),(22.05,1010,190,.51,-7),(22.6,1010,190,.515,-8)]
    return ls,lambda t:cam(K,t)
SC=[(0,S1,0),(4.95,S2,0),(9.10,S3,0),(12.21,S4,0),(17.02,S5,0),(99,None,0)]
# cut time, kind of transition
TR=[(4.95,'melt'),(9.10,'whip'),(12.21,'portal'),(17.02,'melt')]
_S={}
def scene(t):
    i=max(k for k in range(5) if t>=SC[k][0])
    if i not in _S:
        _S.clear();_S[i]=SC[i][1]()
    return _S[i]
def raw(t):
    ls,cf=scene(t);F_=np.zeros((H,W,3),np.float32);c=cf(t)
    for l in ls:l.draw(F_,t,c)
    return F_
def frame(n):
    t=n/FPS
    if t>=22.28:return np.zeros((H,W,3),np.uint8)
    ls,cf=scene(t);a,b=cf(t),cf(t+1/FPS)
    vx,vy=(b[0]-a[0])*a[2],(b[1]-a[1])*a[2];vz=abs(b[2]/a[2]-1)*900;vr=abs(b[3]-a[3])*14
    sp=max(math.hypot(vx,vy)*.5,vz*.5,vr*.5);N=1 if sp<7 else 3 if sp<40 else 5
    i=max(k for k in range(5) if t>=SC[k][0]);lim=SC[i+1][0]-1e-3
    F_=sum(raw(min(t+.6*j/N/FPS,lim)) for j in range(N))/N
    if N>1:F_=dirblur(F_,min(150,math.hypot(vx,vy)*.6/N*1.6),math.degrees(math.atan2(vy,vx)))
    hit=0.
    for ct,kd in TR:
        d=abs(t-ct);d=d*2.4 if kd=='melt' and t>=ct else d
        if kd=='melt' and d<.3:F_=melt(F_,(1-d/.3)**1.3)
        if kd in('whip',) and d<.09:F_=dirblur(F_,130*(1-d/.09)+3,90)
        if kd=='portal' and d<.16:F_=F_*(1-.75*(1-d/.16))
        hit=max(hit,math.exp(-max(0,t-ct)*9) if t>=ct else 0)
    for ht in(1.02,7.55,16.33,21.1):  # impact flashes
        if 0<=t-ht<.1:F_=F_*(1+.55*(1-(t-ht)/.1));
        if 0<=t-ht<.3:hit=max(hit,1-(t-ht)/.3)
    if 0<=t-16.33<.05:F_=1-F_.mean(2,keepdims=True)*np.ones(3,np.float32)   # one negative frame, as in ref 3
    return post(F_,n,t,hit)
if __name__=='__main__':
    import sys
    if sys.argv[1]=='still':
        for t in map(float,sys.argv[2:]):cv2.imwrite(f'fr/{t:05.2f}.jpg',frame(int(round(t*FPS))),[1,92])
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3])
        import subprocess
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1920x1080 -r 30 -i - -c:v libx264 -preset fast -crf 14 -pix_fmt yuv420p fr/p{a:04d}.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(a,b):p.stdin.write(frame(n).tobytes())
        p.stdin.close();p.wait()
