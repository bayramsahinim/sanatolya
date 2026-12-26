import cv2,json,numpy as np,sys,os
J=dict(A=(3158,3200),B=(4643,4682),C=(4995,5023),C2=(4935,4960),D1=(3412,3442),D2=(3443,3471),E1=(3567,3593),E2=(3594,3623),F=(5117,5145),G=(3688,3722),W=(5367,5392))
def D(s):   # shot boundaries inside D and E are checked by difference
    a,b=J[s];x=[cv2.resize(cv2.imread(f'ak/f/{i:05d}.png'),(48,36)).astype(float) for i in range(a,b+1)];return [a+i+1 for i in range(len(x)-1) if abs(x[i+1]-x[i]).mean()>25]
if sys.argv[1]=='chk':
    print({k:D(k) for k in J});print([i for i in range(3412,3476) if os.path.exists(f'ak/f/{i:05d}.png') and i>3412 and abs(cv2.imread(f'ak/f/{i:05d}.png').astype(float)-cv2.imread(f'ak/f/{i-1:05d}.png')).mean()>25],[i for i in range(3568,3624) if abs(cv2.imread(f'ak/f/{i:05d}.png').astype(float)-cv2.imread(f'ak/f/{i-1:05d}.png')).mean()>25])
else:
    import onnxruntime as ort
    o=ort.SessionOptions();o.intra_op_num_threads=1;S=ort.InferenceSession('v11/rvm/r50.onnx',o,providers=['CPUExecutionProvider'])
    for k in sys.argv[1:]:
        a,b=J[k];r=[np.zeros((1,1,1,1),np.float32)]*4
        for i,sv in [(i,0) for i in range(min(a+8,b-1),a,-1)]+[(i,1) for i in range(a,b+1)]:
            x=cv2.imread(f'ak/f/{i:05d}.png')[...,::-1].astype(np.float32).transpose(2,0,1)[None]/255
            f,p,*r=S.run(None,dict(src=x,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=np.array([.5],np.float32)))
            if sv:cv2.imwrite(f'ak/al/{i:05d}.png',np.uint8(p[0,0]*255+.5))
