"the gif at film rate: in-between pictures"
import onnxruntime as o,cv2,numpy as np
s=o.SessionOptions();s.intra_op_num_threads=2;m=o.InferenceSession('rife/rife49.onnx',s);L=lambda i:cv2.imread(f'h6/g/c{i:03d}.png');P=lambda x:(x[...,::-1].astype(np.float32)/255).transpose(2,0,1)[None]
for n in range(33):
    import os
    if os.path.exists(f'h6/x/{n:03d}.png'):continue
    p=n*.43;i=int(p);u=p-i;a=L(i);b=L(i+1)
    if a is None or b is None:break
    c=a if u<.06 else b if u>.94 else np.uint8(np.clip(m.run(None,{'img0':P(a),'img1':P(b),'timestep':np.array([u],np.float32)})[0][0].transpose(1,2,0)[...,::-1],0,1)*255+.5)
    cv2.imwrite(f'h6/x/{n:03d}.png',c);print(n,flush=True)
