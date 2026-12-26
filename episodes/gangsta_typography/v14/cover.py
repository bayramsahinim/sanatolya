import re,sys,os
s=open('v11/e11.py').read();assert 'W,H,FPS=1920,1080,25' in s;s=s.replace('W,H,FPS=1920,1080,25','W,H,FPS=2160,3840,25')
if not os.path.exists('cov/e11.py'):open('cov/e11.py','w').write(s)
m=open('v14/movie.py').read();m=m[:m.index("if __name__=='__main__'")].replace("sys.path[:0]=['v11','.']","sys.path[:0]=['cov','v11','.']");exec(m)
import e11
_tex=e11.tex
@lru_cache(None)
def tex(i):
    "for a still: the real pixels of the clip, only enlarged"
    x=_tex(i).copy();a=cv2.imread(f'v11/mg/{i:04d}.png');b=cv2.resize(a,(1440,2560),interpolation=cv2.INTER_LANCZOS4).astype(f32);b=b+.35*(b-G(b,2.2));x[...,:3]=np.uint8(np.clip(.8*b+.2*x[...,:3],0,255))
    if i==157:                                                                     # half fingers at the edge of the clip, and the gap between the knees
        q=np.zeros(x.shape[:2],np.uint8);k=lambda p:np.int32([(u*4/3,v*4/3) for u,v in p]);cv2.fillPoly(q,[k([(1000,940),(1046,1075),(1062,1130),(1078,1200),(1090,1200),(1090,940)])],255);x[...,3]=np.uint8(x[...,3]*(1-G(q.astype(f32)/255,2.)))
        q[:]=0;cv2.fillPoly(q,[k([(505,1860),(595,1860),(595,1925),(505,1925)])],255);w=G(q.astype(f32)/255,3.)[...,None];x[...,:3]=np.uint8(x[...,:3]*(1-w)+w*8);x[...,3]=np.maximum(x[...,3],np.uint8(w[...,0]*255))
    return x
