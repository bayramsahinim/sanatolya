"finish the masks: only the man stays, and the colour of what stood behind him is taken out of his edge"
import cv2,numpy as np,os,sys
os.makedirs('g6/tx',exist_ok=True);K=np.ones((3,3),np.uint8);j,m=map(int,sys.argv[1:3])
g=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
for f in sorted(os.listdir('g6/al')):
    i=int(f[:4])
    if i%m!=j or os.path.exists(f'g6/tx/{i:04d}.png'):continue
    a=cv2.imread('g6/al/'+f,0)
    if a is None:continue
    h=f'v11/hi/{i:04d}.jpg';x=cv2.imread(h if os.path.exists(h) else f'v11/mg/{i:04d}.png').astype(np.float32);x=cv2.resize(x,(1440,2560),interpolation=cv2.INTER_CUBIC) if x.shape[1]!=1440 else x
    n,l,st,_=cv2.connectedComponentsWithStats(np.uint8(a>40));big=1+int(st[1:,4].argmax());keep=np.isin(l,[q for q in range(1,n) if q==big or (st[q,4]>9000 and st[q,1]+st[q,3]>=1276)]);a=a*cv2.dilate(np.uint8(keep),K,iterations=3)
    a=cv2.resize(a.astype(np.float32)/255,(1440,2560),interpolation=cv2.INTER_CUBIC);a=np.clip((g(a,1.2)-.22)/.70,0,1)      # a hair inside the edge
    s=cv2.erode(np.uint8(a>.985),K,iterations=7);s[:8]=a[:8]>.98;s[:,:10]=a[:,:10]>.98;s[:,-10:]=a[:,-10:]>.98;s=s.astype(np.float32);X=cv2.resize(x*s[...,None],(720,1280),interpolation=3);S=cv2.resize(s,(720,1280),interpolation=3);c=0;w=1e-6
    for q,k in((3,1.),(8,.03),(24,.0008)):c=c+k*g(X,q);w=w+k*g(S,q)
    c=cv2.resize(c/w[...,None],(1440,2560),interpolation=cv2.INTER_CUBIC);t=np.clip(g(s,2.5)*1.15,0,1)[...,None];y=x*t+c*(1-t)
    z=np.minimum(y,x*1.0+40)                                                           # never brighter than what was there by much
    cv2.imwrite(f'g6/tx/{i:04d}.jpg',np.uint8(np.clip(z,0,255)),[1,95]);cv2.imwrite(f'g6/tx/{i:04d}.png',np.uint8(a*255+.5))
