import sys;sys.path[:0]=['h2','h']
import onnxruntime as o,cv2,numpy as np,os
import importlib.util as iu
sp=iu.spec_from_file_location('mv','h2/movie.py');M=iu.module_from_spec(sp);sp.loader.exec_module(M)
j,J=int(sys.argv[1]),int(sys.argv[2]);s=o.SessionOptions();s.intra_op_num_threads=2;m=o.InferenceSession('rife/rife49.onnx',s)
if j==0:print([(i.name,i.shape) for i in m.get_inputs()],flush=True)
L=lambda i:np.uint8(M.pic(f'k{i:04d}')*255+.5);P=lambda x:(x[...,::-1].astype(np.float32)/255).transpose(2,0,1)[None]
F=sorted({round(M.film(M.T0+i/M.FPS),4) for i in range(M.N) if M.T0+i/M.FPS>45.88});F=[t for t in F if t>45.9 and not 46.46<=t<47.085]
if j==0:print(len(F),F[0],F[-1],flush=True)
for t in F[j::J]:
    f=f'h2/x/{t:.4f}.jpg'
    if os.path.exists(f):continue
    i=int(np.searchsorted(M.KT,t,'right'))-1;u=(t-M.KT[i])/(M.KT[i+1]-M.KT[i]);a,b=L(i),L(i+1)
    if u<.04 or u>.96:c=a if u<.5 else b
    else:c=np.uint8(np.clip(m.run(None,{'img0':P(a),'img1':P(b),'timestep':np.array([u],np.float32)})[0][0].transpose(1,2,0)[...,::-1],0,1)*255+.5)
    cv2.imwrite('h2/x/t%d.jpg'%j,c,[1,95]);os.rename('h2/x/t%d.jpg'%j,f)