e11.tex=tex
def ink(F,x0=0):
    "printed look: fine slanted dots in the middle greys and paper grain"
    l=F.mean(2);sat=F.max(2)-F.min(2);x,y=wx(),wy();p=5.;u,v=(x+y)*.7071/p,(x-y)*.7071/p;d=.5+.25*(np.cos(2*np.pi*u)+np.cos(2*np.pi*v));k=np.clip(1-np.abs(l-.38)/.36,0,1)*(sat<.12);F+=((d-.5)*.20*k)[...,None]
    c=np.clip((l-.04)/.92,0,1);c2=c*c*(3-2*c);F+=((c2-c)*.42*(sat<.12))[...,None]
    g=np.random.default_rng(5).normal(size=(H//3,W//3)).astype(f32);F+=(cv2.resize(g,(W,H))*.035*np.clip(1.15-l,0,1))[...,None];return F
def L():C.z=2.;C.x=0.;C.y=0.                                                      # the picture is laid out in 1080 x 1920
def bg():
    y=wy();x=wx();F=full(WHT*1.02);F*=(1-.16*np.clip((y-1350)/700,0,1)**1.5)[...,None];return F
def title(F,cx,cy,wid,txt='Gangsta',ang=-.05,col=RED,out=15):
    "red letters with a black side, cut out like a sticker"
    w=word(txt,False,900);s=wid/(w['w']-60);k=int(out/s);p=np.pad(w['m'],k*3);e=cv2.dilate(np.uint8(p*255),cv2.getStructuringElement(2,(2*k+1,2*k+1)));e2=e.copy()
    d=int(15/s)
    for i in range(0,d,6):e2=np.maximum(e2,np.roll(e,(i,int(i*.5)),(0,1)))
    e=G(e2.astype(f32)/255,2.);M=mat(cx,cy,s,s,ang,p.shape[1],p.shape[0]);sh=np.zeros((H,W),f32);r=warp(e,mat(cx+10,cy+26,s,s,ang,p.shape[1],p.shape[0]))
    if r:sh[r[1]]=r[0]
    F*=(1-.45*G(cv2.resize(sh,(W//4,H//4)),6).repeat(4,0).repeat(4,1))[...,None];stamp(F,e,M,WHT*1.0)
    for i in range(15,0,-1):stamp(F,w['m'],mat(cx+i*.5,cy+i,s,s,ang,w['w'],w['h']),BLK)
    stamp(F,w['c'],mat(cx,cy,s,s,ang,w['w'],w['h']),col)
def brand(F,cx,cy,wid,col=BLK):
    m,px,py,r,w,h=once('name',name);s=wid/w;stamp(F,m,mat(cx,cy,s,s,0,w,h),col);sun(F,cx+(px-w/2)*s,cy+(py-h/2)*s,r*s*1.2,2)
def plate(F,cx,cy,wid,dark=True):
    "the name on a strip of black tape"
    tape(F,cx,cy,wid,-.05,'',dark=dark);m,px,py,r,w,h=once('name',name);s=wid*.74/w;stamp(F,m,mat(cx,cy,s,s,-.05,w,h),WHT);a=-.05;x,y=(px-w/2)*s,(py-h/2)*s;sun(F,cx+x*math.cos(a)-y*math.sin(a),cy+x*math.sin(a)+y*math.cos(a),r*s*1.25,2) if dark else stamp(F,disc(cx+x*math.cos(a)-y*math.sin(a),cy+x*math.sin(a)+y*math.cos(a),r*s*1.25,2),np.eye(2,3),BLK)
def fin(F,n,out):
    F=ink(F);C.z=1.;C.x=C.y=0;I=post(F,n);cv2.imwrite(out,cv2.resize(I,(1080,1920),interpolation=cv2.INTER_AREA));L()
def three():
    "three separate cards in the white room, the red sun behind them"
    L();x,y=wx(),wy();sl=.030;B=bg();sun(B,540,560,500);bot=1610;P=[]
    F=full(WHT);shot(F,1,1.9,1.16,222-1.16*350,300,rim=0,rk=.15,shade=.1,i=PI[0]);P.append((F,48,352,300))
    F=full(RED*1.02);F*=(1-.25*np.clip((y-900)/900,0,1))[...,None];shot(F,3,6.4,1.22,556-1.22*298,330-1.22*285,rim=0,fl=0,fr=0,rk=.12,shade=.1,i=PI[1]);F=np.where((y>1540)[...,None],BLK,F).astype(f32);P.append((F,370,710,215))
    F=full(WHT);pic(F,'ezA',902,1000,1230);P.append((F,728,1032,300))
    d=lambda x0,x1,t0,g:np.clip(np.minimum(np.minimum(x-(x0+(960-y)*sl)+g,(x1+(960-y)*sl)-x+g),np.minimum(y-t0+g,bot-y+g))*2+.5,0,1)
    for F,x0,x1,t0 in P:
        a=d(x0,x1,t0,9);h=np.roll(a,(36,14),(0,1));h=cv2.resize(G(cv2.resize(h,(W//4,H//4)),7),(W,H))[...,None];B=B*(1-.45*h);B=B*(1-a[...,None])+a[...,None]*WHT*1.03
        k=np.clip((y-950)/600,0,1)[...,None]**1.2*.70;F=F*(1-k)+k*BLK;a=d(x0,x1,t0,0)[...,None];B=B*(1-a)+F*a
    title(B,540,1215,980);plate(B,540,1490,600,False);fin(B,1,'cov/A.png')
def pac(i,out,strip,text=False):
    L();F=bg();sun(F,540,640 if not strip else 700,470);shot(F,3,6.4,1.5,0,0,rim=0,fl=0,fr=0,rk=.12,shade=.1,i=i)
    k=np.clip((wy()-1250)/600,0,1)[...,None]**1.3*.6;F=F*(1-k)+k*BLK
    if strip:tape(F,.5*(eyes(i)[0]+365)*1.5,eyes(i)[1]*1.5,680,-.055,'Gangsta');plate(F,540,1610,620)
    elif text:title(F,540,1380,1000)
    fin(F,2,out)
PI=(48,157,372)
if __name__=='__main__':
    for a in sys.argv[1:]:
        if a=='A':three()
        if a=='B':pac(157,'cov/B.png',False)
        if a=='C':pac(134,'cov/C.jpg',True)
