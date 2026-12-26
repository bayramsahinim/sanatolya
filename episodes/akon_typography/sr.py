import sys,os;sys.path.insert(0,'v11')
import torch,cv2,numpy as np;from spandrel import ModelLoader
torch.set_num_threads(1);m=ModelLoader().load_from_file('realesr-general-x4v3.pth').eval()
def one(im,r=.6):
    h,w=im.shape[:2];s=cv2.resize(im,None,fx=r,fy=r,interpolation=3)
    x=torch.from_numpy(s[...,::-1].copy()).float().permute(2,0,1)[None]/255
    with torch.inference_mode():y=np.uint8((m(x)[0].permute(1,2,0).clamp(0,1).numpy()[...,::-1]*255).round())
    b=cv2.resize(im,(w*2,h*2),interpolation=cv2.INTER_LANCZOS4).astype(np.float32);return np.uint8(np.clip(.6*cv2.resize(y,(w*2,h*2),interpolation=3)+.4*b,0,255))
if __name__=='__main__':
    for f in sys.stdin.read().split():
        o=f.replace('/f/','/hi/').replace('.png','.jpg') if '/f/' in f else f.replace('.png','_hi.jpg')
        if not os.path.exists(o):cv2.imwrite(o,one(cv2.imread(f)),[1,94])
