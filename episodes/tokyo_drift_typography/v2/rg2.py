import sys,cv2,numpy as np
f32=np.float32;cv2.setNumThreads(1);G=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
for a,b,n in((1935,1986,(.40,.66,46,1)),(2632,2670,(.50,.70,40,0))):
    for i in range(a,b):
        x=cv2.imread(f'td/hi/{i:05d}.jpg')[4:804];q=x.astype(f32)/255;l=q@f32([.18,.50,.32]);w=float(np.clip(np.percentile(l,99.3),.34,.85));g=np.clip((l-.03)/(w*1.02),0,1)**(.72 if n[3] else .85);g=.4*g+.6*g*g*(3-2*g);s=cv2.cvtColor(G(q,1.5),cv2.COLOR_BGR2HSV);H,S,V=s[...,0],s[...,1],s[...,2];u=np.clip((G(S,2.)-n[0])/(n[1]-n[0]),0,1);u=u*u*(3-2*u);m=G(u*np.clip(G(((H<n[2])|(H>325)).astype(f32),2.)*1.6-.3,0,1)*np.clip((V-.10)/.15,0,1),1.6)
        m*=(1-np.clip((250-np.arange(800)[:,None])/60,0,1)*(1 if not n[3] else 0)).astype(f32);r=np.clip(q.max(2)/w*.97,0,1.2)[...,None];m=m[...,None];y=g[...,None]*f32([1.,.985,.985])*(1-m)+m*(f32([.10,.055,.92])*r+np.clip(r-.95,0,1)*1.3);cv2.imwrite(f'td2/ng/{i:05d}.jpg',np.uint8(np.clip(y,0,1)*255),[1,95])
