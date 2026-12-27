"one man on white: head and hat from two mattes, body between the edges of the red cloth"
import cv2,numpy as np
from scipy.ndimage import median_filter as MF,gaussian_filter1d as G1
f=np.float32;ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)
X=[cv2.imread(f'h5/g/u{i:03d}.png') for i in range(15)];H,W=X[0].shape[:2];Y_,X_=np.mgrid[0:H,0:W].astype(f)
# follow the face
c=np.array([537.,380.]);C=[c]
for i in range(1,15):
    a=X[i-1];x0,y0=int(C[-1][0]),int(C[-1][1]);t=a[y0-120:y0+90,x0-85:x0+85];q=X[i][y0-180:y0+150,x0-145:x0+145];r=cv2.matchTemplate(q,t,cv2.TM_CCOEFF_NORMED);p=cv2.minMaxLoc(r)[3];C.append(np.array([x0-145+p[0]+85.,y0-180+p[1]+120.]))
C=np.array(C);C=np.stack([G1(C[:,k],1.) for k in(0,1)],1);print(C.astype(int).tolist())
A=[]
for i,x in enumerate(X):
    cx,cy=C[i];q=np.load(f'h6/g/q{i:03d}.npy').astype(f);q=cv2.GaussianBlur(q,(0,0),2);b=np.uint8(q>0);n,l,s,_=cv2.connectedComponentsWithStats(b);b=np.isin(l,[j for j in range(1,n) if s[j,4]>4000])&(Y_<1495)
    L=np.full(H,np.nan);Q=np.full(H,np.nan);yy=np.arange(H)
    for y in np.where(b.sum(1)>25)[0]:v=np.where(b[y])[0];L[y],Q[y]=v[0],v[-1]
    ok=~np.isnan(L);y0,y1=yy[ok][[0,-1]];L=np.interp(yy,yy[ok],L[ok]);Q=np.interp(yy,yy[ok],Q[ok])
    inn=(X_>=L[:,None])&(X_<=Q[:,None])&(Y_>cy+135)&(Y_<=y1)   # shirt between the two sides of the coat
    m=np.load(f'h6/g/m{i:03d}.npy').astype(f);e=ss(1.03,.97,np.hypot((X_-cx-4)/128,(Y_-cy+28)/186))
    neck=(X_>cx-20)&(X_<cx+215)&(Y_>cy+40)&(Y_<=cy+136)&(X_<cx+125+(Y_-cy-40)*.95)
    u=np.uint8(b|inn|(neck&(m>.5)));u=cv2.morphologyEx(u,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(21,21)));u=cv2.morphologyEx(u,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(9,9)))
    A.append(np.maximum(u.astype(f),e*np.maximum(m,b)))
R=[]
for i,x in enumerate(X):
    a=cv2.GaussianBlur(A[i],(0,0),2.2);a=ss(.4,.9,a)[...,None];y=np.uint8(x*a+255*(1-a)+.5);cv2.imwrite(f'h6/g/c{i:03d}.png',y)
    if i in(0,3,6,9,11,14):R.append(cv2.resize(y[60:1560,100:1300],None,fx=.52,fy=.52,interpolation=3))
cv2.imwrite('h3/z.jpg',np.vstack([np.hstack(R[:3]),np.hstack(R[3:])]),[1,90])
