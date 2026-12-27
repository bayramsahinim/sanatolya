import onnxruntime as o,cv2,numpy as np,sys,os
s=o.SessionOptions();s.intra_op_num_threads=4;m=o.InferenceSession('rife/rife49.onnx',s);print([(i.name,i.shape) for i in m.get_inputs()])
L=lambda n:cv2.imread(f'h/u/e{n:04d}.jpg')
P=lambda x:(x[200:1288,:,::-1].astype(np.float32)/255).transpose(2,0,1)[None]
for n in range(104,141):
    f=f'h/u/e{n:04d}h.jpg'
    if os.path.exists(f):continue
    a,b=L(n),L(n+1);y=m.run(None,{'img0':P(a),'img1':P(b),'timestep':np.array([.5],np.float32)})[0][0].transpose(1,2,0)[...,::-1];c=np.uint8((a.astype(np.float32)+b)/2+.5);c[200:1288]=np.uint8(np.clip(y,0,1)*255+.5);cv2.imwrite(f,c,[1,95])
print('ok')
