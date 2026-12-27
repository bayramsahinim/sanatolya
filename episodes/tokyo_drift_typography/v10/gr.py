"black and white with one colour: what is told to be red becomes our red, the rest loses its colour"
import cv2,sys,numpy as np,os
f32=np.float32;G=lambda x,s:cv2.GaussianBlur(x,(0,0),s);r=lambda v,a,b:np.clip((v-a)/(b-a),0,1);RED=f32([.075,.04,.93])
# name: hue from,to  saturation from,to  value from,to  region(x,y in 0..1)
K=dict(four=((-20,14,.70,.84,.14,.28),lambda X,Y:(X<.24)),conf=(None,None),talk=((70,175,.40,.58,.07,.18),lambda X,Y:(X>.33)&(X<.78)&(Y>.3)),
 crew=((-22,14,.50,.66,.10,.22),lambda X,Y:(X>.41)&(X<.60)&(Y<.42)&~((Y>.225)&(Y<.297)&(X>.44)&(X<.55))),sit=((6,30,.74,.88,.45,.62),lambda X,Y:(Y<.36)&~((X>.27)&(X<.63)&(Y<.31))),sof=((50,92,.42,.58,.22,.36),lambda X,Y:Y<.56),cls=(None,None),hrx=((8,38,.58,.74,.24,.38),lambda X,Y:(Y>.40)&~((X>.70)&(X<.90)&(Y<.62))),snk=((200,262,.45,.62,.12,.26),lambda X,Y:(X<.36)&(Y<.48)&(Y>.17)),uni=(None,None),nel=((-14,26,.62,.80,.12,.28),lambda X,Y:X<.13),dv1=((70,175,.30,.48,.08,.18),lambda X,Y:X>.2),dv2=((-14,40,.40,.60,.55,.75),lambda X,Y:(Y<.6)&(X<.14)),gif=((75,185,.36,.5,.10,.22),lambda X,Y:(Y<.56)))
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
        if n in('hrx','sof','sit'):
            b_=G(cv2.bilateralFilter(x,9,.08,7),1.);mx=b_.max(2);hh=cv2.cvtColor(b_,cv2.COLOR_BGR2HSV)[...,0];hh=((hh+180)%360)-180;P=np.zeros((h,w),np.uint8)
            if n=='hrx':
                cv2.fillPoly(P,[np.int32(np.array([(690,480),(770,400),(860,385),(900,480),(902,714),(907,745),(918,775),(945,900),(1000,1040),(885,1040),(832,945),(823,904),(807,868),(789,838),(777,820),(761,762),(747,728),(702,708),(662,708),(662,690),(690,685)])*w/1080)],255);k=r((b_[...,2]-b_[...,0])/(mx+.05),.17,.30)*r(mx,.16,.28)*r(hh,-2,8)*r(hh,46,38)*r(Y,.415,.43)*r(Y,.80,.77)
            if n=='sof':k=r((b_[...,1]-b_[...,0])/(mx+.05),.13,.24)*r(mx,.16,.28)*np.maximum(r(hh,46,51),0)*r(hh,110,95)*r(Y,.565,.55);k=np.maximum(k,r((b_[...,2]-b_[...,0])/(mx+.05),.45,.6)*r(hh,22,14)*(Y>.23)*(Y<.42)*((X<.13)|(X>.84)))
            if n=='sof':cv2.fillPoly(P,[np.int32(np.array([(0,1500),(290,1418),(300,1373),(330,1358),(400,1336),(441,1323),(437,1218),(441,1133),(456,1104),(478,1097),(880,1097),(1085,1093),(1260,1083),(1360,1079),(1440,1070),(1500,1072),(1530,1081),(1604,1078),(1604,2416),(0,2416)])*w/1604)],255)
            if n=='sit':cv2.ellipse(P,(int(.425*w),int(.165*h)),(int(.205*w),int(.155*h)),0,0,360,255,-1);P[int(440/2384*h):int(600/2384*h),int(240/1600*w):int(436/1600*w)]=0;lo_=np.where((X>.62)&(Y>.128)&(Y<.175),.05,.26);k=np.clip(((b_[...,2]-b_[...,0])/(mx+.05)-lo_)/.12,0,1)*r(mx,.25,.40)*np.where(lo_<.1,1,r(hh,2,10)*np.where((X>.15)&(X<.2725)&(Y>.18)&(Y<.25),r(hh,62,54),r(hh,40,34)))*r(Y,.36,.345)*np.where((X>.2725)&(X<.66),r(Y,.19,.18),1)
            k=k*(1-G(P.astype(f32)/255,1.5*q));e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*q+3,2*q+3));k=G(cv2.morphologyEx(cv2.morphologyEx(f32(k),cv2.MORPH_OPEN,e),cv2.MORPH_CLOSE,e),1.*q)
        v=x.max(2);v=np.clip(v/(np.percentile(v[k>.5],92) if (k>.5).sum()>50 else .7),0,1.15);k=k[...,None];rr=(.05+.95*v**.95)[...,None];y=y*(1-k)+k*(RED*np.clip(rr,0,1.1)+np.clip(g[...,None]-.75,0,1)*(.30 if n in('evd','wh','hrx','sof','sit') else 1.3))
    return np.clip(y,0,1)
if __name__=='__main__':
    T=sys.argv[1]=='t';R=[]
    for n in (sys.argv[2:] or ('four','conf','talk','crew','uni','nel','dv1','dv2')):
        f=f'td9/ph/{n}{"0" if T else ""}.png'
        if not os.path.exists(f):continue
        y=grade(cv2.imread(f),n,1,99.7 if n in('nel','conf','four') else 99.2,1.35 if n=='nel' else 1.)
        if not T:np.save(f'td9/p/{n}.npy',y.astype(np.float16))
        R.append(cv2.resize(np.uint8(y*255),(int(y.shape[1]*520/y.shape[0]),520),interpolation=3))
    if T:
        for i in():y=grade(cv2.imread(f'td9/gif/{i:03d}.png'),'gif');R.append(cv2.resize(np.uint8(y*255),(468,520)))
    rows=[np.hstack(R[i:i+4]) for i in range(0,len(R),4)];w=max(q.shape[1] for q in rows);cv2.imwrite('td9/f/gr.jpg',np.vstack([cv2.copyMakeBorder(q,0,0,0,w-q.shape[1],0) for q in rows]),[1,90])
