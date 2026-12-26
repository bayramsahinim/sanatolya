import cv2,numpy as np,onnxruntime as ort,sys
sys.path.insert(0,'.');sys.argv=['x'];exec(open('ak/sr.py').read().split("if __name__")[0]);torch.set_num_threads(4)
U='uploads/'
o=ort.SessionOptions();o.intra_op_num_threads=4;S=ort.InferenceSession('isnet.onnx',o,providers=['CPUExecutionProvider']);R=[]
for k,f in dict(evo='143e6758',z='58a65333',rx='dacd06c5',post='99bff2f9',sky='4d6a2b89',duo='5350bcd0',guy='5c32b874',lean='e9cb4802',wide='dae4db39',face='887a78a8',pair='9d190da8').items():
    x=cv2.imread(U+f+'-image.jpg')
    if k=='wide':x=x[90:630]
    x=one(x,1. if k!='wide' else .7)
    if k!='wide':x=one(x,.5)
    h,w=x.shape[:2];i=(cv2.resize(x,(1024,1024),interpolation=3)[...,::-1].astype(np.float32)/255-.5).transpose(2,0,1)[None];a=S.run(None,{S.get_inputs()[0].name:i})[0][0,0];a=(a-a.min())/(a.max()-a.min());a=cv2.resize(a,(w,h));cv2.imwrite(f'td/p/{k}.png',x);cv2.imwrite(f'td/p/{k}_a.png',np.uint8(a*255));print(k,x.shape,flush=True)
    q=np.uint8(x*a[...,None]+np.array([90,230,90])*(1-a[...,None]));R.append(cv2.resize(q,(int(w*480/h),480),interpolation=3))
def row(r):r=np.hstack(r);return cv2.copyMakeBorder(r,0,0,0,max(0,3600-r.shape[1]),cv2.BORDER_CONSTANT)[:,:3600]
cv2.imwrite('td/f/ph.jpg',np.vstack([row(R[:4]),row(R[4:8]),row(R[8:])]))
