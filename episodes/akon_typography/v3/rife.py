import sys,os,cv2,numpy as np,onnxruntime as ort
o=ort.SessionOptions();o.intra_op_num_threads=1;S=ort.InferenceSession('rife/rife49.onnx',o,providers=['CPUExecutionProvider'])
def ld(i):
    g=cv2.imread(f'ak/hi/{i:05d}.jpg').astype(np.float32)/255;a=cv2.resize(cv2.imread(f'ak/al/{i:05d}.png',0),(1440,1080),interpolation=cv2.INTER_CUBIC);return g[...,::-1],a
def pad(x):h,w=x.shape[:2];return np.pad(x,((0,-h%64),(0,-w%64),(0,0)),'edge').transpose(2,0,1)[None].astype(np.float32)
def mid(a,b,t):return S.run(None,dict(img0=pad(a),img1=pad(b),timestep=np.float32([t])))[0][0].transpose(1,2,0)[:1080,:1440]
def one(x):
    i=int(x);t=x-i;(g0,a0),(g1,a1)=ld(i),ld(i+1);g=mid(g0,g1,t);A=lambda a:np.repeat(a[...,None].astype(np.float32)/255,3,2);al=mid(A(a0),A(a1),t)[...,0]
    cv2.imwrite(f'ak3/in/{x:.3f}.jpg',np.uint8(np.clip(g[...,::-1],0,1)*255+.5),[1,95]);cv2.imwrite(f'ak3/in/{x:.3f}.png',np.uint8(np.clip(al,0,1)*255+.5))
if __name__=='__main__':
    for x in map(float,sys.stdin.read().split()):
        if x%1 and not os.path.exists(f'ak3/in/{x:.3f}.png'):one(x)
