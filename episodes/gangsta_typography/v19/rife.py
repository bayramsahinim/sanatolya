import sys;sys.path[:0]=['g5','v11','.','ak3']
import os,cv2,numpy as np,onnxruntime as ort
import e11
def tex(i):
    f=f'g6/tx/{i:04d}';return np.dstack([cv2.imread(f+'.jpg'),cv2.imread(f+'.png',0)]) if os.path.exists(f+'.png') else e11.tex(i)
o=ort.SessionOptions();o.intra_op_num_threads=1;S=ort.InferenceSession('rife/rife49.onnx',o,providers=['CPUExecutionProvider'])
P=lambda x:x.transpose(2,0,1)[None].astype(np.float32)/255
f=lambda a,b,t:S.run(None,dict(img0=P(a),img1=P(b),timestep=np.float32([t])))[0][0].transpose(1,2,0)
for x in map(float,sys.stdin.read().split()):
    p=f'g9/in/{x:.2f}'
    if os.path.exists(p+'.png'):continue
    i=int(x);a,b=tex(i),tex(i+1);sm=lambda v:cv2.resize(v,(1088,1920),interpolation=cv2.INTER_AREA);pad=lambda v:cv2.copyMakeBorder(v,0,0,0,(-v.shape[1])%64,cv2.BORDER_REPLICATE)
    g=cv2.resize(f(sm(a[...,2::-1]),sm(b[...,2::-1]),x-i),(1440,2560),interpolation=cv2.INTER_LANCZOS4);r=lambda v:pad(np.repeat(cv2.resize(v[...,3],(384,640),interpolation=3)[...,None],3,2));m=f(r(a),r(b),x-i)[...,0]
    cv2.imwrite(p+'.jpg',np.uint8(np.clip(g[...,::-1],0,1)*255+.5),[1,95]);cv2.imwrite(p+'.png',cv2.resize(np.uint8(np.clip(m,0,1)*255+.5),(1440,2560),interpolation=cv2.INTER_CUBIC))
