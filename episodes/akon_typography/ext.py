import cv2,json
S=dict(A=(131.71,133.47),B=(193.4,195.3),C=(208.33,209.54),C2=(205.79,206.88),D=(142.27,144.95),E=(148.75,151.12),F=(213.42,214.59),G=(153.82,155.24),H=(219.8,221.1))
c=cv2.VideoCapture('ak/clip.mp4');f=24000/1001;J={}
for k,(a,b) in S.items():
    i0,i1=int(a*f)+1,int(b*f);c.set(1,i0);J[k]=(i0,i1)
    for i in range(i0,i1+1):q,x=c.read();cv2.imwrite(f'ak/f/{i:05d}.png',x[:,120:840])
json.dump(J,open('ak/shots.json','w'));print(J,sum(b-a+1 for a,b in J.values()))
