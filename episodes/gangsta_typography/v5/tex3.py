
import sys;sys.path.insert(0,'b');sys.path.insert(0,'.')
from tex2 import *
m=cv2.imread('b/p/gobo.png',-1)[...,3];m=cv2.copyMakeBorder(m,40,0,40,40,0);m=np.float32(m)/255;o=np.clip((G(cv2.dilate(m,cv2.getStructuringElement(2,(17,17))),1.5)-.5)*3+.5,0,1);h,w=m.shape;t=halft(np.clip(.18+.35*fbm(h,w,8,90),0,1).astype(np.float32),8.)
P=IV*(1-m[...,None])+(BK*(1-t[...,None])+np.float32([150,170,180])/255*t[...,None])*m[...,None];cv2.imwrite('b/p/palm.png',np.dstack([P*255,o*255]).clip(0,255).astype(np.uint8))
q=cv2.imread('v3/p/sackfat.png',-1);print(q.shape);a=q[...,3]/255.;l=(q[...,:3]@np.float32([.12,.55,.33])/255).astype(np.float32);v=l[a>.6];l=np.clip((l-np.percentile(v,2))/np.ptp(np.percentile(v,[2,98])),0,1);s=1400/q.shape[0];l=cv2.resize(l,None,fx=s,fy=s,interpolation=3).astype(np.float32);a=cv2.resize(a,None,fx=s,fy=s).astype(np.float32);l=cv2.copyMakeBorder(l,30,30,30,30,0);a=cv2.copyMakeBorder(a,30,30,30,30,0);o=np.clip((G(cv2.dilate(a,cv2.getStructuringElement(2,(45,45))),2)-.5)*3+.5,0,1);pr=halft(np.clip(l,0,1),6.,.6,.45)[...,None]
P=IV*(1-a[...,None])+(BK*(1-pr)+np.float32([222,234,240])/255*pr)*a[...,None];cv2.imwrite('b/p/sack.png',np.dstack([P*255,o*255]).clip(0,255).astype(np.uint8))
H,W=300,700;y,x=np.mgrid[:H,:W].astype(np.float32);g=np.float32([96,150,88])/255;P=np.empty((H,W,3),np.float32);P[:]=np.float32([190,225,205])/255;b=(np.minimum(np.minimum(x,W-1-x),np.minimum(y,H-1-y)));P[(b>14)&(b<34)]=g*.55;P[(b>42)&(b<48)]=g*.6;e=((x-W/2)/95)**2+((y-H/2)/112)**2;w_=(np.sin(x*.12+4*np.sin(y*.05))*np.sin(y*.16)>.35)&(b>50);P[w_]=g*.85;P[e<1.12]=g*.5;P[e<.92]=np.float32([190,225,205])/255;d=mask('$',AN,170,0);dh,dw=d.shape;y0,x0=(H-dh)//2,(W-dw)//2;P[y0:y0+dh,x0:x0+dw]=P[y0:y0+dh,x0:x0+dw]*(1-d[...,None])+g*.45*d[...,None];cv2.imwrite('b/p/bill.png',np.dstack([P*255,np.full((H,W),255.)]).astype(np.uint8))
word('lt','LIGHT',540,BK*1.2)
P=np.empty((180,2400,3),np.float32);P[:]=BK*1.25;yy=np.mgrid[:180,:2400][0];P[(np.abs(yy-22)<4)|(np.abs(yy-158)<4)]=OR;save('band',P,170,8,.3)
r=[cv2.resize(cv2.imread(f'b/p/{n}.png'),(300,400)) for n in('palm','sack','bill','lt2')];cv2.imwrite('b/g.jpg',np.hstack(r))
