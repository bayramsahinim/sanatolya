import onnxruntime as o,cv2,numpy as np
s=o.SessionOptions();s.intra_op_num_threads=4;s.enable_cpu_mem_arena=False;s.enable_mem_pattern=False;m=o.InferenceSession('g6/lite.onnx',s);f=np.float32
im=cv2.imread('h4/p/l0.jpg');h,w=im.shape[:2]
def mat(x):
    i=(cv2.resize(x,(1024,1024),interpolation=3)[...,::-1].astype(f)/255-f([.485,.456,.406]))/f([.229,.224,.225]);y=m.run(None,{m.get_inputs()[0].name:i.transpose(2,0,1)[None]})[-1].squeeze()
    if y.min()<-.01 or y.max()>1.01:y=1/(1+np.exp(-y))
    return cv2.resize(y,(x.shape[1],x.shape[0]),interpolation=2)
a=mat(im);x0,x1,y0,y1=170,780,0,1163;b=mat(im[y0:y1,x0:x1]);c=np.zeros((h,w),f);c[y0:y1,x0:x1]=b;np.save('h4/p/a.npy',a);np.save('h4/p/c.npy',c)
W=lambda q:np.uint8(im*q[...,None]+np.float32([200,255,120])*(1-q[...,None]))
cv2.imwrite('h3/z.jpg',np.hstack([W(a),W(c)]),[1,92])
