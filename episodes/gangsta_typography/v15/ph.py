import sys;sys.path[:0]=['ak']
import cv2,numpy as np,onnxruntime as ort;from sr import one
U='/root/.claude/uploads/8ba8f4d5-50cb-5051-9efd-7812beae3a49/';o=ort.SessionOptions();o.intra_op_num_threads=1;S=ort.InferenceSession('isnet.onnx',o,providers=['CPUExecutionProvider']);R=[]
for k,f in dict(cubeL='29f107ea',pacB='5cd9b33d',eazC='c83486d6',eazS='b7df6591',eazK='e17f64c5',eazG='aa4dccf0',pacW='0dc73037').items():
    if len(sys.argv)>1 and k not in sys.argv[1:]:continue
    x=one(cv2.imread(U+f+'-image.jpg'),1.);x=one(x,.5) if max(x.shape)<1200 else x;h,w=x.shape[:2]
    i=(cv2.resize(x,(1024,1024))[...,::-1].astype(np.float32)/255-.5).transpose(2,0,1)[None];m=S.run(None,{S.get_inputs()[0].name:i})[0][0,0];m=(m-m.min())/(m.max()-m.min());m=cv2.resize(m,(w,h),interpolation=cv2.INTER_CUBIC);cv2.imwrite(f'g5/{k}.png',np.dstack([x,np.uint8(np.clip(m,0,1)*255)]));print(k,x.shape,flush=True)
    q=np.uint8(x*m[...,None].clip(0,1)+np.array([90,230,90])*(1-m[...,None].clip(0,1)));R.append(cv2.resize(q,(int(w*700/h),700),interpolation=3))

