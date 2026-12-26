import cv2,json,numpy as np,glob
c=cv2.VideoCapture(glob.glob('uploads/clip.mp4')[0]);p=None;C=[0];i=0
while 1:
    q,x=c.read()
    if not q:break
    s=cv2.resize(x[70:470],(48,20),interpolation=3).astype(np.float32);h=cv2.calcHist([cv2.resize(x[70:470],(160,66))],[0,1,2],None,[6]*3,[0,256]*3).ravel();h/=h.sum()
    if p is not None:
        d=abs(s-p[0]).mean();e=np.minimum(h,p[1]).sum()
        if ((d>14 and e<.75) or e<.45) and i-C[-1]>4:C.append(i)
    p=(s,h);i+=1
C.append(i);json.dump(C,open('td/cuts.json','w'));print(i,len(C))
print([ (C[k],C[k+1]-C[k]) for k in range(len(C)-1)])
