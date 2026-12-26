import sys,os,cv2,numpy as np,onnxruntime as ort,glob
j,n=int(sys.argv[1]),int(sys.argv[2]);sys.argv=['x'];exec(open('ak/sr.py').read().split("if __name__")[0])
o=ort.SessionOptions();o.intra_op_num_threads=1;S=ort.InferenceSession('isnet.onnx',o,providers=['CPUExecutionProvider'])
os.makedirs('td/hi',exist_ok=True)
for f in [f for f in sorted(glob.glob('td/fr/*.png')) if any(a<=int(f[-9:-4])<b for a,b in((2307,2349),(1826,1854),(1935,2000),(2620,2678)))][j::n]:
    x=cv2.imread(f);h,w=x.shape[:2];i=(cv2.resize(x,(1024,1024),interpolation=3)[...,::-1].astype(np.float32)/255-.5).transpose(2,0,1)[None];a=S.run(None,{S.get_inputs()[0].name:i})[0][0,0];a=(a-a.min())/(a.max()-a.min())
    k=f[-9:-4];cv2.imwrite(f'td/hi/{k}_a.png',np.uint8(cv2.resize(a,(w*2,h*2),interpolation=3)*255));cv2.imwrite(f'td/hi/{k}.jpg',one(x,.8),[1,94])
