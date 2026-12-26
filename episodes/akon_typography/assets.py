import cv2,numpy as np
f32=np.float32;G=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
def lum(x):return x.astype(f32)@f32([.114,.587,.299])/255
# photos: grey + alpha
def up(x,z):
    import sys;sys.path.insert(0,'ak');from sr import one
    for _ in range(z):x=one(x,.6)
    return x
p1=cv2.imread('ak/p1.png');a=cv2.imread('ak/p1_a.png',0);q=np.zeros_like(a);cv2.fillPoly(q,[np.int32([(312,352),(352,322),(380,300),(470,280),(562,296),(606,312),(628,530),(642,752),(300,752),(300,612),(252,530),(250,500)])],255);a=np.maximum(a,cv2.GaussianBlur(q,(0,0),1.2))
p1=up(p1,1);h,w=p1.shape[:2];g=lum(p1);g=np.clip((g-.02)/.93,0,1)**.82;np.save('ak/P1.npy',np.dstack([g,cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC).astype(f32)/255]).astype(np.float16))
p2=cv2.imread('ak/p2.png');a=cv2.imread('ak/p2_a.png',0);p2=up(p2,2);h,w=p2.shape[:2];g=np.clip((lum(p2)-.03)/.80,0,1)**.8;a=cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC);a=np.clip((G(a.astype(f32)/255,2)-.35)/.4,0,1);np.save('ak/P2.npy',np.dstack([g,a]).astype(np.float16))
p3=cv2.imread('ak/p3.png');p3=up(p3[:,3:],1);np.save('ak/P3.npy',(np.clip((lum(p3)-.05)/.8,0,1)).astype(np.float16))
p4=cv2.imread('ak/p4.png').astype(f32)/255;g=p4@f32([.114,.587,.299]);hs=cv2.cvtColor(p4,cv2.COLOR_BGR2HSV);m=((hs[...,0]>18)&(hs[...,0]<64)&(hs[...,1]>.22)).astype(f32);m[:1040]=0;m=np.clip(G(m,2.5)*1.5,0,1)[...,None];c=np.clip(g/.95,0,1.05)[...,None]*np.ones(3,f32);np.save('ak/P4.npy',(c*(1-m)+np.clip(p4*1.08,0,1.05)*m).astype(np.float16))
# houses: the sky falls away, what is left is ink
O=[]
for k,(roof,cl) in dict(h1=(.50,None),h3=(.55,None),h2=(.55,None),h5=(.50,None),h6=(.62,None)).items():
    x=cv2.imread(f'ak/{k}_hi.jpg');h,w=x.shape[:2];g=lum(x);b=x[...,0].astype(f32)/255;s=((g>.36)|((b-x[...,2]/255.)>.10)&(g>.25)).astype(np.uint8);s[int(h*roof):]=0;s=cv2.morphologyEx(s,cv2.MORPH_OPEN,np.ones((5,5),np.uint8));n,l,st,_=cv2.connectedComponentsWithStats(s)
    sky=np.zeros((h,w),np.uint8)
    for j in range(1,n):
        if st[j][1]<8 and st[j][4]>1500:sky[l==j]=1
    a=1-G(cv2.dilate(sky,np.ones((3,3),np.uint8)).astype(f32),1.6);u=np.arange(w)/w;a*=np.clip(np.minimum(u,1-u)/.05,0,1)[None];v=np.arange(h)/h;a*=np.clip((1-v)/.10,0,1)[:,None]
    g=np.clip((g-.03)/.62,0,1)**.72;np.save(f'ak/{k}.npy',np.dstack([g,a]).astype(np.float16));O.append(cv2.resize(np.uint8(255*(g*a+(1-a)*.95)),(480,360)))
for k,z in(('P1',1),('P2',1)):x=np.load(f'ak/{k}.npy').astype(f32);O.append(cv2.resize(np.uint8(255*np.clip(x[...,0]*x[...,1]+(1-x[...,1])*.3,0,1)),(480,360),interpolation=3))
O.append(cv2.resize(np.uint8(255*np.load('ak/P3.npy').astype(f32)),(480,360),interpolation=3));cv2.imwrite('ak/as.jpg',np.vstack([np.hstack(O[:4]),np.hstack(O[4:8])]))
cv2.imwrite('ak/as4.jpg',np.uint8(np.clip(cv2.resize(np.load('ak/P4.npy').astype(f32),(720,720),interpolation=3)*255,0,255)))
