"where are the cars: one soft mask for every frame"
import sys,os,glob,time,cv2,numpy as np,torch,torchvision
j,n=int(sys.argv[1]),int(sys.argv[2]);torch.set_num_threads(1);m=torchvision.models.detection.maskrcnn_resnet50_fpn_v2(weights=None,weights_backbone=None,num_classes=91,box_score_thresh=.30,min_size=480,max_size=1152);m.load_state_dict(torch.load('models/mr.pth'));m.eval();os.makedirs('td3/car',exist_ok=True)
L=[int(v) for v in sys.argv[3].split(',')] if len(sys.argv)>3 else None
for f in sorted(glob.glob('td3/src/*.png'))[j::n]:
    k=int(f[-9:-4]);o=f'td3/car/{k:05d}.png'
    if k<1000 or os.path.exists(o) or (L and k not in L):continue
    x=cv2.imread(f);g=np.clip((x/255.)**.7,0,1);t0=time.time()
    with torch.inference_mode():r=m([torch.from_numpy(g[...,::-1].copy()).float().permute(2,0,1)])[0]
    y=np.zeros(x.shape[:2],np.float32)
    for l,s,b,q in zip(r['labels'],r['scores'],r['boxes'],r['masks']):
        if int(l) in(3,6,8) and (b[2]-b[0])*(b[3]-b[1])>3000:y=np.maximum(y,q[0].numpy())
    cv2.imwrite(o,np.uint8(y*255));print(k,round(time.time()-t0,1),[(int(l),round(float(s),2)) for l,s in zip(r['labels'],r['scores'])][:5],flush=True)
