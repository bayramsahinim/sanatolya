"best cut-outs for the new photos: enlarge, then BiRefNet matte"
import sys,os
A=[a for a in sys.argv[1:]];sys.argv=['x'];exec(open('ak/sr.py').read().split("if __name__")[0]);import onnxruntime as ort,numpy as np,time

def matte(x):
    h,w=x.shape[:2];y=cv2.resize(x,(1024,1024),interpolation=cv2.INTER_AREA if w>1024 else cv2.INTER_CUBIC)[...,::-1].astype(np.float32)/255
    y=((y-[.485,.456,.406])/[.229,.224,.225]).astype(np.float32).transpose(2,0,1)[None];r=BN.run(None,{BN.get_inputs()[0].name:y})[-1][0,0];r=1/(1+np.exp(-r));return cv2.resize(r,(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1)
for n,u in (('s2a','504b7838'),('s2b','4b5cff86'),('civ','6ad156a4'),('s2c','09e81cac'),('r32','f8ccf98f')):
    t=time.time();x=cv2.imread(f'uploads/{u}-image.jpg')
    if n=='s2a':x=x[69:485]
    y=one(one(x,1.),.5);cv2.imwrite(f'td3/ph/{n}.png',y);print(n,y.shape,round(time.time()-t),flush=True)
