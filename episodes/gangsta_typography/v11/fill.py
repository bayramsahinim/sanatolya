import cv2,numpy as np,sys
sys.path.insert(0,'v11');from clean import rd,CUT
cv2.setNumThreads(1);f32=np.float32
S=np.unpackbits(np.load('v11/mask.npz')['S'],axis=2,count=720)
A,B=480,820   # working strip
D=cv2.DISOpticalFlow_create(1);
def shot(i):
    for a,b in zip(CUT[:-1],CUT[1:]):
        if a<=i<b:return a,b-1
def pre(i):
    x=rd(i)[A:B];m=S[i-1][A:B];s=cv2.resize(x,None,fx=.5,fy=.5,interpolation=3);sm=cv2.dilate(np.uint8(cv2.resize(m,(360,170),interpolation=0)),np.ones((5,5),np.uint8))
    return x,m,cv2.cvtColor(cv2.inpaint(s,sm,5,cv2.INPAINT_TELEA),6),sm
C={}
KS=[k*g for k in list(range(1,11))+[12,14,17,20,24,28,33] for g in(-1,1)]
def get(i):
    if i not in C:C[i]=pre(i)
    return C[i]
gy,gx=np.mgrid[0:B-A,0:720].astype(f32)
def pred(i,MK):
    "what the strip should look like, from the neighbouring frames of the same shot"
    a,b=shot(i);x,_,g,_=get(i);m=MK(i);sm=np.uint8(cv2.resize(cv2.dilate(m,np.ones((9,9),np.uint8)),(360,170),interpolation=0));X=[];W=[]
    ks=[k for k in KS if a<=i+k<=b]
    for k in ks:
        y,_,h,_=get(i+k);n=MK(i+k);fl=D.calc(g,h,None);v=((1-sm)+.02).astype(f32);w=cv2.GaussianBlur(v,(0,0),5)
        wf=cv2.GaussianBlur(fl*v[...,None],(0,0),5)/w[...,None];fl=np.where(sm[...,None]>0,wf,fl);fl=cv2.resize(fl,(720,B-A))*2
        X.append(cv2.remap(y,gx+fl[...,0],gy+fl[...,1],1,borderMode=1));W.append(cv2.remap(cv2.dilate(n,np.ones((5,5),np.uint8)).astype(f32),gx+fl[...,0],gy+fl[...,1],1,borderMode=1)<.05)
    X=np.array(X,f32);W=np.array(W);M=np.where(W[...,None],X,np.nan)
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter('ignore');med=np.nanmedian(M,0)
    d=np.abs(X-np.nan_to_num(med)).sum(3);wt=W*np.exp(-d/24)*np.exp(-np.abs(np.array(ks))/3.5)[:,None,None];s=wt.sum(0);r=(X*wt[...,None]).sum(0)/np.maximum(s,1e-6)[...,None]
    bad=(s<1e-4)|np.isnan(med[...,0]);return np.nan_to_num(r),bad
def m1(i):return get(i)[1]
import os
def mask2(i):
    "second look: whatever differs from the prediction close to the word is caption or its glow"
    r,bad=pred(i,m1);x=get(i)[0].astype(f32);m=get(i)[1];d=np.abs(cv2.GaussianBlur(x,(0,0),1.2)-cv2.GaussianBlur(r,(0,0),1.2)).max(2)
    near=cv2.dilate(m,cv2.getStructuringElement(2,(45,41)));q=np.uint8((d>15)&~bad&(near>0));q=cv2.morphologyEx(q,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    n,l,st,_=cv2.connectedComponentsWithStats(cv2.dilate(q,np.ones((5,5),np.uint8)));o=np.zeros_like(q)
    for a in range(1,n):
        if st[a][4]>60 and (m[l==a]).any():o[(l==a)]=1
    core=cv2.erode(m,cv2.getStructuringElement(2,(9,11)))
    return np.uint8(cv2.dilate(o|core,cv2.getStructuringElement(2,(7,9)))>0)
def m2(i):
    f=f'v11/m2/{i:04d}.png';return np.uint8(cv2.imread(f,0)>0)
def fill(i):
    m=m2(i);r,bad=pred(i,m2);x=get(i)[0];hole=np.uint8(bad&(m>0));r=np.uint8(np.clip(r,0,255))
    al=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5),np.uint8)).astype(f32),(0,0),1.5)[...,None]
    r=np.where(bad[...,None],x,r)
    # match brightness on the rim of the mask
    ring=(cv2.dilate(m,np.ones((17,17),np.uint8))>0)&(m==0)&~bad;w=cv2.GaussianBlur(ring.astype(f32),(0,0),14)+1e-4
    df=cv2.GaussianBlur((x.astype(f32)-r)*ring[...,None],(0,0),14)/w[...,None];base=x*(1-al)+(r+np.clip(df,-25,25))*al;base=np.uint8(np.clip(base,0,255))
    if hole.any():base=cv2.inpaint(base,cv2.dilate(hole,np.ones((3,3),np.uint8)),4,cv2.INPAINT_TELEA)
    o=rd(i);o[A:B]=base;return o,hole.sum()/max(1,m.sum())
if __name__=='__main__':
    I=range(int(sys.argv[2]),int(sys.argv[3])+1);os.makedirs('v11/m2',exist_ok=True)
    for i in I:
        if sys.argv[1]=='m':cv2.imwrite(f'v11/m2/{i:04d}.png',mask2(i)*255)
        else:cv2.imwrite(f'v11/cl/{i:04d}.png',fill(i)[0])
        for k in [k for k in C if k<i-36 or k>i+36]:C.pop(k)
