"West Side / Ride / Tonight / oh Yeah: horizon -> sun -> wire wheel -> night road -> headlight -> loudspeaker"
import sys,math,numpy as np,cv2
from PIL import Image,ImageDraw
m_=sys.modules.get('__main__');M9=m_ if hasattr(m_,'portrait') else __import__('mix9')
def __getattr__(k):return getattr(M9,k)
W,H=1920,1080;f32=np.float32;A=np.asarray;HORZ=752.
once,ss,cl,mix,G,quad,Tex,put,bt,gx_,gy_,Clip_,rgba,load,wd=[getattr(M9,k) for k in'once ss cl mix G quad Tex put bt gx_ gy_ Clip_ rgba load wd'.split()] if hasattr(M9,'wd') else [None]*15
RED=A([.10,.07,1.],f32);WHT=A([1.,.97,.96],f32);CC=A([0,0,2.]);MM=np.stack([A([1.,0,0]),A([0,1.,0]),A([0,0,-1.])]);Z=2/1700.;UPV=A([0,-1.,0]);UPR=A([1.,0,0]);ZN=A([0,0,1.])
rg=np.random.default_rng(11)
def say(F,k,cx,by,wid,u,op=1.,refl=0.,zoom=1.,ox=960,oy=540,**q):
    cx,by,wid=ox+(cx-ox)*zoom,oy+(by-oy)*zoom,wid*zoom;B=A([(cx-960)*Z,(by-540)*Z,0.])
    if refl>0:
        w=wd(k,q.get('txt'),q.get('g',False));s=wid*Z/(w['w']-2*w['p']);im=w['f'].get(3);h=im.shape[0];im=im*np.linspace(0,1,h,dtype=f32)[:,None,None]**1.6
        if u<1:im=im*M9.reveal(im.shape[1],0,u)[None,:,None]
        quad(F,im,CC,MM,B+A([0,(w['h']/2-w['p'])*s,0]),UPR*w['w']*s,A([0,-1.,0])*w['h']*s,op*refl)
    put(F,k,CC,MM,B,wid*Z,UPV,UPR,ZN,u,op,depth=.035,glow=1.5,**q)
