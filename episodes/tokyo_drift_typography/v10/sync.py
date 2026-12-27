import cv2,json,numpy as np
H=json.load(open('td8/hits.json'));p=None;D=[]
for a in range(0,1550,25):
    c=cv2.VideoCapture(f'td10/r/r{a:04d}.mp4')
    while 1:
        q,x=c.read()
        if not q:break
        s=cv2.resize(x,(96,54),interpolation=3).astype(float);D.append(0 if p is None else abs(s-p).mean());p=s
D=np.array(D);print('frames',len(D))
for lo,hi in((0,18.8),(18.8,54.9)):
    n=ok=0;R=[]
    for t,w in H:
        if w<.8 or not lo<=t<hi:continue
        i=int(np.ceil(t*25-1e-6));j=max(range(max(1,i-4),min(len(D),i+5)),key=lambda q:D[q])-i;n+=1;ok+=abs(j)<=1;R.append((t,j))
    print(lo,hi,'strong strokes',n,'picture moves most within one frame of it',ok,'others',[x for x in R if abs(x[1])>1])
print('mean change per frame, rap:',round(D[472:1370].mean(),1))
