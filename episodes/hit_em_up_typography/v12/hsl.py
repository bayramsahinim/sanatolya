"slow motion for the chorus: in-between pictures, only the part of the picture where he is"
import onnxruntime as o,cv2,numpy as np,sys,os,time
sys.path.insert(0,'h7');from hmap import need
j,n=int(sys.argv[1]),int(sys.argv[2]);s=o.SessionOptions();s.intra_op_num_threads=int(os.environ.get('TH',2));m=o.InferenceSession('rife/rife49.onnx',s);P=lambda x:(x[...,::-1].astype(np.float32)/255).transpose(2,0,1)[None]
def L(k,i):
    f=f'h3/u/{k.lower() if k=="E" else k}{i:04d}.jpg'
    if k=='E' and not os.path.exists(f):f=f'h2/u/e{i:04d}.jpg'
    for _ in range(400):
        x=cv2.imread(f)
        if x is not None:return x
        time.sleep(5)
def box(x):
    w=cv2.resize(x,(640,480),interpolation=3).min(2);w[:9]=255;w[-3:]=255;w[:,:10]=255;w[:,-10:]=255;y,q=np.where(cv2.morphologyEx(np.uint8(w<175),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))>0);return q.min()*4,q.max()*4,y.min()*4,y.max()*4
os.makedirs('h7/z',exist_ok=True);T=need();G=sorted({(k,p//24) for k,p in T});c={}
for z,(k,a) in enumerate(G):
    if z%n!=j:continue
    ps=[p for q,p in T if q==k and p//24==a and not os.path.exists(f'h7/z/{k}{p:04d}.jpg')]
    if not ps:continue
    A,B=L(k,a),L(k,a+1);b=np.array([box(A),box(B)]);x0,x1,y0,y1=max(0,b[:,0].min()-70),min(2560,b[:,1].max()+70),max(0,b[:,2].min()-60),min(1920,b[:,3].max()+60);w=min(2560,-(-(x1-x0)//64)*64);h=min(1920,-(-(y1-y0)//64)*64);x0=min(x0,2560-w);y0=min(y0,1920-h);S=(slice(y0,y0+h),slice(x0,x0+w))
    for p in ps:
        t=time.time();u=p%24/24;c=np.uint8(np.clip(m.run(None,{'img0':P(A[S]),'img1':P(B[S]),'timestep':np.array([u],np.float32)})[0][0].transpose(1,2,0)[...,::-1],0,1)*255+.5);O=(A if u<.5 else B).copy();f=np.ones((h,w),np.float32);r=24;e=np.minimum(np.minimum(np.arange(w),w-1-np.arange(w))[None,:],np.minimum(np.arange(h),h-1-np.arange(h))[:,None]);f=np.clip(e/r,0,1)[...,None];O[S]=np.uint8(O[S]*(1-f)+c*f+.5);g=f'h7/z/{k}{p:04d}.jpg';cv2.imwrite(g[:-4]+f'_{j}.t.jpg',O,[1,95]);os.rename(g[:-4]+f'_{j}.t.jpg',g);print(k,p,w,h,round(time.time()-t,1),flush=True)
