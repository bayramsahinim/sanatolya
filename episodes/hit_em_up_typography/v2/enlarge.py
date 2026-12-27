import torch,cv2,numpy as np,sys,os;sys.path.insert(0,'v11');from spandrel import ModelLoader
torch.set_num_threads(1);m=ModelLoader().load_from_file('realesr-general-x4v3.pth').eval();j,J=int(sys.argv[1]),int(sys.argv[2])
for n in open('h2/need.txt').read().split()[j::J]:
    o=f'h2/u/{n}.jpg'
    if os.path.exists(o):continue
    im=cv2.imread(f'h2/{n[0]}/{int(n[1:])+1:04d}.png');s=cv2.resize(im,(480,360),interpolation=cv2.INTER_AREA);x=torch.from_numpy(s[...,::-1].copy()).float().permute(2,0,1)[None]/255
    with torch.inference_mode():y=m(x)[0].permute(1,2,0).clamp(0,1).numpy()[...,::-1]*255
    b=cv2.resize(im,(1920,1440),interpolation=2).astype(np.float32);cv2.imwrite(o+'.tmp.jpg',np.uint8(np.clip(.85*y+.15*b,0,255)),[1,95]);os.replace(o+'.tmp.jpg',o)
