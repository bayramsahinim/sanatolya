import cv2,numpy as np,os
os.chdir('./pl');o=[]
for j in range(2024,2047):
    f=f'm/hands_{j:05d}.png';m=cv2.imread('m1/'+f[2:],0)
    if m is None:continue
    x=cv2.blur(cv2.imread(f'f/3/{j:05d}.jpg').astype(np.float32)/255,(7,7));k=m>110
    d=np.uint8(k&(x[...,2]-x[...,0]<(.06 if j>2039 else .035)));d[:,(900 if j>2040 else 740):]=0
    if j<2040:d[:790]=0
    d=cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((9,9)));n,l,st,_=cv2.connectedComponentsWithStats(d);out=cv2.dilate(np.uint8(~k),np.ones((9,9)));rm=np.zeros_like(d)
    for i in range(1,n):
        if st[i,4]>700 and (out&(l==i)).sum()>50:rm|=np.uint8(l==i)
    y=m.astype(np.float32)
    if rm.any():
        near=cv2.dilate(rm,np.ones((41,41)));rm=cv2.dilate(rm,np.ones((13,13)))&np.uint8(x[...,2]-x[...,0]<.13);w=np.uint8(k)&(1-rm);w=np.where(near>0,cv2.morphologyEx(w,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(19,19)),borderType=cv2.BORDER_REPLICATE),w)
        n,l,st,_=cv2.connectedComponentsWithStats(w);b=np.uint8(l==1+np.argmax(st[1:,4]));z=cv2.GaussianBlur(cv2.dilate(rm,np.ones((25,25))).astype(np.float32),(0,0),6);g=cv2.GaussianBlur(b.astype(np.float32),(0,0),2.2);g=np.clip((g-.3)/.5,0,1);y=y*(1-z)+np.minimum(y,255*g)*z
        y=y*np.clip(cv2.GaussianBlur(cv2.dilate(b,np.ones((15,15))).astype(np.float32),(0,0),2)*1.2,0,1)
    cv2.imwrite(f,np.uint8(y))
