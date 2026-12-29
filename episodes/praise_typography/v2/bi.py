"fine edges: BiRefNet on a crop round the person, held to the person the tracker found"
import openvino as ov,numpy as np,cv2,time,os,sys;sys.path.insert(0,'pl');from shots import S,RNG
f=np.float32;os.makedirs('pl/m',exist_ok=True);m=None
def sam(n,a,b,j):
    r=lambda i:cv2.imread(f'pl/s/{n}_{i:05d}.png',0)
    x=r(j)
    if x is not None:return x.astype(f)/255
    p,q=r(j-1),r(j+1);p=q if p is None else p;q=p if q is None else q;return np.maximum(p,q).astype(f)/255
def load():
    global m
    if m is None:m=ov.Core().compile_model('models/bi.onnx','CPU',{'INFERENCE_PRECISION_HINT':'bf16','INFERENCE_NUM_THREADS':int(os.environ.get('TH','4'))})
    return m
def one(n,c,a,b,j):
    x=cv2.imread(f'pl/f/{c}/{j:05d}.jpg');s=cv2.resize(sam(n,a,b,j),(1920,1080),interpolation=2);w=s>.5;N,lab,st,_=cv2.connectedComponentsWithStats(np.uint8(w));k=[i for i in range(1,N) if st[i,4]>2500]
    if not k:return np.zeros((1080,1920),np.uint8)
    w=np.isin(lab,k)
    if n in('point','pray','spin','walk','hood','pdoor','rap'):
        z=cv2.blur(x,(7,7)).astype(f)/255;bb,mm,rr=z[...,0],z[...,1],z[...,2];mx=z.max(2);Y=((mx-z.min(2))/(mx+.03)>.74)&(rr>.26)&((mm-bb)/(rr-bb+.02)>.16)&((mm-bb)/(rr-bb+.02)<.85);Y=cv2.morphologyEx(np.uint8(Y),2,np.ones((7,7)));N2,l2,s2,_=cv2.connectedComponentsWithStats(Y);w=w|np.isin(l2,[i for i in range(1,N2) if s2[i,4]>5000])
    w=cv2.morphologyEx(cv2.copyMakeBorder(np.uint8(w),80,80,80,80,cv2.BORDER_REPLICATE),3,cv2.getStructuringElement(2,(61,61)))[80:-80,80:-80]>0
    if n=='pray':
        u=np.cumsum(w,0)>0;w=cv2.morphologyEx(np.uint8(u),3,np.ones((1,61)))>0
    ys,xs=np.where(w);y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max();p=int(.10*max(y1-y0,x1-x0))+20;y0,y1,x0,x1=max(0,y0-p),min(1080,y1+p),max(0,x0-p),min(1920,x1+p)
    if n=='hands':y0,y1,x0,x1=0,1080,0,1920
    q=x[y0:y1,x0:x1];h,W=q.shape[:2];L=q.astype(f)/255;L=np.uint8(255*L**.7);L=cv2.resize(L,(1024,1024),interpolation=3 if max(h,W)>1024 else 2)[...,::-1]/255.;L=((L-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(f);M=load();r=M(L)[len(M.outputs)-1][0,0]
    if r.max()>1.01 or r.min()<-.01:r=1/(1+np.exp(-r))
    A=np.zeros((1080,1920),f);A[y0:y1,x0:x1]=cv2.resize(r,(W,h),interpolation=2).clip(0,1);u=np.uint8(w);E=lambda z:cv2.getStructuringElement(2,(z,z));g=cv2.GaussianBlur(cv2.dilate(u,E(17)).astype(f),(0,0),4);co=cv2.GaussianBlur(cv2.erode(np.uint8(cv2.resize(s,(1920,1080))>.85),E(23),borderValue=1).astype(f),(0,0),3);g=1. if n=='hands' else np.clip(g*1.2,0,1);co=co if n not in('hands','pray') else 0
    return np.uint8(np.maximum(A*g,co)*255+.5)
if __name__=='__main__':
    for n in sys.argv[1:]:
        t0=time.time()
        while not (os.path.exists(f'pl/s/{n}.ok')):
            time.sleep(3)
        c,a,b=S[n][:3];a1,b1=RNG.get(n,(a,b));t=time.time()
        for j in range(a1,b1+1):
            o=f'pl/m/{n}_{j:05d}.png'
            if not os.path.exists(o):cv2.imwrite(o,one(n,c,a,b,j))
        print(n,b-a+1,round(time.time()-t),flush=True)
    print('DONE',flush=True)
