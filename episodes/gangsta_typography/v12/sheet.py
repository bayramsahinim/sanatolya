import cv2,numpy as np,sys
f=sys.argv[1] if len(sys.argv)>1 else 'v12/full.mp4';c=cv2.VideoCapture(f);o=[];l=[];p=None;j=[];n=0
while 1:
    q,x=c.read()
    if not q:break
    s=cv2.resize(x,(96,54),interpolation=3).astype(float);l.append(s.mean())
    if p is not None:j.append(np.abs(s-p).mean())
    p=s
    if n%4==0:y=cv2.resize(x,(384,216),interpolation=3);cv2.putText(y,f'{n/25:.2f}',(4,16),0,.5,(0,255,0),1);o.append(y)
    n+=1
j=np.array(j);print(n,'frames; biggest changes',[(round((i+1)/25,2),round(float(j[i]),1)) for i in np.argsort(-j)[:16]])
for k in range(0,2):
    z=o[k*90:(k+1)*90]
    while len(z)%6:z.append(z[0]*0)
    cv2.imwrite(f'v12/m{k}.jpg',np.vstack([np.hstack(z[i:i+6]) for i in range(0,len(z),6)]),[1,88])
