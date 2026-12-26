"one tall picture out of the close portrait and the standing one (same sitting), and the two cups"
import cv2,numpy as np
U='/root/.claude/uploads/8ba8f4d5-50cb-5051-9efd-7812beae3a49/'
K=4.6;b=cv2.imread('g7/eB.png');mb=np.load('g7/eB_m.npy');f=cv2.imread('g7/eF.png');mf=np.load('g7/eF_m.npy')
sb=cv2.imread(U+'f413456d-image.jpg',0);sf=cv2.imread(U+'f07b71a1-image.jpg',0);A=np.float32
o=cv2.SIFT_create(4000);k1,d1=o.detectAndCompute(sf,None);k2,d2=o.detectAndCompute(sb,None);m=[p for p,q in cv2.BFMatcher().knnMatch(d1,d2,k=2) if p.distance<.75*q.distance]
M,i=cv2.estimateAffinePartial2D(A([k1[p.queryIdx].pt for p in m]),A([k2[p.trainIdx].pt for p in m]),ransacReprojThreshold=1.5);print('match',len(m),int(i.sum()),M.round(3).tolist())
h,w=sb.shape;W_,H_=int(w*K),int(h*K);T=lambda s:np.float64([[K/s,0,0],[0,K/s,0]])
g=lambda x:(x@A([.18,.5,.32]))/255
r=f.shape[1]/sf.shape[1];MF=(np.diag([K,K,1])@np.vstack([M,[0,0,1]])@np.diag([1/r,1/r,1]))[:2];rb=b.shape[1]/w
B=cv2.warpAffine(g(b.astype(A)),T(rb),(W_,H_),flags=cv2.INTER_CUBIC);BA=cv2.warpAffine(mb,T(rb),(W_,H_));F=cv2.warpAffine(g(f.astype(A)),MF,(W_,H_),flags=cv2.INTER_CUBIC);FA=cv2.warpAffine(mf,MF,(W_,H_))
v=np.zeros(f.shape[:2],A);v[4:-4,4:-4]=1;v=cv2.warpAffine(v,MF,(W_,H_));v=np.uint8(v>.5);d=cv2.distanceTransform(cv2.copyMakeBorder(v,300,0,0,0,cv2.BORDER_REPLICATE),cv2.DIST_L2,5)[300:];k=np.clip(d/260,0,1);k=k*k*(3-2*k)
s=(d>40)&(BA>.9)&(FA>.9);p=np.polyfit(F[s],B[s],1);print('tone',p,'diff',np.abs(np.polyval(p,F[s])-B[s]).mean())
q=np.percentile(F[s],np.linspace(0,100,40));q2=np.percentile(B[s],np.linspace(0,100,40));B2=np.interp(B,q2,q).astype(A)
G=F*k+B2*(1-k);AA=FA*k+BA*(1-k);cv2.imwrite('g7/eT.png',np.uint8(np.clip(G,0,1)*255));np.save('g7/eT_m.npy',AA.astype(A));print(G.shape)
# cups
x=cv2.imread('g7/eP.png');h,w=x.shape[:2];s=w/387;c=np.zeros((h,w),np.uint8);sat=A(cv2.cvtColor(x,cv2.COLOR_BGR2HSV));red=((sat[...,0]<12)|(sat[...,0]>168))&(sat[...,1]>120)&(sat[...,2]>60)
for (a,y,rx,ry),(a2,y2,rx2,ry2) in (((56.5,350.5,52,12),(60,472,38,10)),((233.5,348,51,12),(232,469,36,10))):
    q=np.zeros_like(c);S=16;P=lambda *z:tuple(int(round(v*s*S)) for v in z)
    cv2.ellipse(q,P(a,y),P(rx,ry),0,0,360,255,-1,cv2.LINE_AA,4);y0,y1,x0,x1=[max(0,int(v*s)) for v in(y,y2+ry2+6,a-rx-4,a+rx+4)];r=np.zeros_like(c);r[y0:y1,x0:x1]=np.uint8(red[y0:y1,x0:x1])*255;Y=[];L=[];R_=[]
    for j in range(int((y+ry+10)*s),int((y+.80*(y2-y))*s),4):                       # its two sides are straight lines
        i=np.flatnonzero(cv2.medianBlur(r[j:j+1].repeat(5,0),5)[2]);
        if len(i)>60:Y.append(j);L.append(i[np.int32(len(i)*.004)]);R_.append(i[-1-np.int32(len(i)*.004)])
    Y,L,R_=map(np.float64,(Y,L,R_))
    def fit(v):
        k=np.ones(len(Y),bool)
        for _ in range(6):p=np.polyfit(Y[k],v[k],1);e=np.abs(np.polyval(p,Y)-v);k=e<=max(3,np.percentile(e,60))
        return p
    l,g_=fit(L),fit(R_)
    if a>200:g_=np.polyfit([y*s,y2*s],[281.5*s,267.5*s],1)
    ya,yb=(y+2)*s,y2*s;f_=np.polyval;xl,xr=f_(l,yb),f_(g_,yb);print('cup',(f_(l,ya)/s).round(1),(f_(g_,ya)/s).round(1),(xl/s).round(1),(xr/s).round(1))
    cv2.fillPoly(q,[np.int32([[f_(l,ya)+2,ya],[f_(g_,ya)-2,ya],[xr-2,yb],[xl+2,yb]])],255,cv2.LINE_AA);cv2.ellipse(q,P((xl+xr)/2/s,y2),P((xr-xl-4)/2/s,ry2-1),0,0,360,255,-1,cv2.LINE_AA,4);c=np.maximum(c,q)
c=cv2.GaussianBlur(c.astype(A)/255,(0,0),1.6);R=cv2.GaussianBlur((red&(c>.4)).astype(A),(0,0),2);np.save('g7/eP_c.npy',np.dstack([c,R]).astype(A))
t=(x.astype(A)@A([.18,.5,.32]))[...,None].repeat(3,2);y=np.maximum(np.clip(np.load('g7/eP_m.npy'),0,1),c)[...,None];z=t*y+(1-y)*230;z=z*(1-R[...,None])+x*R[...,None]
e=cv2.imread('g7/eT.png');ea=np.load('g7/eT_m.npy')[...,None];e=e*ea+(1-ea)*A([40,40,215]);cv2.imwrite('g10/pr.jpg',np.hstack([cv2.resize(np.uint8(np.clip(q,0,255)),(int(q.shape[1]*1500/q.shape[0]),1500),interpolation=3) for q in(e,e[:1500,600:2052],z)]))
