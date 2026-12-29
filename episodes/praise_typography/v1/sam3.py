import sys,os,time;sys.path.insert(0,'pl');os.environ['HF_HUB_OFFLINE']='1'
import torch,cv2,numpy as np;from shots import S,BOX
from transformers import Sam2VideoModel,Sam2VideoProcessor
torch.set_num_threads(int(os.environ.get('TH','4')));R='facebook/sam2.1-hiera-small';m=Sam2VideoModel.from_pretrained(R).eval();p=Sam2VideoProcessor.from_pretrained(R);os.makedirs('pl/s',exist_ok=True)
for n in sys.argv[1:]:
    if os.path.exists(f"pl/s/{n}.ok"):continue
    c,a,b,Q=S[n];t=time.time();F=[cv2.resize(cv2.imread(f'pl/f/{c}/{i:05d}.jpg'),(1024,1024),interpolation=3)[...,::-1].copy() for i in range(a,b+1,2)];s=p.init_video_session(video=F,inference_device='cpu',video_storage_device='cpu',dtype=torch.float32);k=(1024/1920,1024/1080)
    for q,(P,N) in Q.items():p.add_inputs_to_inference_session(inference_session=s,frame_idx=(q-a)//2,obj_ids=1,input_boxes=[[[v*k[i%2] for i,v in enumerate(BOX[n][q])]]],input_points=[[[[x*k[0],y*k[1]] for x,y in P+N]]],input_labels=[[[1]*len(P)+[0]*len(N)]])
    def save(i,o):
        z=torch.sigmoid(o.pred_masks[0,0].float()).numpy();cv2.imwrite(f'pl/s/{n}_{a+2*i:05d}.png',np.uint8(cv2.resize(z,(960,540),interpolation=2).clip(0,1)*255))
    with torch.inference_mode(),torch.autocast('cpu',dtype=torch.bfloat16):
        for q in Q:save((q-a)//2,m(inference_session=s,frame_idx=(q-a)//2))
        q=(min(Q)-a)//2
        for o in m.propagate_in_video_iterator(s,start_frame_idx=q):save(o.frame_idx,o)
        if q>0:
            for o in m.propagate_in_video_iterator(s,start_frame_idx=q,reverse=True):save(o.frame_idx,o)
    open(f"pl/s/{n}.ok","w").close();print(n,b-a+1,round(time.time()-t),flush=True)
print('DONE',flush=True)
