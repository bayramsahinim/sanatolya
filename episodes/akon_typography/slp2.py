import cv2,numpy as np
f=np.float32;G=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
u=cv2.imread('ak/slp.png').astype(f)/255;a=cv2.imread('ak/slp_a.png',0).astype(f)/255
q=np.zeros(a.shape,np.uint8);cv2.fillPoly(q,[np.int32([(138,770),(230,850),(720,850),(680,1064),(128,1064),(134,860)])],255);a=np.maximum(a,G(q.astype(f)/255,1.5))
q[:]=0;cv2.fillPoly(q,[np.int32([(1172,800),(1240,800),(1240,1064),(1062,1064),(1120,985),(1150,905)])],255);a*=1-G(q.astype(f)/255,1.5)
a=np.clip((a-.3)/.55,0,1);g=u@f([.18,.50,.32]);g=np.clip((g-.03)/.80,0,1)**.72;g=g*.5+.5*g*g*(3-2*g)
hs=cv2.cvtColor(u,cv2.COLOR_BGR2HSV);p=np.zeros(a.shape,np.uint8);cv2.fillPoly(p,[np.int32([(960,640),(1060,590),(1200,700),(1200,1064),(665,1064),(672,905),(1018,872),(1022,780)])],255);p=G(p.astype(f)/255,2.)
np.save('ak/P5.npy',np.dstack([g,a,p]).astype(np.float16))
