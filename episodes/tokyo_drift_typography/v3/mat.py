"best cut-outs for the new photos: enlarge, then BiRefNet matte"
import sys,os
A=[a for a in sys.argv[1:]];sys.argv=['x'];exec(open('ak/sr.py').read().split("if __name__")[0]);import onnxruntime as ort,numpy as np,time
OO=ort.SessionOptions();OO.intra_op_num_threads=4;OO.enable_cpu_mem_arena=False;BN=ort.InferenceSession('models/bi.onnx',OO,providers=['CPUExecutionProvider'])
def matte(x):
    h,w=x.shape[:2];y=cv2.resize(x,(1024,1024),interpolation=cv2.INTER_AREA if w>1024 else cv2.INTER_CUBIC)[...,::-1].astype(np.float32)/255
    y=((y-[.485,.456,.406])/[.229,.224,.225]).astype(np.float32).transpose(2,0,1)[None];r=BN.run(None,{BN.get_inputs()[0].name:y})[-1][0,0];r=1/(1+np.exp(-r));return cv2.resize(r,(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1)
for n in('s2a','s2b','civ','s2c','r32'):
    y=cv2.imread(f'td3/ph/{n}.png');mk=matte(y);cv2.imwrite(f'td3/ph/{n}_m.png',np.uint8(mk*255));print(n,flush=True)
for d,k in(('td','sky'),('td','evo'),('td','rx'),('td','wide'),('td','z'),('td2','mus'),('td2','tz'),('td2','dr')):
    if os.path.exists(f'td3/ph/{k}_m.png'):continue
    x=np.load(f'{d}/p/{k}.npy').astype(np.float32);y=np.uint8(np.clip(x[...,:3],0,1)*255);mk=matte(y);cv2.imwrite(f'td3/ph/{k}_rgb.jpg',y,[1,95]);cv2.imwrite(f'td3/ph/{k}_m.png',np.uint8(mk*255));print(k,float(abs(mk-x[...,3]).mean()),flush=True)
