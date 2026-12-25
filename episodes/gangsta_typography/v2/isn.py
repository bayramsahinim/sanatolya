import cv2,numpy as np,onnxruntime as ort
S=ort.InferenceSession('isnet.onnx',providers=['CPUExecutionProvider'])
def isnet(im):
    x=cv2.resize(im,(1024,1024))[...,::-1].astype(np.float32)/255-.5
    o=S.run(None,{S.get_inputs()[0].name:x.transpose(2,0,1)[None].astype(np.float32)})[0][0,0]
    o=(o-o.min())/(np.ptp(o)+1e-6);return cv2.resize(o,(im.shape[1],im.shape[0]))
