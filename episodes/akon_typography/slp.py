import sys;sys.path.insert(0,'ak')
import cv2,numpy as np,onnxruntime as ort;from sr import one
x=cv2.imread('/root/.claude/uploads/8ba8f4d5-50cb-5051-9efd-7812beae3a49/3bc08613-image.jpg');print(x.shape)
c=x[125:391,150:460];u=one(one(c,.8),.6);h,w=u.shape[:2]
S=ort.InferenceSession('isnet.onnx',providers=['CPUExecutionProvider'])
i=(cv2.resize(u,(1024,1024))[...,::-1].astype(np.float32)/255-.5).transpose(2,0,1)[None];m=S.run(None,{S.get_inputs()[0].name:i})[0][0,0];m=(m-m.min())/(m.max()-m.min());m=cv2.resize(m,(w,h))
cv2.imwrite('ak/slp.png',u);cv2.imwrite('ak/slp_a.png',np.uint8(m*255));q=np.uint8(u*m[...,None]+np.array([90,230,90])*(1-m[...,None]));cv2.imwrite('ak/z.jpg',np.hstack([u,q]))
