"one man on white: head and hat, coat, and the shirt between"
import cv2,numpy as np
from scipy.ndimage import median_filter as MF,gaussian_filter1d as G1
f=np.float32;ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1);G=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
C=np.array([[540,382],[546,386],[553,390],[559,393],[567,395],[576,396],[588,397],[603,398],[622,398],[644,398],[669,397],[696,395],[723,391],[750,388],[768,385]],float);R=[]
for i in range(15):
    x=cv2.imread(f'h7/g/u{i:03d}.png');H,W=x.shape[:2];Y,X=np.mgrid[0:H,0:W].astype(f);z=np.load(f'h7/g/s{i:03d}.npz');cx,cy=C[i]
    def big(m,n):
        c,l,s,_=cv2.connectedComponentsWithStats(np.uint8(m));return np.isin(l,[j for j in range(1,c) if s[j,4]>n])
    a=big(G(z['a'].astype(f),3)>0,20000)&(Y<cy+175);b=big(G(z['b'].astype(f),3)>0,6000)&(Y<1492);q=[G(x,2.).astype(f)[...,k]/255 for k in range(3)];red=big((q[2]-q[1]>.28)&(q[2]>.4)&b,5000)
    L=np.full(H,np.nan);Q=np.full(H,np.nan);yy=np.arange(H)
    for y in np.where(red.sum(1)>25)[0]:v=np.where(red[y])[0];L[y],Q[y]=v[0],v[-1]
    ok=~np.isnan(L);y0,y1=yy[ok][[0,-1]];L=np.interp(yy,yy[ok],L[ok]);Q=np.interp(yy,yy[ok],Q[ok]);rt=red&(X>cx+60);ty=int(np.where(rt.sum(1)>3)[0][0]);tx=int(np.where(rt[ty+4])[0].min())
    inn=(X>=L[:,None])&(X<=Q[:,None])&(Y>ty+30)&(Y<=1492)&(Y>cy+120)
    neck=np.zeros((H,W),np.uint8);cv2.fillPoly(neck,[np.int32([[cx-40,cy+90],[cx+70,cy+60],[cx+98,cy+72],[tx+4,ty+2],[tx+60,ty+60],[tx+60,cy+330],[cx+10,cy+330],[cx-10,cy+200]])],1)
    u=np.uint8(a|(b&(red|(X>L[:,None])))|inn|(neck>0));u=cv2.morphologyEx(u,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(19,19)));k=1-u;c,l,s,_=cv2.connectedComponentsWithStats(k,connectivity=4)
    for j in range(1,c):
        if s[j,4]<9000:u[l==j]=1
    u=big(u,60000).astype(f);u=cv2.copyMakeBorder(u,0,80,0,0,cv2.BORDER_REPLICATE)[:H];m=G(u,5.5);m=ss(.44,.60,m)*1.;m=G(np.uint8(m*255),1.2).astype(f)/255
    # softer cloth, quiet skin
    y=x.astype(f);s1=cv2.bilateralFilter(y,9,26,5);w=(ss(.2,.32,q[2]-q[1])*ss(.4,.55,q[2]))[...,None];y=y*(1-.8*w)+s1*.8*w;y=y*.55+s1*.45
    y=y*m[...,None]+255*(1-m[...,None]);cv2.imwrite(f'h7/g/c{i:03d}.png',np.uint8(y+.5))
    if i in(0,4,8,11,13,14):R.append(cv2.resize(np.uint8(y)[60:1560,100:1400],None,fx=.55,fy=.55,interpolation=3))
cv2.imwrite('h3/z.jpg',np.vstack([np.hstack(R[:3]),np.hstack(R[3:])]),[1,90])
