"Gangsta v18: photographs for Ice Cube, sharp at full size"
import sys;sys.path[:0]=['g6','g7']
_w=open('g7/movie.py').read();exec(_w[:_w.index('MB=((')].replace('g7/main.mp4','g8/main.mp4').replace("dict(cA=.62,cD=.74)","dict(cA=.62,cD=.74,cE=.76)"))
LU,LV,LX_,LY_=940.,668.,1196.,352.
def lensp():return LX_,LY_
def s1(t,words=True):
    F=rroom();s=.80*(1+.030*(t-1.5)+.012*bt(t))
    if words:write(F,'W10_',345,560,600,t,1.50,2.34,col=WHT,side=BLK,depth=14);line(F,[('W11_',2.38)],215,190,270,t,3.7,col=WHT);write(F,'W1_',335,420,540,t,2.56,3.7,col=WHT,side=BLK,depth=10);line(F,[('W12_',2.80)],470,640,210,t,3.7,col=WHT)
    shadow(F,'cA',s,LU,LV,LX_,LY_,-24,22,.42);T=F.copy();foto(T,'cA',s,LU,LV,LX_,LY_);k=1-.72*np.clip((wy()-720)/260,0,1)**1.2*np.clip((T-F).std(2)*0+1,0,1);d=(np.abs(T-F).max(2)>.02);k=np.where(d,k,1.);k=cv2.blur(k.astype(f32),(5,5));F[:]=T*k[...,None]
    if words:write(F,"W13_'",800,925,1480,t,2.94,3.7,col=WHT,side=BLK,depth=13)
    return F
fn(_y,'glass',('u=u*u*(3-2*u);u=u**1.25','u=tz(u)**1.10'),('Zm=16.','Zm=21.'),('(112*z)','(74*z)'),('(66*z)','(40*z)'))
def s2(t,words=True):
    "black, and his face comes out of it"
    r=np.hypot((wx()-930)/1.15,wy()-430);p=.34+.12*bt(t,5.);F=full(A([.030,.026,.030],f32))+(np.exp(-(r/600)**2)*p)[...,None]*RED;li=ss(3.30,3.80,t)
    P=npy('cE');h,w=P.shape[:2];im=once('cErim',lambda:np.dstack([P[...,0],P[...,1],np.clip(P[...,1]-cv2.warpAffine(G(P[...,1],20),f32([[1,0,-26],[0,1,14]]),(w,h),borderMode=cv2.BORDER_REPLICATE),0,1)]).astype(f32))
    s=.505*(1+.050*(t-3.4)+.012*bt(t));u,v=1000,40;X,Y=930,2;q=warp(im,mat(X+(w/2-u)*s,Y+(h/2-v)*s,s,s,0,w,h))
    if q:
        q,S=q;x=(gx_[S]-C.x)/C.z;y=(gy_[S]-C.y)/C.z;l=np.exp(-(np.hypot((x-930)/640,(y-420)/600))**3);e=np.minimum(x-(X-u*s),X+(w-u)*s-x);a=np.clip(q[...,1],0,1)*np.clip(e/170,0,1)**.8;c=(q[...,0]*(.04+1.02*l)*(.30+.70*li))[...,None]*WHT+(np.clip(q[...,2],0,1)*np.clip((800-y)/300,0,1)*(.7+.3*li))[...,None]*RED*.8;F[S]=F[S]*(1-a[...,None])+c*a[...,None]
    y=np.clip((wy()-720)/400,0,1)[...,None];F*=1-.60*y
    if words:line(F,[('W25_',3.98),('get?',4.12)],1610,300,400,t,4.42,col=WHT);hello(F,t)
    return F
def thanks(F,t):write(F,'W14_',930,885,1240,t,3.70,4.36,col=RED,side=WHT,depth=5)
panel_=panel
def panel(kind,t):
    if kind[0]!=1:return panel_(kind,t)
    F=rroom();q=t-kind[2];s=.415*(1+.05*q+.03*bt(t,7.));shadow(F,'cE',s,940,900,960,430,-14,14,.4);foto(F,'cE',s,940,900,960,430);return F
exec(_w[_w.index('MB=(('):].replace('g7/','g8/'))
