import cv2,json,numpy as np,sys
from concurrent.futures import ProcessPoolExecutor as P
sys.path.insert(0,'td11')
def flow(a,b):
    D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);f=D.calc(a,b,None);return float(np.percentile(np.hypot(f[...,0],f[...,1]),80))*4
def g(x):return cv2.cvtColor(cv2.resize(x,(480,270),interpolation=3),cv2.COLOR_BGR2GRAY)
def src(n):
    import gr2;v=[k for k in (1,2,3) if n in json.load(open(f'n/u{k}.json'))][0];N=json.load(open(f'n/u{v}.json'))[n];U=gr2.UN[n];p=None;R=[]
    for i in U:
        x=g(cv2.imread(f'n/f/{n}{i:03d}.png'))
        if p is not None:R.append((N[i]-q,round(flow(p,x),1)))
        p=x;q=N[i]
    return n,R
def out(a):
    n,t0,t1,d=a;p=None;R=[];c=None
    for i in range(int(t0*25),int(t1*25)):
        if c is None or i%25==0:c=cv2.VideoCapture(f'{d}/r/r{i//25*25:04d}.mp4');c.set(1,i%25)
        x=g(c.read()[1])
        if p is not None:R.append(round(flow(p,x),1))
        p=x
    return n,R

W=(('mzB',2.4,3.6),('bus',4.55,5.2),('evB',5.7,6.5),('mzH',7.15,7.85),('two',9.7,11.2),('evo',11.5,12.75),('four',13.1,15.0),('dra',15.3,16.2),('drc',16.3,17.0),('rea',18.95,19.5),('fol',21.7,22.4),('cro',29.1,30.1),('pro',41.8,43.2),('neo',48.9,50.9),('thr',51.4,54.0))
if __name__=='__main__':
    cv2.setNumThreads(1);A=[w+(d,) for w in W for d in('td12','td13')]
    def sc(R):
        R=np.array(R)+.5;return np.mean(np.abs(np.diff(np.log(R)))),int(sum(1 for i in range(1,len(R)-1) if R[i]<.4*min(R[i-1],R[i+1])))
    with P(4) as e:
        for a,(n,R) in zip(A,e.map(out,A)):print(a[3],n,'uneven %.2f stops %d |'%sc(R),' '.join(f'{b:.0f}' for b in R))
