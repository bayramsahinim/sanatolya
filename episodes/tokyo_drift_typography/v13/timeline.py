"true time of every film frame: doubled frames go, a gap with twice the movement counts as two film frames"
import cv2,json,numpy as np,sys,glob
from concurrent.futures import ProcessPoolExecutor as P
sys.path.insert(0,'td11')
def g(p):return cv2.cvtColor(cv2.resize(cv2.imread(p),(480,270),interpolation=3),cv2.COLOR_BGR2GRAY)
def one(a):
    n,N=a;cv2.setNumThreads(1);X=[g(f'td11/g/{n}{i:03d}.png') for i in range(len(N))];D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    def df(a,b):
        d=cv2.resize(cv2.absdiff(a,b).astype(np.float32),(16,9),interpolation=cv2.INTER_AREA);return float(np.sort(d.ravel())[-14:].mean())
    d=[df(X[i],X[i+1]) for i in range(len(X)-1)];K=[0]
    for i in range(1,len(X)):
        w=[d[j] for j in range(max(0,i-5),min(len(d),i+4)) if j!=i-1];m=np.median([q for q in w if q>.3*max(np.median(w),.3)] or [1])
        if d[i-1]>=.22*m:K.append(i)
    F=[]
    for a,b in zip(K,K[1:]):f=D.calc(X[a],X[b],None);F.append(float(np.percentile(np.hypot(f[...,0],f[...,1]),96)))
    M=[0]
    for q,(a,b) in enumerate(zip(K,K[1:])):
        s=N[b]-N[a];w=[F[j] for j in range(max(0,q-4),min(len(F),q+5)) if j!=q and N[K[j+1]]-N[K[j]]<=3];r=F[q]/max(np.median(w) if w else F[q],.05);dup=b-a>1;M.append(M[-1]+(max(2,round(s/2.5)) if s>=4 and (r>1.4 or F[q]<1.5 or dup and (r>1.15 or F[q]>45)) else 1))
    return n,dict(K=K,M=M,n=len(N))
if __name__=='__main__':
    import gr2
    J={}
    for v in(1,2,3):
        for n,L in json.load(open(f'n/u{v}.json')).items():
            c=len(glob.glob(f'td11/g/{n}[0-9][0-9][0-9].png'));J[n]=[L[i] for i in gr2.UN[n]][:c]
    U=json.load(open('n/u2.json'))['maz'];J['mzh']=[U[i] for i in gr2.UN['maz']][97:112];J['bkn']=J['blk'];J['eva']=[1860,1864,1866,1869,1871,1874,1876,1879];J['evb']=[1896,1899,1901,1904,1906,1909]
    with P(4) as e:R=dict(e.map(one,J.items()))
    json.dump(R,open('td13/tl.json','w'))
    for n,q in R.items():print(n,q['n'],'kept',len(q['K']),'film length',q['M'][-1],'container/2.5',round((J[n][q['K'][-1]]-J[n][0])/2.5,1),'gaps',sum(1 for a,b in zip(q['M'],q['M'][1:]) if b-a>1))
