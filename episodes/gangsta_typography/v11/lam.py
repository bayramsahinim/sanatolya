import cv2,numpy as np,sys,os,onnxruntime as ort
sys.path.insert(0,'v11');import clean as K;from clean import rd,tmask,BOX,CUT
o=ort.SessionOptions();o.intra_op_num_threads=1;L=ort.InferenceSession('v11/lama/lama.onnx',o,providers=['CPUExecutionProvider']);f32=np.float32
R={}
def raw(i):
    if i not in R:R[i]=tmask(rd(i)) if 1<=i<=562 else (np.zeros((1280,720),np.uint8),None)
    return R[i]
def tight(i):
    x=rd(i);M,b=raw(i);M=M.copy();a=max(c for c in CUT if c<=i);e=min(c for c in CUT if c>i)
    # the same word in the next frames sits in the same place: collect strokes one frame missed
    for j in(-2,-1,1,2):
        if a<=i+j<e and raw(i+j)[1] is not None:
            q=raw(i+j)[1]
            if b is None or (abs(q[0]-b[0])<22 and abs(q[1]-b[1])<22 and abs(q[2]-b[2])<9):M|=raw(i+j)[0]
    if not M.any():return M
    # soft light around the letters
    ys,xs=np.where(M>0);h=np.percentile(ys,96)-np.percentile(ys,4);m=cv2.dilate(M,cv2.getStructuringElement(2,(11,13 if h<52 else 25)));return m
def lama(i,m):
    x=rd(i);y0=392;x0=104;c=x[y0:y0+512,x0:x0+512];k=m[y0:y0+512,x0:x0+512]
    if not k.any():return x
    r=L.run(None,{L.get_inputs()[0].name:(c[...,::-1].astype(f32)/255).transpose(2,0,1)[None],L.get_inputs()[1].name:(k>0).astype(f32)[None,None]})[0][0].transpose(1,2,0)[...,::-1]
    if r.max()<3:r=r*255
    a=cv2.GaussianBlur(cv2.dilate(k,np.ones((3,3),np.uint8)).astype(f32)/255,(0,0),1.2)[...,None];x=x.copy();x[y0:y0+512,x0:x0+512]=np.uint8(np.clip(c*(1-a)+r*a,0,255));return x
if __name__=='__main__':
    if sys.argv[1]=='t':
        z=[]
        for i in map(int,sys.argv[2:]):
            m=tight(i);x=rd(i);g=x.copy();g[m>0]=(0,255,0);y=lama(i,m);q=np.vstack([v[520:760,190:530] for v in(x,g,y)]);cv2.putText(q,str(i),(4,24),0,.8,(0,255,0),2);z.append(q)
        cv2.imwrite(f'v11/lt{sys.argv[2]}.jpg',np.hstack(z))
    else:
        os.makedirs('v11/lm',exist_ok=True)
        for i in range(int(sys.argv[2]),int(sys.argv[3])+1):cv2.imwrite(f'v11/lm/{i:04d}.png',lama(i,tight(i)))
