import cv2,json,numpy as np,sys
sys.path.insert(0,'td11');import gr2
c=cv2.VideoCapture('n/3.mov');c.set(1,1858);L=None;U=[]
for i in range(1858,1916):
    q,x=c.read()
    if 1883<=i<1896:L=None;continue
    s=cv2.resize(x,(160,90),interpolation=3).astype(float)
    if L is None or abs(s-L).mean()>.35:U.append((i,x));L=s
for i,(n,x) in enumerate(U):cv2.imwrite(f'n/f/evf{i:03d}.png',x,[16,1])
N=[n for n,_ in U];print(N)
gr2.UN['evf']=list(range(len(U)));F=[1860,1880,1896,1912];B=[(0,.62),(.12,.76),(.20,.88),(0,.66)]
P=dict(h=[-14,20],s=[.28,.46],v=[.035,.08],hy=[.45,.62],box=[[i,np.interp(n,F,[b[0] for b in B])*1920,150,np.interp(n,F,[b[1] for b in B])*1920,960] for i,n in enumerate(N)])
gr2.P['evf']=P;R=[]
for i in range(len(U)):
    y=np.uint8(gr2.grade('evf',i)[0]*255+.5);cv2.imwrite(f'td11/g/evf{i:03d}.png',y,[16,1]);y=cv2.resize(y,(480,270),interpolation=3);cv2.putText(y,f'{i}:{N[i]}',(5,20),0,.6,(0,255,0),2);R.append(y)
while len(R)%5:R.append(R[0]*0)
cv2.imwrite('td12/d.jpg',np.vstack([np.hstack(R[k:k+5]) for k in range(0,len(R),5)]))
q=np.load('td9/p/uni.npy');print(q.shape)
