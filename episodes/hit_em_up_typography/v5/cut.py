import onnxruntime as o,cv2,numpy as np
s=o.SessionOptions();s.intra_op_num_threads=4;s.enable_cpu_mem_arena=False;s.enable_mem_pattern=False;m=o.InferenceSession('g6/lite.onnx',s);f=np.float32
im=cv2.imread('h5/p/f2.png');h,w=im.shape[:2]
def mat(x):
    i=(cv2.resize(x,(1024,1024),interpolation=3)[...,::-1].astype(f)/255-f([.485,.456,.406]))/f([.229,.224,.225]);y=m.run(None,{m.get_inputs()[0].name:i.transpose(2,0,1)[None]})[-1].squeeze()
    if y.min()<-.01 or y.max()>1.01:y=1/(1+np.exp(-y))
    return cv2.resize(y,(x.shape[1],x.shape[0]),interpolation=2)
a=mat(im)
x=im.astype(f)/255;np.save('h5/p/fa.npy',a.astype(np.float16));W=lambda q:np.uint8(im*q[...,None]+255*(1-q[...,None]));G2=np.uint8(im*a[...,None]+f([120,255,120])*(1-a[...,None]))
cv2.imwrite('h3/z.jpg',cv2.resize(np.hstack([W(a),G2]),None,fx=.6,fy=.6,interpolation=3),[1,92])
