import cv2,numpy as np,sys,os,shutil;sys.path.insert(0,'pl');from shots import S
E=lambda z:cv2.getStructuringElement(2,(z,z))
for n in sys.argv[1:]:
    c,a,b=S[n][:3];o=[];bad=[]
    for j in range(a,b+1):
        f=f'pl/m/{n}_{j:05d}.png';k=f'pl/m0/{n}_{j:05d}.png'
        if not os.path.exists(f) and not os.path.exists(k):continue
        if not os.path.exists(k):shutil.copy(f,k)
        s=cv2.imread(f"pl/s/{n if (j-a)%2==0 else n+'_b'}_{j:05d}.png",0)
        if s is None:continue
        s=cv2.resize(s,(1920,1080),interpolation=2);w=np.uint8(s>100);N,l,st,_=cv2.connectedComponentsWithStats(w);w=np.uint8(np.isin(l,[i for i in range(1,N) if st[i,4]>1500]))
        w=cv2.morphologyEx(cv2.copyMakeBorder(w,40,40,40,40,cv2.BORDER_REPLICATE),3,E(19))[40:-40,40:-40];g=cv2.GaussianBlur(cv2.dilate(w,E(9)).astype(np.float32),(0,0),3);m=cv2.imread(k,0).astype(np.float32);r=np.minimum(m,255*np.clip(g*1.25,0,1));q=r.sum()/max(m.sum(),1);o.append(q)
        if q<.90:bad.append((j,round(q,3)))
        cv2.imwrite(f,np.uint8(r))
    print(n,'min %.3f mean %.3f'%(min(o),np.mean(o)),bad,flush=True)
