"black and white everywhere; only the bodywork inside the outline of the cars is red, in one piece"
import cv2,numpy as np
f32=np.float32;G=lambda x,s:cv2.GaussianBlur(x,(0,0),s);RED=np.array([.085,.045,.90],f32)
P=dict( # warm hue up to, least colour, least light, gamma, is it night
 A=(56,.24,.42,.05,.72,1),F=(52,.38,.58,.10,.85,0),C=(46,.36,.56,.035,.85,0),D=(20,.24,.44,.03,.72,1),K=(56,.26,.44,.05,.72,1),G=(-1,1,1,1,.72,1),H=(-1,1,1,1,.72,1))
def guide(I,p,r,e):
    b=lambda x:cv2.blur(x,(2*r+1,2*r+1));mI,mp=b(I),b(p);a=(b(I*p)-mI*mp)/(b(I*I)-mI*mI+e);c=mp-a*mI;return b(a)*I+b(c)
def white(x,n):
    l=x.astype(f32)/255@f32([.18,.50,.32]);return float(np.clip(np.percentile(l[::4,::4],99.3),.30,.88))
def paint(x,car,k,w,lim=None,sat=None):
    H0,S0,S1,V0,gm,night=P[k];pale=0.;S0,S1,pale=sat[:3] if sat else (S0,S1,0.);r0,r1,V0,hw=sat[3:7] if sat and len(sat)>3 else (.15,.42,V0,24.);q=x.astype(f32)/255;l=q@f32([.18,.50,.32]);g=np.clip((l-.03)/(w*1.02),0,1)**gm;g=.4*g+.6*g*g*(3-2*g);out=g[...,None]*f32([1.,.985,.985])
    if H0<0:return out,None
    h,wd=l.shape;c=cv2.resize(car,(wd,h),interpolation=cv2.INTER_CUBIC).astype(f32)/255;c=np.clip(G(cv2.dilate(c,np.ones((9,9))),3.)*1.6-.25,0,1)
    s=cv2.bilateralFilter(q,9,.12,7);s=G(s,1.6);hs=cv2.cvtColor(s,cv2.COLOR_BGR2HSV);Hh,S,V=hs[...,0],hs[...,1],hs[...,2]
    # true red may be pale (haze, shine); orange/yellow must be strong, because sand and lamps are pale orange
    hr=((Hh-0+180)%360)-180;red=np.clip((hw-abs(hr))/8,0,1);ora=np.clip((Hh-14)/6,0,1)*np.clip((H0+6-Hh)/8,0,1)
    vv=np.clip((V-V0*.7)/(V0*1.8),0,1);ss=lambda t:t*t*(3-2*t)
    near=np.clip(G(cv2.dilate(c,np.ones((61,61))),12.),0,1);strong=ora*np.clip((S-.62)/.12,0,1)*near;c=np.maximum(c,strong*(k in 'CF'));c=c if lim is None else c*lim(np.arange(wd,dtype=f32)[None]/wd*480,np.arange(h,dtype=f32)[:,None]/h*200)
    # how red a point becomes follows how strong its own colour is: shine, stickers and shade stay natural
    ur=red*ss(np.clip((S-r0)/(r1-r0),0,1));uo=ora*ss(np.clip((S-S0*.85)/(S1-S0*.85),0,1));ur=ur*(k not in 'AKTR')+pale*np.clip((34-abs(hr))/10,0,1)*ss(np.clip((S-S0*.8)/(S1-S0*.8),0,1));u=np.maximum(ur,uo)*vv
    e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9));u=cv2.morphologyEx(u,cv2.MORPH_CLOSE,e);u=cv2.morphologyEx(u,cv2.MORPH_OPEN,e)
    if sat and len(sat)>7 and sat[7]>0:f=sat[7];u=u*(1-f)+f*np.clip(G(cv2.morphologyEx(u,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(61,61))),11.)*1.15,0,1)
    m=np.clip(guide(l,G(u,1.),5,.0008)*1.12-.05,0,1)*c;m=m[...,None];r=np.clip(q.max(2)/w,0,1.3)[...,None];r=.10+.90*r**.82 if night else .06+.94*r**.9
    return out*(1-m)+m*(RED*np.clip(r,0,1.12)+np.clip(r-1.,0,1)*1.5),m[...,0]
if __name__=='__main__':
    import sys,os
    R=[]
    for a in sys.argv[1:]:
        k,i=a[0],int(a[1:]);f=f'td3/hi/{i:05d}.jpg';x=cv2.imread(f) if os.path.exists(f) else cv2.resize(cv2.imread(f'td3/src/{i:05d}.png'),None,fx=2,fy=2,interpolation=2);c=cv2.imread(f'td3/car/{i:05d}.png',0);y,m=paint(x,c,k,white(x,0));z=x.copy();e=cv2.Canny(cv2.resize(np.uint8(c>127)*255,(x.shape[1],x.shape[0])),50,100);z[cv2.dilate(e,np.ones((3,3)))>0]=(0,255,0);R.append(np.hstack([cv2.resize(z,(960,400)),cv2.resize(np.uint8(np.clip(y,0,1)*255),(960,400),interpolation=3)]))
    cv2.imwrite('td3/f/p.jpg',np.vstack(R),[1,90])
