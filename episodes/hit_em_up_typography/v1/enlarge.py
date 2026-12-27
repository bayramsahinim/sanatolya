import torch,cv2,numpy as np,sys,os,time;from spandrel import ModelLoader
torch.set_num_threads(1);m=ModelLoader().load_from_file('realesr-general-x4v3.pth').eval()
def up(im,r=.62,mix=.62):
    h,w=im.shape[:2];s=cv2.resize(im,None,fx=r,fy=r,interpolation=3);x=torch.from_numpy(s[...,::-1].copy()).float().permute(2,0,1)[None]/255
    with torch.inference_mode():y=(m(x)[0].permute(1,2,0).clamp(0,1).numpy()[...,::-1]*255)
    y=cv2.resize(y,(1920,1440),interpolation=3);b=cv2.resize(im,(1920,1440),interpolation=cv2.INTER_CUBIC).astype(np.float32);return np.uint8(np.clip(mix*y+(1-mix)*b,0,255))
if __name__=='__main__':
    j,J=int(sys.argv[1]),int(sys.argv[2]);L=[l.strip() for l in open('h/need2.txt')][j::J]
    for n in L:
        o=f'h/u/{n}.jpg'
        if not os.path.exists(o):cv2.imwrite(o,up(cv2.imread(f'h/{n[0]}/{int(n[1:])+1:04d}.png')),[1,95])
