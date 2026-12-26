import cv2,numpy as np,onnxruntime as ort
U='/root/.claude/uploads/8ba8f4d5-50cb-5051-9efd-7812beae3a49/'
o=ort.SessionOptions();o.intra_op_num_threads=1;S=ort.InferenceSession('isnet.onnx',o,providers=['CPUExecutionProvider']);R=[]
for k,f in dict(p1='a40b190d-image.webp',p2='e9202d36-image.webp',p3='dc28cdeb-image.jpg',p4='f578d2ad-image.jpg').items():
    x=cv2.imread(U+f);h,w=x.shape[:2];print(k,x.shape)
    i=(cv2.resize(x,(1024,1024))[...,::-1].astype(np.float32)/255-.5).transpose(2,0,1)[None];m=S.run(None,{S.get_inputs()[0].name:i})[0][0,0];m=(m-m.min())/(m.max()-m.min());m=cv2.resize(m,(w,h));cv2.imwrite(f'ak/{k}.png',x);cv2.imwrite(f'ak/{k}_a.png',np.uint8(m*255))
    q=np.uint8(x*m[...,None]+np.array([90,230,90])*(1-m[...,None]));R.append(cv2.resize(q,(int(w*700/h),700),interpolation=3))
cv2.imwrite('ak/ph.jpg',np.hstack(R))
