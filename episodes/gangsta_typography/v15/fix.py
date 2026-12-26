import cv2,numpy as np
G=lambda x,s:cv2.GaussianBlur(np.float32(x),(0,0),s)
# rough outlines in the pixels of the uploaded photo; the exact edge is found by the picture itself
P=dict(pacB=(365,547,[(108,215),(118,180),(140,155),(175,143),(212,146),(245,166),(262,195),(272,235),(300,250),(308,262),(272,262),(270,300),(255,345),(300,358),(365,392),(365,547),(0,547),(0,398),(75,362),(112,350),(112,300),(75,348),(68,345),(108,262),(104,235)],10),
 pacW=(387,516,[(142,60),(160,35),(200,14),(250,14),(290,35),(318,75),(333,100),(330,125),(300,115),(285,150),(255,190),(225,210),(205,215),(214,245),(212,300),(236,400),(290,320),(292,300),(305,232),(330,228),(368,262),(366,300),(325,350),(330,380),(270,470),(235,516),(0,516),(0,300),(22,235),(55,185),(110,140),(150,95)],9),
 eazK=(387,516,[(172,110),(182,75),(210,62),(255,66),(280,92),(285,135),(272,175),(262,195),(330,195),(352,240),(350,280),(320,298),(300,300),(330,370),(372,440),(387,480),(387,516),(190,516),(178,470),(165,380),(120,375),(75,400),(68,420),(25,418),(10,380),(18,350),(70,310),(85,250),(120,232),(178,222),(180,170)],9))
R=[]
for k,(w0,h0,q,b) in P.items():
    x=cv2.imread(f'g5/{k}.png',-1);h,w=x.shape[:2];s=2;W,H=w0*s,h0*s;im=cv2.resize(x[...,:3],(W,H),interpolation=3);a=cv2.resize(x[...,3],(W,H),interpolation=3);m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.int32(np.array(q)*s)],1);K=lambda r:cv2.getStructuringElement(2,(2*r+1,2*r+1))
    B=lambda v,r,op:op(cv2.copyMakeBorder(v,30,30,30,30,cv2.BORDER_REPLICATE),K(r))[30:-30,30:-30]
    g=np.where(B(m,b*s//2,cv2.erode)>0,1,np.where(B(m,b*s//2,cv2.dilate)>0,np.where(m>0,3,2),0)).astype(np.uint8)
    if k!='eazK':g[(a>245)&(g!=0)]=1
    if k=='pacB':v=im.max(2);g[(g==2)&(v<14)]=0
    lab=cv2.cvtColor(np.uint8(255*(im/255.)**.55),cv2.COLOR_BGR2LAB);cv2.setRNGSeed(1);cv2.grabCut(lab,g,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK);o=np.uint8((g==1)|(g==3));n,l,st,_=cv2.connectedComponentsWithStats(o);o=np.uint8(l==1+st[1:,4].argmax());o=cv2.morphologyEx(o,cv2.MORPH_CLOSE,K(4));z=np.clip((G(o,2.2)-.5)*2.4+.42,0,1)
    if k!='eazK':z=np.maximum(z,np.where(cv2.dilate(m,K(12))>0,np.float32(a)/255,0))
    z=cv2.resize(z,(w,h),interpolation=cv2.INTER_CUBIC);np.save(f'g5/{k}_a.npy',np.clip(z,0,1).astype(np.float16));z=z[...,None].clip(0,1);R.append(cv2.resize(np.uint8(x[...,:3]*z+np.array([60,60,230])*(1-z)),(int(w*900/h),900),interpolation=3))
cv2.imwrite('g5/ph2.jpg',np.hstack(R))
