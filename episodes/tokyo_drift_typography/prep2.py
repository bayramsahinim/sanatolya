import sys,os,cv2,numpy as np
j=int(sys.argv[1]);sys.argv=['x'];exec(open('ak/sr.py').read().split("if __name__")[0]);sys.path.insert(0,'td');from prep import paint,G
f32=np.float32;cv2.setNumThreads(1);J=[]
for a,b,k in((2309,2349,'e'),(1826,1845,'p'),(1935,1980,'r'),(2626,2678,'d')):J+=[(i,k) for i in range(a,b)]
for i,k in J[j::4]:
    if k=='p' or (k=='r' and i>1970):continue
    x=cv2.imread(f'td/hi/{i:05d}.jpg');a=cv2.imread(f'td/hi/{i:05d}_a.png',0).astype(f32)/255;a=np.clip((G(a,1.)-.42)/.40,0,1);h,w=a.shape
    n,L,st,c=cv2.connectedComponentsWithStats(np.uint8(a>.35));best=st[1:,4].max();keep=[q for q in range(1,n) if st[q,4]>(.12 if k=='d' else .5)*best and not(k=='p' and c[q][0]<.45*w)];mm=np.isin(L,keep).astype(np.uint8);a*=G(cv2.dilate(mm,np.ones((5,5),np.uint8)).astype(f32),1.2)
    if k in'ed':
        cs,_=cv2.findContours(np.uint8(a>.5),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)[-2:];ff=np.zeros((h,w),np.uint8);[cv2.drawContours(ff,[q],-1,255,-1) for q in cs if cv2.contourArea(q)<9000];a=np.maximum(a,G(ff.astype(f32)/255,1.)*(cv2.erode(np.uint8(a>.5),np.ones((3,3)))*0+1)*(G(ff.astype(f32)/255,1.)>.5))
    if k=='p':a[:,:int(.44*w)]*=np.linspace(0,1,int(.44*w))[None]**8 if i<1836 else 1
    b=x.astype(f32)/255
    o=paint(np.uint8(np.clip(b*(1.25 if k in'pr' else 1.12),0,1)*255),True,2.,99.6,.72,st=.27 if k in'er' else .36)
    cv2.imwrite(f'td/sp/{i:05d}.jpg',np.uint8(np.clip(o,0,1)*255),[1,95]);cv2.imwrite(f'td/sp/{i:05d}.png',np.uint8(a*255))
for i in (list(range(5960,6014))+list(range(908,970)))[j::4]:
    if os.path.exists(f'td/ni/{i:05d}.jpg'):continue
    x=one(cv2.imread(f'td/fr/{i:05d}.png'),.5);b=x.astype(f32)/255;l=b@f32([.18,.50,.32]);night=i<2000;g=np.clip((l-.035)/(.62 if night else .60),0,1)**.80;g=.4*g+.6*g*g*(3-2*g);s=cv2.cvtColor(b,cv2.COLOR_BGR2HSV);H,S,V=s[...,0],s[...,1],s[...,2]
    mk=G((((H<50)|(H>320))&(S>.45)).astype(f32)*np.clip((V-.16)/.2,0,1),1.6)[...,None];o=g[...,None]*f32([1.,.985,.985]);o=o*(1-mk)+mk*(f32([.085,.045,.86])*np.clip(V*1.5,0,1.2)[...,None]+np.clip(V-.8,0,1)[...,None]*1.6)
    cv2.imwrite(f'td/ni/{i:05d}.jpg',np.uint8(np.clip(o,0,1)*255),[1,94])
