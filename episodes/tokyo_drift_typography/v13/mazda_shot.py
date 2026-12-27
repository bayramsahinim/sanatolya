import cv2,json,numpy as np,sys
cv2.setNumThreads(2);sys.path.insert(0,'td11');sys.path.insert(0,'td13');import gr2,tl
c=cv2.VideoCapture('clip3.mov');c.set(1,455);L=None;U=[]
for i in range(455,500):
    x=c.read()[1];s=cv2.resize(x,(160,90),interpolation=3).astype(float)
    if L is None or abs(s-L).mean()>.12:U.append((i,x));L=s
N=[n for n,_ in U];print(N)
for i,(n,x) in enumerate(U):cv2.imwrite(f'n/f/drc{i:03d}.png',x,[16,1])
gr2.UN['drc']=list(range(len(U)));gr2.P['drc']=dict(h=[-14,50],s=[.30,.48],v=[.03,.07],hy=[.45,.62],gm=.62,pg=.55,box=[[a,250,350,x-2,y] for a,x,y in((0,1376,722),(3,1541,728),(6,1549,736),(9,1520,750),(12,1483,765),(15,1410,785),(18,1289,805),(21,1289,815),(24,1318,830),(27,1448,850),(30,1546,860),(33,1636,870),(37,1850,890))])
R=[]
for i in range(len(U)):
    y=gr2.grade('drc',i)[0];y=np.uint8(np.clip((y-.045)/.955,0,1)*255+.5);cv2.imwrite(f'td11/g/drc{i:03d}.png',y,[16,1])
    if i%3==0:R.append(cv2.resize(y,(800,450),interpolation=3))
while len(R)%3:R.append(R[0]*0)
cv2.imwrite('td13/f/i.jpg',np.vstack([np.hstack(R[k:k+3]) for k in range(0,len(R),3)]))
J=json.load(open('td13/tl.json'));J['drc']=tl.one(('drc',N))[1];print(J['drc']);json.dump(J,open('td13/tl.json','w'))
