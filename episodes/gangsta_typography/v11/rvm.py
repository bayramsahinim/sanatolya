import onnxruntime as ort,cv2,numpy as np,sys,os
sys.path.insert(0,'v11');from clean import CUT
o=ort.SessionOptions();o.intra_op_num_threads=1;S=ort.InferenceSession('v11/rvm/r50.onnx',o,providers=['CPUExecutionProvider']);os.makedirs('v11/al',exist_ok=True)
for k in map(int,sys.argv[1:]):
    a,b=CUT[k],CUT[k+1];r=[np.zeros((1,1,1,1),np.float32)]*4
    # run backwards into the first frames once, so the memory is warm at the cut
    seq=[(i,0) for i in range(min(a+8,b-1),a,-1)]+[(i,1) for i in range(a,b)]
    for i,sv in seq:
        x=cv2.imread(f'v11/mg/{i:04d}.png')[...,::-1].astype(np.float32).transpose(2,0,1)[None]/255
        f,p,*r=S.run(None,dict(src=x,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=np.array([.4],np.float32)))
        if sv:cv2.imwrite(f'v11/al/{i:04d}.png',np.uint8(p[0,0]*255+.5))
    print('shot',k,flush=True)
