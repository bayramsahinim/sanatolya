import sys;sys.path.insert(0,'.')
import cv2,numpy as np
from isn import isnet
rs=np.random.RandomState(4);G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
IV=np.float32([205,226,236])/255;BK=np.float32([16,15,17])/255;OR=np.float32([22,104,232])/255   # BGR ivory / ink / sodium orange
def nz(h,w,s,seed):r=np.random.RandomState(seed);n=cv2.resize(r.rand(max(2,int(h/s)+2),max(2,int(w/s)+2)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);return n
def fbm(h,w,seed,s0=400):return sum(nz(h,w,s0/2**k,seed+k)*.5**k for k in range(7))/1.98
def crease(h,w,seed,n=9):
    "folds and paste wrinkles: height map"
    r=np.random.RandomState(seed);y,x=np.mgrid[:h,:w].astype(np.float32);H=(fbm(h,w,seed+50,260)-.5)*.9
    for _ in range(n):
        a=r.rand()*np.pi;d=(x-r.rand()*w)*np.cos(a)+(y-r.rand()*h)*np.sin(a)+30*(nz(h,w,170,r.randint(9999))-.5);H+=r.uniform(.2,.6)*np.exp(-np.abs(d)/r.uniform(3,9))*(nz(h,w,220,r.randint(9999))>.45)
    for c in(.5,):H-=.5*np.exp(-np.abs(y-h*c)/4)+.5*np.exp(-np.abs(x-w*.5)/4)
    return H
def halft(l,c=7.,a=.6,mix=.62):
    "l 0..1 luminance -> print: dots over continuous tone, so the face stays the photo"
    h,w=l.shape;y,x=np.mgrid[:h,:w].astype(np.float32);u=(x*np.cos(a)+y*np.sin(a))*np.pi/c;v=(-x*np.sin(a)+y*np.cos(a))*np.pi/c;s=(np.cos(u)*np.cos(v)+1)/2
    d=1/(1+np.exp(-(l-s*.92-.04)*14));return np.clip(mix*d+(1-mix)*l,0,1)
def edge(h,w,seed,rough=9,white=7):
    "hand-torn sheet: alpha and the white fibre rim"
    y,x=np.mgrid[:h,:w].astype(np.float32);j=lambda n,L,s:cv2.resize((np.random.RandomState(s).rand(1,int(L/n)+2)).astype(np.float32),(L,1),interpolation=cv2.INTER_LINEAR)[0]
    f=lambda L,s:rough*(.6*j(90,L,s)+.3*j(18,L,s+1)+.25*j(5,L,s+2));t,b,l,r=f(w,seed),f(w,seed+9),f(h,seed+18),f(h,seed+27)
    d=np.minimum(np.minimum(y-t[None],h-1-y-b[None]),np.minimum(x-l[:,None],w-1-x-r[:,None]));return np.clip(d,0,1),np.clip((white*(.5+nz(h,w,14,seed+5))-d)/2,0,1)
def bw(p,crop,H,gam=1.,lo=2,hi=98.5):
    i=cv2.imread(p);h,w=i.shape[:2];x0,y0,x1,y1=crop;i=i[int(y0*h):int(y1*h),int(x0*w):int(x1*w)];s=H/i.shape[0]
    i=cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC);l=(i@np.float32([.12,.55,.33])/255).astype(np.float32);m=np.clip((isnet(np.uint8(i))-.4)*4+.5,0,1).astype(np.float32)
    c,lb,st,_=cv2.connectedComponentsWithStats(np.uint8(m>.5));m*=cv2.dilate(np.uint8(lb==1+st[1:,4].argmax()),np.ones((7,7)))
    a,b=np.percentile(l[m>.7],[lo,hi]);l=np.clip((l-a)/(b-a),0,1)**gam;q=cv2.createCLAHE(1.8,(6,6)).apply(np.uint8(l*255)).astype(np.float32)/255;l=.55*l+.45*q;return np.clip(l+.5*(l-G(l,3)),0,1),m
def poster(name,src,crop,W,H,ph,ox,oy,bg=IV,ink=BK,line=IV,seed=1,gam=1.,sh=(-34,10)):
    "photo cut-out on a flat field, thick cut line and an offset ink shadow like a silkscreen poster"
    l,m=bw(src,crop,ph,gam);P=np.empty((H,W,3),np.float32);P[:]=bg;P*=(.93+.14*fbm(H,W,seed+3,90))[...,None]
    A=np.zeros((H,W),np.float32);L=np.zeros((H,W),np.float32);h,w=l.shape;x0,y0=int(ox),int(oy);ya,xa=max(0,-y0),max(0,-x0);yb,xb=min(h,H-y0),min(w,W-x0)
    A[y0+ya:y0+yb,x0+xa:x0+xb]=m[ya:yb,xa:xb];L[y0+ya:y0+yb,x0+xa:x0+xb]=l[ya:yb,xa:xb]
    out=cv2.dilate(A,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(27,27)));s=cv2.warpAffine(cv2.dilate(A,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41))),np.float32([[1,0,sh[0]],[0,1,sh[1]]]),(W,H))
    P=P*(1-s[...,None])+ink*s[...,None];P=P*(1-out[...,None])+line*out[...,None];pr=halft(L)[...,None];P=P*(1-A[...,None])+(ink*(1-pr)+np.float32([222,234,240])/255*pr)*A[...,None]
    save(name,P,seed)
