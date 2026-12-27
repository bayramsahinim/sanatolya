import cv2,json,numpy as np
K=[k for k,v in json.load(open('td7/kick.json')) if v>=.6];p=None;D=[]
for a in range(0,1550,25):
    c=cv2.VideoCapture(f'td7/r/r{a:04d}.mp4')
    while 1:
        q,x=c.read()
        if not q:break
        s=cv2.resize(x,(96,54),interpolation=3).astype(float);D.append(0 if p is None else abs(s-p).mean());p=s
D=np.array(D);print('frames',len(D));L=[]
for k in K:
    if k<18.9 or k>55:continue
    i=int(round(k*25));w=D[max(0,i-3):i+4];j=int(np.argmax(w))-3;L.append((k,round(j/25,2),round(float(w.max()/np.median(D[max(0,i-25):i+25])),1)))
print('drum, picture peak relative to it (s), strength against normal',L)
