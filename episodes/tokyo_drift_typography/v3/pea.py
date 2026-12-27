"by hand: glass is grey, the bonnet under the wipers is red"
import cv2,numpy as np,glob
f32=np.float32;x=np.load('td2/p/pea.npy').astype(f32);h,w=x.shape[:2];s=cv2.resize(cv2.imread(glob.glob('uploads/836b7f08-image.jpg')[0]),(w,h),interpolation=cv2.INTER_CUBIC).astype(f32)/255;l=s@f32([.18,.50,.32]);k=w/617.
def P(p,b=2.):M=np.zeros((h,w),f32);cv2.fillPoly(M,[np.int32(np.array(p)*k*16)],1.,cv2.LINE_AA,4);return cv2.GaussianBlur(M,(0,0),b)[...,None]
y=x[...,:3];sat=y.max(2)-y.min(2);G=P([(246,314),(300,306),(440,289),(563,264),(617,302),(617,458),(540,480),(470,484),(400,494),(330,514),(311,500),(309,440),(303,405),(262,380),(246,392)])
ok=(G[...,0]>.9)&(sat<.05);c=np.polyfit(l[ok],y[ok].mean(1),1);g=np.clip(np.polyval(c,l),0,1)[...,None]*f32([1.,.985,.985]);d=np.clip((sat-.05)/.10,0,1)[...,None];d=cv2.GaussianBlur(cv2.dilate(d,np.ones((9,9))),(0,0),3.)[...,None];y=y*(1-G*d)+g*G*d
B=P([(478,512),(530,508),(617,496),(617,560),(540,585),(500,560)],4.);v=s.max(2)[...,None];sat=y.max(2)-y.min(2);n=cv2.GaussianBlur(cv2.dilate(np.uint8((sat<.35)&(l>.10))*1.,np.ones((15,15))),(0,0),5.)[...,None];r=f32([.085,.045,.90])*np.clip(.06+.86*v,0,1);y=y*(1-B*n)+r*B*n
o=x.copy();o[...,:3]=np.clip(y,0,1);np.save('td3/p/pea.npy',o.astype(np.float16));cv2.imwrite('td3/f/pea.jpg',np.uint8(cv2.resize(np.clip(o[...,:3],0,1),(617,1097),interpolation=3)*255)[200:800])
