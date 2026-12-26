import sys,cv2,numpy as np,onnxruntime as ort,time,os
T=int(os.environ.get('TH','2'));o=ort.SessionOptions();o.intra_op_num_threads=T;o.enable_cpu_mem_arena=False;o.enable_mem_pattern=False;s=ort.InferenceSession('g6/bi.onnx',o,providers=['CPUExecutionProvider']);nm=s.get_inputs()[0].name
M=np.float32([.485,.456,.406]);S=np.float32([.229,.224,.225])
def src(i):
    f=f'v11/hi/{i:04d}.jpg';return cv2.imread(f if os.path.exists(f) else f'v11/mg/{i:04d}.png')
def run(x):
    "portrait picture padded to a square so nothing is squeezed"
    h,w=x.shape[:2];y=cv2.resize(x,(1024,1024),interpolation=3)[...,::-1].astype(np.float32)/255;r=s.run(None,{nm:((y-M)/S).transpose(2,0,1)[None]})[-1][0,0];r=1/(1+np.exp(-r));return cv2.resize(np.float32(r),(720,1280),interpolation=cv2.INTER_CUBIC)
if __name__=='__main__':
    for l in sys.stdin:
        for i in map(int,l.split()):
            f=f'g6/al/{i:04d}.png'
            if os.path.exists(f):continue
            t=time.time();a=run(src(i));cv2.imwrite(f,np.uint8(np.clip(a,0,1)*255+.5));print(i,round(time.time()-t,1),flush=True)