def save(name,P,seed,rough=10,wear=.5,al=None):
    H,W=P.shape[:2];a,rim=edge(H,W,seed,rough);C=crease(H,W,seed);n=fbm(H,W,seed+80,120);sc=np.clip((nz(H,W,3,seed+7)*.5+n*.8-.86)*9,0,1)*wear   # rubbed-off ink
    P=P*(1-sc[...,None])+np.float32([214,226,232])/255*sc[...,None];P=P*(1+.16*(G(C,1.5)-G(C,9)))[...,None]*(.86+.22*fbm(H,W,seed+90,500))[...,None];P=P*(1-rim[...,None])+np.float32([226,236,240])/255*rim[...,None]
    if al is not None:a=a*al
    cv2.imwrite(f'b/p/{name}.png',np.dstack([np.clip(P,0,1)*255,a*255]).astype(np.uint8));c=(C-C.min())/(C.max()-C.min());cv2.imwrite(f'b/p/{name}_h.png',np.uint16(c*65535))
if __name__=='__main__':
    import os;os.makedirs('b/p',exist_ok=True)
    poster('hero','v3/p/cube_28.jpg',(.10,0,1,1),1500,1640,1650,-150,-6,bg=OR,seed=11)
    poster('mic','v2/kb11.png',(0,.08,1,.80),1100,1500,1420,-90,120,bg=IV,line=IV,seed=21,sh=(30,16))
    poster('down','v2/kb10.png',(0,0,.93,.74),1100,1500,1440,-60,110,bg=BK*1.2,ink=OR,seed=31,gam=.85)
    poster('chain','v3/p/cube_44.jpg',(.05,.03,.98,.52),1100,1500,1290,-640,290,bg=IV,ink=OR,seed=41)
    poster('mic2','v2/kb11.png',(0,.08,1,.60),1100,1500,1620,-520,0,bg=OR,line=IV,seed=61,sh=(-30,16))
    poster('front','v2/kb2.png',(.04,0,1,.70),1100,1500,1520,-170,-4,bg=BK*1.2,ink=BK,seed=71,sh=(-30,16)) if 0 else None
    poster('hero2','v3/p/cube_28.jpg',(.10,0,.95,.92),1100,1500,1500,-330,-6,bg=IV,line=IV,seed=62)
    poster('chain2','v3/p/cube_44.jpg',(.05,.03,.98,.52),1100,1500,1700,-960,40,bg=BK*1.2,ink=BK,seed=63)
    poster('hand','v3/p/cube_28.jpg',(.0,.22,.62,.92),1100,1500,1150,-60,180,bg=OR,line=IV,seed=64)
    for n,(c,sd) in dict(pl1=(OR,81),pl2=(IV,82),pl3=(BK*1.3,83)).items():
        P=np.empty((1500,1100,3),np.float32);P[:]=c;P*=(.9+.2*fbm(1500,1100,sd,90))[...,None]
        y,x=np.mgrid[:1500,:1100]
        if n=='pl1':k=(((x+y)//110)%2==0)&(y>900);P[k]=BK
        if n=='pl2':q=halft(np.clip((y/1500.)*1.1-.1,0,1).astype(np.float32),26.,.6,1.);P=P*q[...,None]+BK*(1-q[...,None])
        if n=='pl3':d=np.hypot(x-560,y-700);P[(d<380)]=OR;P[(d<90)]=BK
        save(n,P,sd)
    # painted portrait on the wall: tight crop, long brushed fade at the borders
    i=cv2.imread('v2/kb2.png');h,w=i.shape[:2];i=i[int(.02*h):int(.60*h),int(.05*w):];S=2200/i.shape[0];i=cv2.resize(i,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC);l=(i@np.float32([.12,.55,.33])/255).astype(np.float32);print(l.shape)
    a,b=np.percentile(l,[3,97]);l=np.clip((l-a)/(b-a),0,1);q=cv2.createCLAHE(2.,(6,6)).apply(np.uint8(l*255)).astype(np.float32)/255;l=np.clip(.5*l+.5*q,0,1)**1.05
    H,W=l.shape;p=halft(l,11.,.6,.5);wall=fbm(H,W,5,200);st=cv2.resize(np.random.RandomState(3).rand(H//10,6).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
    x=np.linspace(0,1,W)[None];y=np.linspace(0,1,H)[:,None];al=np.clip(np.minimum(x,1-x)/.10+(st-.6)*1.3,0,1)*np.clip(np.minimum(y+.1,1-y)/.08+(st-.6),0,1)
    wx,wy=np.meshgrid(np.linspace(-1,1,W),np.linspace(-1,1,H));pc=np.exp(-((wx/.62)**2+(wy/.75)**2)**2);worn=np.clip((wall-.33+.35*pc)*9,0,1);C=(np.float32([14,14,17])/255)*(1-p[...,None])+np.float32([200,220,230])/255*p[...,None];cv2.imwrite('b/p/mural.png',np.dstack([C*255,al*worn*255]).astype(np.uint8))
    # lettering
    from PIL import Image,ImageDraw,ImageFont
    def mask(t,f,size,pad=60,sx=1.):
        F=ImageFont.truetype(f,size);b=F.getbbox(t);im=Image.new('L',(b[2]-b[0]+2*pad,b[3]-b[1]+2*pad));ImageDraw.Draw(im).text((pad-b[0],pad-b[1]),t,font=F,fill=255);a=np.array(im).astype(np.float32)/255
        return cv2.resize(a,None,fx=sx,fy=1) if sx!=1 else a
    BB='fonts/bebas-neue.ttf';AN='fonts/Anton-Regular.ttf'
    def strip(n,t,bg,fg,sd,size=300):
        m=mask(t,BB,size,70);h,w=m.shape;P=np.empty((h,w,3),np.float32);P[:]=bg;P*=(.93+.14*fbm(h,w,sd,80))[...,None];P=P*(1-m[...,None])+fg*m[...,None];save(n,P,sd,16,.35)
    strip('s_istarted','I STARTED',BK*1.2,IV,101);strip('s_and','AND',IV,BK,102);strip('s_this','THIS',BK*1.2,IV,103);strip('s_isthe','IS THE',IV,BK,104)
    def letter(n,ch,sd,fill=IV,size=760):
        m=mask(ch,AN,size,50);h,w=m.shape;dx=(fbm(h,w,sd,60)-.5)*15;dy=(fbm(h,w,sd+9,60)-.5)*15;y,x=np.mgrid[:h,:w].astype(np.float32);m=cv2.remap(m,x+dx.astype(np.float32),y+dy.astype(np.float32),1)
        g=cv2.dilate(m,np.ones((9,9)));P=np.empty((h,w,3),np.float32);P[:]=fill;P*=(.90+.2*fbm(h,w,sd,70))[...,None];sc=np.clip((nz(h,w,3,sd)*.5+fbm(h,w,sd+4,90)*.8-.88)*9,0,1)*.7;P=P*(1-sc[...,None])+BK*2*sc[...,None]
        rim=np.clip(g-m,0,1);P=P*(1-rim[...,None])+np.float32([235,242,245])/255*rim[...,None];cv2.imwrite(f'b/p/{n}.png',np.dstack([np.clip(P,0,1)*255,g*255]).astype(np.uint8));c=crease(h,w,sd,4);cv2.imwrite(f'b/p/{n}_h.png',np.uint16((c-c.min())/np.ptp(c)*65535))
    for k,c in enumerate('THIS'):letter(f'a{k}',c,200+k)
    for k,c in enumerate('THANKS'):letter(f'b{k}',c,300+k)
    def brush(n,t,col,sd,size=520):
        m=mask(t,'fonts/protest-revolution.ttf',size,80);h,w=m.shape;m=m*np.clip((nz(h,w,4,sd)*.4+fbm(h,w,sd,60)-.30)*8,0,1);P=np.empty((h,w,3),np.float32);P[:]=col;cv2.imwrite(f'b/p/{n}.png',np.dstack([P*255*(.85+.3*fbm(h,w,sd+2,50))[...,None],m*255]).clip(0,255).astype(np.uint8));print(n,w,h)
    brush('iget','I GET?',OR*1.05,401)

    # roller swath under the chrome word and the bar that hides the missing word
    def swath(n,w,h,sd,c=BK):
        st=cv2.resize(np.random.RandomState(sd).rand(h//7,3).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);x=np.linspace(0,1,w)[None];y=np.linspace(0,1,h)[:,None];a=np.clip((np.minimum(x,1-x)/.07+(st-.75)*1.8)*4,0,1)*np.clip((np.minimum(y,1-y)/.05+(nz(h,w,60,sd)-.7))*4,0,1)*np.clip((nz(h,w,5,sd+1)*.35+st*.5-.02)*9,0,1);P=np.empty((h,w,3),np.float32);P[:]=c*255;cv2.imwrite(f'b/p/{n}.png',np.dstack([P,a*255]).astype(np.uint8))
    swath('sw1',2400,760,501);swath('sw2',1500,330,502);swath('sw3',1900,640,503)
    R=lambda n:(lambda q:cv2.resize(np.uint8(q[...,:3]*(q[...,3:]/255.)+110*(1-q[...,3:]/255.)),(int(q.shape[1]*420/q.shape[0]),420)))(cv2.imread(f'b/p/{n}.png',-1))
    a=np.hstack([R(n) for n in('hero','mic','down','chain','mic2','pl1','pl2','pl3','mural')]);b=np.hstack([R(n) for n in('s_istarted','a0','a1','a2','a3','s_and','s_isthe')]);c=np.hstack([R(n) for n in('b0','b1','b2','b3','b4','b5','iget','sw2')]);W=max(q.shape[1] for q in(a,b,c));cv2.imwrite('b/b.jpg',np.vstack([cv2.copyMakeBorder(q,0,0,0,W-q.shape[1],0) for q in(a,b,c)]))
