"softer red: the colour fades in with the colour of the paint instead of being cut out; the sharp detail stays"
import sys,os,glob,cv2,numpy as np
j=int(sys.argv[1]);f32=np.float32;cv2.setNumThreads(1);G=lambda x,s:cv2.GaussianBlur(x,(0,0),s);os.makedirs('td2/ng',exist_ok=True)
TH={2258:(.26,.50,34),2478:(.40,.64,26),2895:(.42,.66,46),2978:(.42,.66,24)}
for p in sorted(glob.glob('td2/ni/*.jpg'))[j::3]:
    i=int(p[-9:-4]);o=f'td2/ng/{i:05d}.jpg'
    if os.path.exists(o):continue
    n=next((v for k,v in TH.items() if k<=i<k+40),(.34,.60,46));x=cv2.imread(f'td2/fr/{i:05d}.png');J=cv2.imread(p).astype(f32)/255;h,w=J.shape[:2];x=cv2.bilateralFilter(x,7,28,5);b=cv2.resize(x,(w,h),interpolation=cv2.INTER_CUBIC).astype(f32)/255
    night=not 2250<i<3010;l=b@f32([.18,.50,.32]);wt=float(np.clip(np.percentile(l,99.3),.34,.85));g=np.clip((l-.03)/(wt*1.02),0,1)**(.74 if night else .82);g=.4*g+.6*g*g*(3-2*g)
    R=J.max(2);hf=np.clip(R-G(R,3.),-.16,.16);c=cv2.cvtColor(b,cv2.COLOR_BGR2HSV);H,S,V=c[...,0],c[...,1],c[...,2];u=np.clip((G(S,2.)-n[0])/(n[1]-n[0]),0,1);u=u*u*(3-2*u);hu=G(((H<n[2])|(H>325)).astype(f32),2.);m=G(u*np.clip(hu*1.6-.3,0,1)*np.clip((V-.07)/.13,0,1),2.)[...,None]
    r=np.clip(V/wt*.95+hf*1.1,0,1.2)[...,None];gg=np.clip(g+hf,0,1)[...,None]*f32([1.,.985,.985]);y=gg*(1-m)+m*(f32([.10,.055,.92])*r+np.clip(r-.95,0,1)*1.3);cv2.imwrite(o,np.uint8(np.clip(y,0,1)*255),[1,95])
