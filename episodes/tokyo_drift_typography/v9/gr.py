"black and white with one colour: what is told to be red becomes our red, the rest loses its colour"
import cv2,sys,numpy as np,os
f32=np.float32;G=lambda x,s:cv2.GaussianBlur(x,(0,0),s);r=lambda v,a,b:np.clip((v-a)/(b-a),0,1);RED=f32([.075,.04,.93])
# name: hue from,to  saturation from,to  value from,to  region(x,y in 0..1)
K=dict(four=((-20,14,.70,.84,.14,.28),lambda X,Y:(X<.24)),conf=(None,None),talk=((70,175,.40,.58,.07,.18),lambda X,Y:(X>.33)&(X<.78)&(Y>.3)),
 crew=((-22,14,.50,.66,.10,.22),lambda X,Y:(X>.41)&(X<.60)&(Y<.42)&~((Y>.225)&(Y<.297)&(X>.44)&(X<.55))),uni=(None,None),nel=((-14,26,.62,.80,.12,.28),lambda X,Y:X<.13),dv1=((70,175,.30,.48,.08,.18),lambda X,Y:X>.2),dv2=((-14,40,.40,.60,.55,.75),lambda X,Y:(Y<.6)&(X<.14)),gif=((75,185,.36,.5,.10,.22),lambda X,Y:(Y<.56)))
IDX=0
GOLD=(16,44,.42,.60,.10,.24)
def grade(x,n,lo=1,hi=98.8,gm=1.):
    x=x.astype(f32)/255;h,w=x.shape[:2];Y,X=np.mgrid[0:h,0:w].astype(f32);X/=w;Y/=h;l=x@f32([.18,.50,.32]);z=l[::3,::3];a,b=np.percentile(z,(lo,hi));g=np.clip((l-a)/(b-a),0,1)**gm;g=.45*g+.55*g*g*(3-2*g);y=g[...,None]*f32([1.,.985,.985]);k_,reg=K[n]
    if k_:
        hs=cv2.cvtColor(cv2.bilateralFilter(x,9,.1,7),cv2.COLOR_BGR2HSV);S,V=hs[...,1],hs[...,2]
        def mk(k_,H):H0,H1,s0,s1,v0,v1=k_;return r(H,H0-8,H0+2)*r(H,H1+8,H1-2)*r(S,s0,s1)*r(V,v0,v1)
        H=hs[...,0] if k_[0]>30 else ((hs[...,0]+180)%360)-180;k=mk(k_,H)*reg(X,Y)
        if n=='crew':
            c=mk(GOLD,H)*((X<.12)&(Y>.55)|(X>.925)|(X>.87)&(Y<.20)|(Y>.62)&(X<.19));k=np.maximum(k,c)
        q=max(1,w//600);e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(4*q+1,4*q+1));k=G(cv2.morphologyEx(cv2.morphologyEx(f32(k),cv2.MORPH_CLOSE,e),cv2.MORPH_OPEN,e),1.2*q)
        if n in('evd','nos','wh'):
            gate=np.clip((Y-.10)/.04,0,1) if n=='evd' and IDX>2324 else 1.
            b_=G(cv2.bilateralFilter(x,9,.08,7),1.);d=(b_[...,2]-b_[...,0])/(b_.max(2)+.06);p0,p1,v0,v1=dict(evd=(-.035,.015,.16,.26),nos=(.34,.52,.05,.12),wh=(.10,.20,.12,.22))[n];k=r(d,p0,p1)*r(b_.max(2),v0,v1)*gate;e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7));k=G(cv2.morphologyEx(cv2.morphologyEx(f32(k),cv2.MORPH_OPEN,e),cv2.MORPH_CLOSE,e),1.)
        v=x.max(2);v=np.clip(v/(np.percentile(v[k>.5],92) if (k>.5).sum()>50 else .7),0,1.15);k=k[...,None];rr=(.05+.95*v**.95)[...,None];y=y*(1-k)+k*(RED*np.clip(rr,0,1.1)+np.clip(g[...,None]-.75,0,1)*(.30 if n in('evd','wh') else 1.3))
    return np.clip(y,0,1)
if __name__=='__main__':
    T=sys.argv[1]=='t';R=[]
    for n in ('four','conf','talk','crew','uni','nel','dv1','dv2'):
        f=f'td9/ph/{n}{"0" if T else ""}.png'
        if not os.path.exists(f):continue
        y=grade(cv2.imread(f),n,1,99.7 if n in('nel','conf','four') else 99.2,1.35 if n=='nel' else 1.)
        if not T:np.save(f'td9/p/{n}.npy',y.astype(np.float16))
        R.append(cv2.resize(np.uint8(y*255),(int(y.shape[1]*520/y.shape[0]),520),interpolation=3))
    if T:
        for i in(1,12,16,25):y=grade(cv2.imread(f'td9/gif/{i:03d}.png'),'gif');R.append(cv2.resize(np.uint8(y*255),(468,520)))
    rows=[np.hstack(R[i:i+4]) for i in range(0,len(R),4)];w=max(q.shape[1] for q in rows);cv2.imwrite('td9/f/gr.jpg',np.vstack([cv2.copyMakeBorder(q,0,0,0,w-q.shape[1],0) for q in rows]),[1,90])
