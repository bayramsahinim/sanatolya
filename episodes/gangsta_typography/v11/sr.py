import torch,cv2,numpy as np,sys,time,os
from spandrel import ModelLoader
torch.set_num_threads(int(os.environ.get('TH','1')));m=ModelLoader().load_from_file('realesr-general-x4v3.pth').eval()
def up(im):
    x=torch.from_numpy(im[...,::-1].copy()).float().permute(2,0,1)[None]/255
    with torch.inference_mode():y=m(x)
    return np.uint8((y[0].permute(1,2,0).clamp(0,1).numpy()[...,::-1]*255).round())
def one(im,r):
    s=cv2.resize(im,None,fx=r,fy=r,interpolation=cv2.INTER_AREA) if r<1 else im;y=up(s);b=cv2.resize(im,(1440,2560),interpolation=cv2.INTER_CUBIC);y=cv2.resize(y,(1440,2560),interpolation=cv2.INTER_AREA);return np.uint8(np.clip(.8*y+.2*b.astype(np.float32),0,255))
if __name__=='__main__':
    if sys.argv[1]=='t':
        o=[]
        for i in(30,160,500):
            im=cv2.imread(f'v11/ref/f/{i:04d}.png');b=cv2.resize(im,(1440,2560),interpolation=cv2.INTER_CUBIC);r=[b]
            for q in(.5,.75):t=time.time();r.append(one(im,q));print(q,round(time.time()-t,1),flush=True)
            y,x={30:(500,500),160:(500,400),500:(500,400)}[i];o.append(np.hstack([z[y:y+640,x:x+640] for z in r]))
        cv2.imwrite('v11/sr.jpg',np.vstack(o))
    else:
        os.makedirs('v11/hi',exist_ok=True)
        for i in range(int(sys.argv[1]),int(sys.argv[2])+1):
            f=f'v11/hi/{i:04d}.jpg'
            if not os.path.exists(f):cv2.imwrite(f,one(cv2.imread(f'v11/mg/{i:04d}.png'),.5),[1,95])