def paste(F,im,cx,cy,s,ang=0.,op=1.,add=False,gain=1.,sx=1.,shear=0.):
    "im: premultiplied picture; s: px per texture px"
    h,w=im.shape[:2]
    while s<.5:im=cv2.resize(im,(w//2,h//2),interpolation=cv2.INTER_AREA);s*=w/(w//2);h,w=im.shape[:2]
    c,n=math.cos(ang)*s,math.sin(ang)*s;m=np.array([[c*sx,-n+shear*s,0],[n*sx,c,0]],float);m[:,2]=[cx-m[0,0]*w/2-m[0,1]*h/2,cy-m[1,0]*w/2-m[1,1]*h/2];p=m@A([[0,w,w,0],[0,0,h,h],[1,1,1,1]]);x0,y0=np.maximum(0,np.floor(p.min(1)).astype(int));x1,y1=np.minimum([W,H],np.ceil(p.max(1)).astype(int)+1)
    if x1<=x0 or y1<=y0:return
    m[:,2]-=[x0,y0];r=cv2.warpAffine(im,m,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR)*op;S=F[y0:y1,x0:x1]
    if add:S+=r[...,:3]*gain
    else:S[:]=S*(1-r[...,3:])+r[...,:3]*gain
# ---------- palms
def palm(seed,hh=1500):
    r=np.random.default_rng(seed);w=1300;k=2;im=Image.new('L',(w*k,hh*k),0);d=ImageDraw.Draw(im);bx,tx=650+r.uniform(-60,60),650+r.uniform(-30,30);top=330;bend=r.uniform(-90,90)
    u=np.linspace(0,1,160);X=bx+(tx-bx)*u+bend*np.sin(u*np.pi);Y=hh+(top-hh)*u;wd_=17-8*u+9*np.exp(-u*14)+1.4*np.sin(u*230)
    d.polygon([(float(a-b)*k,float(c)*k) for a,b,c in zip(X,wd_,Y)]+[(float(a+b)*k,float(c)*k) for a,b,c in zip(X[::-1],wd_[::-1],Y[::-1])],fill=255);d.ellipse([(tx-20)*k,(top-16)*k,(tx+20)*k,(top+30)*k],fill=255)
    n=17
    for i in range(n):
        a=math.radians(mix(-28,208,i/(n-1))+r.uniform(-6,6));L=r.uniform(300,390);vx,vy=math.cos(a),-math.sin(a);dr=r.uniform(190,300)*(.55+.45*abs(vx));q=np.linspace(0,1,60);fx=tx+vx*L*q;fy=top+vy*L*.80*q+dr*q**2.2;pts=[(float(a_)*k,float(b_)*k) for a_,b_ in zip(fx,fy)];d.line(pts,fill=255,width=7,joint='curve')
        for j in range(4,60):
            t_=A([fx[j]-fx[j-1],fy[j]-fy[j-1]]);t_/=np.hypot(*t_);ll=(1-abs(q[j]-.42)*1.25)*105+12;ll*=r.uniform(.85,1.1)
            for s_ in(-1,1):
                nx,ny=-t_[1]*s_,t_[0]*s_;ex,ey=fx[j]+(nx*.55+t_[0]*.75)*ll,fy[j]+(ny*.55+t_[1]*.75)*ll+ll*.38;d.line([(fx[j]*k,fy[j]*k),(ex*k,ey*k)],fill=255,width=5)
    a=np.asarray(im.resize((w,hh),Image.LANCZOS)).astype(f32)/255;rim=np.clip(a-G(a,3.),0,1)*1.1;o=np.zeros((hh,w,4),f32);o[...,3]=a;o[...,:3]=(rim*a)[...,None]*RED*.55+a[...,None]*A([.006,.004,.012],f32);return o
def palms(F,layer,dx,rise,t):
    # layer: list of (x, height on screen, foot y, seed)
    P=once('palms',lambda:[palm(k) for k in(3,8,14,21)])
    for i,(x,h,y,k,par,span) in enumerate(layer):
        x=(x-dx*par+span/2)%span-span/2+960;s=h/1500;y=y+(1-rise)*h*1.15
        if -h<x<W+h:paste(F,P[k],x,y-h/2,s,0,1.,shear=.012*math.sin(t*1.7+i*1.3))
FAR=[(x,h,HORZ+4,k,.10,2300) for x,h,k in((-1010,150,0),(-900,190,1),(-610,140,2),(-520,175,3),(380,170,1),(470,140,0),(760,185,2),(1010,150,3))]
MIDP=[(-800,600,HORZ+70,1,.34,2700),(640,560,HORZ+60,3,.34,2700),(1180,640,HORZ+80,0,.34,2700)]
NEAR=[(-900,1230,1230,2,1.,3900),(930,1330,1260,0,1.,3900),(2300,1250,1240,1,1.,3900)]
# ---------- wire wheel
def wheel():
    N=2000;c=N/2;k=2;im=np.zeros((N,N),np.uint8);sh=np.zeros((N,N),np.uint8);R=c*.965
    def P(r,a):return(int((c+r*math.cos(a))*256),int((c+r*math.sin(a))*256))
    lay=[]
    for q,(n,off,r0,w) in enumerate(((36,.36,.17,7),(36,-.36,.17,7),(24,.20,.11,8),(24,-.20,.11,8))):
        z=np.zeros((N,N),np.uint8)
        for i in range(n):a=2*math.pi*(i+.25*q)/n;cv2.line(z,P(r0*c,a+off*2.2),P(.86*c,a),255,w,cv2.LINE_AA,8)
        lay.append(z.astype(f32)/255)
    y,x=np.mgrid[0:N,0:N].astype(f32);x=(x-c)/c;y=(y-c)/c;r=np.hypot(x,y);th=np.arctan2(y,x);sp=np.zeros((N,N),f32);al=np.zeros((N,N),f32)
    for q,l in enumerate(lay):b=(.42,.60,.80,1.)[q];d_=np.clip(G(l,5)*.7,0,1);sp=sp*(1-d_);sp=sp*(1-l)+l*b;al=np.maximum(al,l)
    def ring(a,b,s=.004):return np.clip((r-a)/s,0,1)*np.clip((b-r)/s,0,1)
    li=.55+.45*np.cos(2*th+1.1)*np.cos(th*1.-.4)
    rim=ring(.845,.965);pr=np.sin((r-.845)/.12*np.pi);v=.18+.95*np.clip(pr,0,1)**3*(.35+.65*np.abs(np.cos(th*1.5+.6))**3)+.5*ring(.945,.962)
    o=np.zeros((N,N,4),f32);a=np.maximum(al,rim);val=sp*(1-rim)+rim*v
    hub=ring(-1,.155);hv=.22+.75*np.clip(1-np.abs(r-.12)/.025,0,1)+.5*np.clip(np.cos(th*2+.8),0,1)**6*(r<.10);w3=np.zeros((N,N),f32)
    for i in range(3):
        a_=2*math.pi*i/3;u=x*math.cos(a_)+y*math.sin(a_);vv=-x*math.sin(a_)+y*math.cos(a_);w3=np.maximum(w3,np.clip((.040-.10*np.clip(u,0,1)-np.abs(vv))/.004,0,1)*np.clip(u/.02,0,1)*np.clip((.235-u)/.004,0,1))
    val=val*(1-hub)+hub*hv;a=np.maximum(a,hub);gsh=G(w3,8);val=val*(1-gsh*.6);val=val*(1-w3)+w3*(.70+.35*np.clip(y*4+.3,-1,1));a=np.maximum(a,w3);o[...,:3]=(val*a)[...,None]*A([.98,.96,.98],f32);o[...,3]=a;return o
def tyre():
    N=1300;c=N/2;y,x=np.mgrid[0:N,0:N].astype(f32);x=(x-c)/c;y=(y-c)/c;r=np.hypot(x,y);th=np.arctan2(y,x);a=np.clip((r-.745)/.004,0,1)*np.clip((.995-r)/.004,0,1);v=.020+.05*np.exp(-((r-.94)/.03)**2)*np.clip(-np.sin(th),0,1)
    ww=np.clip((r-.79)/.004,0,1)*np.clip((.855-r)/.004,0,1);v=v*(1-ww)+ww*(.62+.30*np.clip(-np.sin(th+.5),-1,1));o=np.zeros((N,N,4),f32);o[...,3]=a;o[...,:3]=(v*a)[...,None]*WHT;return o   # whitewall
def body(cx,cy,R,t):
    "side of the car: gloss black with a chrome strip and an open arch"
    N=None;x=gx_-cx;y=gy_-cy;ra=np.hypot(x,(y+.02*R)*1.0);bot=.60*R;edge=np.maximum(-(ra-1.52*R),y-bot);a=np.clip(-edge/1.5,0,1)          # inside where negative
    h=-y/R;gl=.018+.020*np.exp(-((h-1.75)/.16)**2)
    str_=0
    for i in range(6):
        p=((i*640-2600*(t-8))%3840)-960;str_=str_+np.exp(-((gx_-p-(-y)*.5)/70)**2)
    gl=gl+str_*(.16*np.exp(-((h-1.86)/.05)**2)+.05*np.exp(-((h-1.3)/.4)**2));tr=np.exp(-((y-bot*.60)/(.018*R))**2)*(np.abs(x)>1.3*R);ar=np.exp(-((ra-1.545*R)/(.012*R))**2)*(y<bot);ch=np.clip(tr+ar,0,1);col=gl[...,None]*(WHT*.45+RED*.75)+(ch*(.45+.5*np.clip(str_,0,1)))[...,None]*WHT;return a,col
def noise():
    n=rg.normal(size=(512,512)).astype(f32);n=np.tile(n,(2,2));z=cv2.GaussianBlur(n,(0,0),sigmaX=5,sigmaY=1.1);z=z[256:768,256:768];return z/z.std()
def ground(cx,t,op):
    d=np.maximum(gy_-HORZ,0)+5;n=once('nz',noise);x=gx_-cx;u=(x/d*70+t*5)%512;v=(9000/d+t*22)%512;a=cv2.remap(n,u.astype(f32),v.astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);b=cv2.remap(n,((x/d*38-t*9)%512).astype(f32),((5200/d+t*13+90)%512).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    q=a*.6+b*.6;g=np.clip(q-.35,0,2)**1.3;w=170+d*.95;col=np.exp(-(x/w)**2);wide=np.exp(-(x/(w*3.4))**2);lum=g*(1.25*col+.26*wide)+.10*col;hot=np.clip(g*col-.75,0,1);s=(gy_>HORZ);return ((lum*(.55+.45*np.exp(-d/240)))[...,None]*RED*A([1.1,1,1],f32)+hot[...,None]*WHT*.9+A([.006,.004,.030],f32))*s[...,None]*op,s
def roadside(y0,t,v):
    "asphalt right under the car, seen from the side"
    d=np.maximum(gy_-y0,0);n=once('nz',noise);k=1+d/90;u=((gx_+v)/ (7*k)%512).astype(f32);q=cv2.remap(n,u,((d*.55)%512).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);l=.030+.018*q+.13*np.exp(-d/16);dash=np.exp(-((d-120)/11)**4)*(((gx_+v)%1150)<560);return l[...,None]*(WHT*.5+RED*.5)+dash[...,None]*WHT*.75
# ---------- night road and speaker
def road(t):
    v=once('night',lambda:Clip_('c/mk/50989.mp4'));q=.86+(t-8.55)*.56;x=(v.at(q-.02)+v.at(q+.02))/2;x=x*min(1.7,max(.6,.27/float(x.max(2).mean())));mx=x.max(2);w_=np.clip((x[...,2]-x[...,0])*2.2/(mx+.05),0,1);l=np.clip((mx-.05)*1.35,0,1.4);y=l[...,None]*((1-w_)[...,None]*WHT+w_[...,None]*RED);low=np.exp(-l*5)[...,None];y=y*(1-low*.55)+low*l[...,None]*RED*.9;return y.astype(f32)
def poster():
    x=load()['pac'].astype(f32);h,w=x.shape[:2];Hh=900;Ww=1500;s=Hh*1.06/h;y=cv2.warpAffine(x,f32([[s,0,Ww/2-w*s/2],[0,s,Hh*.05]]),(Ww,Hh),flags=cv2.INTER_AREA);yy,xx=np.mgrid[0:Hh,0:Ww].astype(f32);bg=np.exp(-(((xx-Ww/2)/620)**2+((yy-Hh*.45)/520)**2))[...,None]*RED*.95+RED*.10;ray=.5+.5*np.sign(np.sin(np.arctan2(yy-Hh*.45,xx-Ww/2)*18));bg=bg*(.72+.28*ray[...,None]);p=bg*(1-y[...,3:])+y[...,:3]*1.15;b=26;q=np.zeros((Hh+2*b,Ww+2*b,4),f32);q[...,3]=1;q[...,:3]=.9;q[b-8:-b+8,b-8:-b+8,:3]=0.02;q[b:-b,b:-b,:3]=p;return Tex(q)
def cone():
    N=1500;c=N/2;y,x=np.mgrid[0:N,0:N].astype(f32);x=(x-c)/c;y=(y-c)/c;r=np.hypot(x,y);th=np.arctan2(y,x)
    # slope of the surface along the radius, lit from upper left (white) and lower right (red)
    sl=np.zeros_like(r);sl+=np.where((r>.30)&(r<.76),-.75-.10*np.sin(r*150),0);sl+=np.where(r<=.30,(r/.30)*.95,0);u=(r-.76)/.145;sl+=np.where((u>0)&(u<1),np.cos(u*np.pi)*1.5*-1*-1,0);u2=(r-.905)/.09;sl+=np.where((u2>0)&(u2<1),np.cos(np.clip(u2,0,1)*np.pi)*.35,0)
    nx,ny=sl*np.cos(th),sl*np.sin(th);nz=1/np.sqrt(1+sl**2);nx,ny=nx*nz,ny*nz;o=np.zeros((N,N,3),f32);mat=np.where(r<.76,.40,np.where(r<.905,.22,.8))
    for (lx,ly,lz),col,g in(((-.62,-.62,.48),WHT,1.0),((.70,.55,.45),RED,1.5)):d=np.clip(nx*lx+ny*ly+nz*lz,0,1);o+=((d*.55+d**14*1.3)*mat*g)[...,None]*col
    n=G(rg.normal(size=(N,N)).astype(f32),1.2);o*=(1+.10*n[...,None]);ed=np.clip(1-np.abs(r-.76)/.012,0,1)*.7+np.clip(1-np.abs(r-.30)/.012,0,1)*.6;o*=(1-ed)[...,None]
    for i in range(8):a=2*math.pi*(i+.5)/8;q=np.hypot(x-.952*math.cos(a),y-.952*math.sin(a));o=o*(1-np.clip((.024-q)/.004,0,1))[...,None]+(np.clip((.019-q)/.004,0,1)*.35)[...,None]*WHT
    a=np.clip((.995-r)/.004,0,1);return np.dstack([o*a[...,None],a]).astype(f32)
def disc(cx,cy,R,soft=1.6):return np.clip((R-np.hypot(gx_-cx,gy_-cy))/soft+.5,0,1)
def drive(t):                                                            # distance along the coast, px of the nearest layer
    q=max(0,t-7.86);return 90*(t-7.1)+1500*q**1.7
def coast(t):
    b=bt(t);rise=ss(7.10,7.72,t);ri=ss(7.92,8.24,t);cx=mix(960,1240,ss(7.86,8.30,t));R=mix(318,292,ri)*(1+.012*b);cy=mix(HORZ+R*.92,470,ss(7.06,7.74,t));cy=mix(cy,528,ri);dx=drive(t)
    sk=np.exp(-np.maximum(HORZ-gy_,0)/300);glow=np.exp(-(np.hypot(gx_-cx,(gy_-cy))/560)**1.5);F=(sk*.40+glow*(.46+.12*b))[...,None]*RED*A([.7,.55,1.],f32)+A([.010,.006,.022],f32)
    d=disc(cx,cy,R);g=np.clip((gy_-(cy-R))/(2*R),0,1);sun=(RED*1.02+(1-g)[...,None]**2*A([.16,.16,.05],f32));sun=sun*mix(1,.62,ri);F=F*(1-d[...,None])+sun*d[...,None]
    band=np.exp(-((gy_-HORZ+26)/30)**2)*.22;F=F*(1-band[...,None])+band[...,None]*A([.012,.010,.10],f32)
    gr,s=ground(cx,t,1.);F=np.where(s[...,None],gr,F)
    palms(F,FAR,dx,ss(7.12,7.5,t),t)
    o=1-ss(7.96,8.12,t)
    say(F,'West Side',960-dx*.16,HORZ+6,1180,ss(7.42,7.74,t),o,refl=.38,light=1.05)
    palms(F,MIDP,dx,ss(7.16,7.66,t),t)
    if ri>0:                                                               # the sun gets spokes, tyre, car, road
        hop=26*math.exp(-max(0,t-8.22)*5)*math.sin(max(0,t-8.22)*17)+10*b;ty=cy+R*1.36;y0=mix(H+60,ty-14,ss(7.90,8.20,t));rd=np.clip((gy_-y0)/2,0,1)[...,None]
        F=F*(1-rd)+roadside(y0,t,dx*1.25)*rd
        a,col=body(cx,mix(cy-900,cy,ss(7.92,8.22,t))-hop,R*1.36/1.36,t);F=F*(1-a[...,None])+col*a[...,None]
        sh=np.exp(-((gy_-ty)/16)**2-((gx_-cx)/(R*1.1))**2)[...,None]*ri;F*=1-.85*sh
        ang=dx*1.25/(R*1.36);T=once('tyre',tyre);paste(F,T,cx,cy,R*1.36/650,0,ri)
        w=once('wheel',wheel);dk=disc(cx,cy,R)[...,None];F*=1-.35*ri*dk;paste(F,w,cx,cy,R/1000*1.035,ang,ri)
    return F,cx,cy,R
def west(t):
    z=ss(8.56,9.08,t);F=None
    if z<1:
        F,cx,cy,R=coast(t);palms(F,NEAR,drive(t),ss(7.2,7.8,t),t) if t<8.3 else None
        say(F,'Ride',430,1000,620,ss(8.02,8.24,t),1-ss(8.38,8.54,t),refl=0,light=1.08)
        if z>0:                                                            # into the hub: the spokes run outwards and become the lights of the road
            s=math.exp(3.3*z**1.15);zc=ss(8.56,8.86,t);px,py=mix(cx,960,zc),mix(cy,484,zc);F=cv2.warpAffine(F,f32([[s,0,px-cx*s],[0,s,py-cy*s]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            for k in((1.01,1.02,1.04) if z<.45 else (1.01,1.02,1.04,1.08,1.16)):F=.5*F+.5*cv2.warpAffine(F,f32([[k,0,960*(1-k)],[0,k,484*(1-k)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    if z>0:
        x=road(t);k=1.5*(1.02+.16*(t-8.5))*mix(.80,1,z);r=cv2.warpAffine(x,f32([[k,0,960-655*k],[0,k,484-322*k]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);r=np.clip(r+.4*(r-G(r,2)),0,1.5)*1.12
        fx,fy=960,484
        # streaks past the camera
        for i in range(26):
            a=i*2.399+.3;ph=((t*1.35+i*.617)%1);q0=30*math.exp(4.1*ph);q1=q0*(1.10+.25*ph);
            if abs(math.sin(a))<.12 or math.sin(a)>.55:continue
            p0=(int((fx+math.cos(a)*q0)*16),int((fy+math.sin(a)*q0)*16));p1=(int((fx+math.cos(a)*q1)*16),int((fy+math.sin(a)*q1)*16));cv2.line(r,p0,p1,[float(v_*(.25+.9*ph)) for v_ in(RED if i%3 else WHT)],max(1,int(1+7*ph)),cv2.LINE_AA,4)
        b0=ss(8.72,8.9,t)*(1-ss(9.86,9.95,t))
        if b0>0:                                                           # his face on a billboard we drive past
            tb=math.floor(t*30+1e-4)/30;zz=26*math.exp(-2.55*(tb-8.72)/1.0);o=once('poster',poster)
            if zz>.55:
                P=A([.62+2.5,-1.55,2-zz*1.0-.0]);
                for xo in(-.9,.9):quad(r,np.dstack([np.full((8,8,3),.03,f32),np.ones((8,8),f32)]),CC,MM,P+A([xo,1.55,-.02]),(.07,0,0),(0,1.9,0),b0)
                quad(r,o,CC,MM,P,(3.3,0,-.75),(0,2.0,0),b0,gain=.95+.25*bt(t))
        w=ss(8.62,8.98,t);F=r if F is None else F*(1-w)+r*w
    if t>8.4:say(F,'Tonight',900,985,900,ss(8.42,8.80,t),1-ss(9.42,9.62,t),zoom=1+.16*(t-8.5),ox=960,oy=484,light=1.05)
    # one headlight comes straight at us and turns out to be a loudspeaker
    h=ss(9.36,9.92,t)
    if h>0:
        R=8*math.exp(math.log(470/8)*cl((t-9.36)/.54)**1.25)*(1+.035*bt(t)*(t>9.85))*(1+.10*max(0,t-9.9));px,py=mix(985,960,h),mix(500,525,h);k=ss(9.80,9.98,t);dd=disc(px,py,R,1.6+R*.03*(1-k))[...,None];rr=np.hypot(gx_-px,gy_-py);dark=ss(9.62,9.94,t);F=F*(1-dark*.96)
        F+=(np.exp(-(rr/(R*1.25))**1.3)*(.9-.55*k)*cl(h*4))[...,None]*mix(WHT,RED,ss(9.55,9.9,t))*.75
        if k>0:
            wv=0
            for b_ in [x for x in M9.BT if 9.85<x<=t]+[9.92]:
                if t>=b_:q=t-b_;wv=wv+np.exp(-((rr-R-900*q)/(14+90*q))**2)*math.exp(-q*3.2)
            F+=np.asarray(wv*k,f32)[...,None]*RED*.8
        F=F*(1-dd)+WHT*1.15*dd
        if k>0:
            c=once('cone',cone);paste(F,c,px,py,R/750,0,k);pu=.55*bt(t);paste(F,c[525:975,525:975]*(np.hypot(*(np.mgrid[0:450,0:450]-225.))<224)[...,None],px,py,R/750*(1+.10*pu),0,k)
        say(F,'oh',500,440,250,ss(9.88,10.0,t),1,g='w');say(F,'Yeah',1010,660,800,ss(9.98,10.22,t),1,zoom=1+.05*bt(t),light=1.08)
    return F
