import cv2,numpy as np,os
os.chdir('.')
for j in range(300,325):
    f=f'pl/m/rap_{j:05d}.png';m=cv2.imread(f,0);w=np.uint8(m>110)
    N,l,st,_=cv2.connectedComponentsWithStats(w);w=np.uint8(l==1+np.argmax(st[1:,4]));P=60
    q=cv2.copyMakeBorder(w,P,P,P,P,cv2.BORDER_CONSTANT,value=0)
    c=np.where(w[-3:].any(0))[0];r=np.where(w[:,-3:].any(1))[0]
    if len(c):q[-P:,P+c.min():]=1
    if len(r):q[P+r.min():,-P:]=1
    q=cv2.morphologyEx(q,3,cv2.getStructuringElement(2,(47,47)));h=q.copy();z=np.zeros((h.shape[0]+2,h.shape[1]+2),np.uint8);cv2.floodFill(h,z,(0,0),2);full=np.uint8(h!=2)[P:-P,P:-P]
    k=np.uint8(q[P:-P,P:-P]|full);g=cv2.GaussianBlur(cv2.erode(k,np.ones((5,5)),borderValue=1).astype(np.float32),(0,0),1.6)
    keep=cv2.GaussianBlur(cv2.dilate(k,np.ones((9,9))).astype(np.float32),(0,0),2)
    cv2.imwrite(f,np.uint8(np.maximum(np.minimum(m,255*np.clip(keep,0,1)),255*g)))
