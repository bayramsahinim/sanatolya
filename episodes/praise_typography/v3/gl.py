import cv2,numpy as np
S='pl/'
x=cv2.imread(S+'w/g21.jpg');h,w=x.shape[:2]
P=cv2.copyMakeBorder(x,500,900,300,500,cv2.BORDER_CONSTANT,value=(255,255,255))
c=((740*2.277+300+1250*2.277+300)/2,(610*2.277+500+440*2.277+500)/2);M=cv2.getRotationMatrix2D(c,-15,1.);P=cv2.warpAffine(P,M,(P.shape[1],P.shape[0]),flags=2,borderValue=(255,255,255))
g=cv2.cvtColor(P,6).astype(np.float32)/255;np.save(S+'w/gc.npy',np.array(c))
b=cv2.GaussianBlur(g,(0,0),3);d=np.uint8(b<.375);d=cv2.morphologyEx(d,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(81,81)));k,L,st,ce=cv2.connectedComponentsWithStats(d)
o=np.argsort(-st[1:,4])[:2]+1;print(P.shape,st[o],ce[o]);Mk=[]
for i in sorted(o,key=lambda i:ce[i][0]):
    q=cv2.convexHull(np.vstack(cv2.findContours(np.uint8(L==i),0,2)[0]));m=np.zeros(g.shape,np.uint8);cv2.fillPoly(m,[q],255);Mk.append(m)
cv2.imwrite(S+'w/gg.png',np.uint8(g*255));cv2.imwrite(S+'w/gl.png',Mk[0]);cv2.imwrite(S+'w/gr.png',Mk[1])
v=cv2.cvtColor(np.uint8(g*255),8);v[...,2]=np.maximum(v[...,2],np.uint8((Mk[0]+Mk[1])*.5));cv2.imwrite(S+'q/a.jpg',v[1250:2200,1350:3750])
