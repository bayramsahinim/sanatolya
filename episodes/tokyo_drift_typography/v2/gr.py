"enlarge the chosen shots and grade them: black, white, and every warm panel red"
import sys,os,cv2,numpy as np,time
j=int(sys.argv[1]);sys.argv=['x'];exec(open('ak/sr.py').read().split("if __name__")[0]);cv2.setNumThreads(1);f32=np.float32
G=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
R=[(270,312,1),(410,436,1),(1371,1411,1),(1594,1634,1),(2140,2188,1),(2258,2283,0),(2478,2512,0),(2895,2926,0),(2978,3008,0),(4942,4974,1),(5283,5306,1),(5382,5428,1),(5455,5503,1),(5540,5590,1),(5664,5695,1),(6520,6545,1),(7210,7222,1),(1238,1264,1)]
J=[(i,n) for a,b,n in R for i in range(a,b)];t=time.time()
for i,n in J[j::4]:
    p=f'td2/ni/{i:05d}.jpg'
    if os.path.exists(p) or not os.path.exists(f'td2/fr/{i:05d}.png'):continue
    x=one(cv2.imread(f'td2/fr/{i:05d}.png'),.55);b=x.astype(f32)/255;l=b@f32([.18,.50,.32]);w=float(np.clip(np.percentile(l,99.3),.34,.85))
    g=np.clip((l-.03)/(w*1.02),0,1)**(.74 if n else .82);g=.4*g+.6*g*g*(3-2*g);s=cv2.cvtColor(b,cv2.COLOR_BGR2HSV);H,S,V=s[...,0],s[...,1],s[...,2]
    mk=G((((H<(46 if n else 30))|(H>325))&(S>(.45 if n else .52))).astype(f32)*np.clip((V-.10)/.12,0,1),1.5)[...,None];r=np.clip(V/w*.92,0,1.15)[...,None];o=g[...,None]*f32([1.,.985,.985]);o=o*(1-mk)+mk*(f32([.10,.055,.90])*r+np.clip(V/w-1.,0,1)[...,None]*1.2)
    cv2.imwrite(p,np.uint8(np.clip(o,0,1)*255),[1,95])
print('done',j,time.time()-t)
