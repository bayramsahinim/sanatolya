import cv2,numpy as np
r=np.random.RandomState(5);W=1600;H=2600;m=np.zeros((H*2,W*2),np.uint8);c=np.array([W,1300.])
for a in np.linspace(-3.45,.32,9)+r.uniform(-.08,.08,9):
    L=r.uniform(1100,1400);d=np.array([np.cos(a),np.sin(a)]);t=np.linspace(0,1,70);P=c+np.outer(t*L,d)+np.outer(t**2*L*.42,[0,1]);cv2.polylines(m,[P.astype(int)],False,255,18)
    for i in range(8,70,2):
        T=P[i]-P[i-1];T/=np.hypot(*T);n=np.array([-T[1],T[0]]);l=235*np.sin(np.pi*min(1,.12+.86*t[i]))**.7*r.uniform(.8,1.1)
        for s in(-1,1):
            e=P[i]+T*l*.6+n*s*l*.75+np.array([0,l*.25]);b=T*13;cv2.fillConvexPoly(m,np.array([P[i]-b,P[i]+b,e]).astype(int),255)
cv2.line(m,(W,1300),(W+190,H*2),255,60);m=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA)
cv2.imwrite('b/p/gobo.png',np.dstack([m*0]*3+[m]));cv2.imwrite('b/g.jpg',255-m[::2,::2])
