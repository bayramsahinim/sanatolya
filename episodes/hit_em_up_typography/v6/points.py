import onnxruntime as o,cv2,numpy as np,sys
s=o.SessionOptions();s.intra_op_num_threads=2;s.enable_cpu_mem_arena=False;f=np.float32
E,D=[o.InferenceSession(f'sam/vit_b-{n}-quant.onnx',s) for n in('encoder','decoder')]
K=[0,4,8,11]
FC=[(537,380),(550,393),(603,360),(710,360)]
Pp={'hat':[(0,-135)]*4,'face':[(0,0)]*4,'shirt':[(200,467),(240,454),(227,440),(213,440)],'jl':[(-160,520),(-133,507),(-133,507),(-160,507)],'jr':[(413,320),(400,307),(414,307),(440,307)],'hand':[(-80,227),(53,120),(60,173),(67,167)],'low':[(180,900)]*4,'jl2':[(0,800)]*4,'jr2':[(480,650)]*4}
Pn={'man':[(773,-27),(800,0),(760,0),(660,0)],'wall':[(340,-160)]*4,'wall2':[(-250,-200)]*4,'hair':[(270,0),(225,60),(250,10),(250,-20)],'wom':[(-150,150),(-230,190),(-290,170),(-413,173)],'coat':[(620,420)]*4,'dre':[(-200,-20),(-200,-20),(-200,60),(-185,73)]}
def at(L,i):return np.array([np.interp(i,K,[q[c] for q in L]) for c in(0,1)])
R=[]
for i in map(int,sys.argv[1:]):
    x=cv2.imread(f'h5/g/u{i:03d}.png');h,w=x.shape[:2];k=1024/max(h,w);y=cv2.resize(x,(round(w*k),round(h*k)),interpolation=3)[...,::-1].astype(f);y=(y-f([123.675,116.28,103.53]))/f([58.395,57.12,57.375]);z=np.zeros((1024,1024,3),f);z[:y.shape[0],:y.shape[1]]=y
    e=E.run(None,{'x':z.transpose(2,0,1)[None]})[0];c=at(FC,i);P=[c+at(v,i) for v in Pp.values()]+[c+at(v,i) for v in Pn.values()];l=[1]*len(Pp)+[0]*len(Pn);ok=[(p,q) for p,q in zip(P,l) if 0<=p[0]<w and 0<=p[1]<h]
    pc=np.array([p*k for p,_ in ok]+[[0,0]],f)[None];pl=np.array([q for _,q in ok]+[-1],f)[None];mi=np.zeros((1,1,256,256),f);hm=np.zeros(1,f)
    for it in range(3):
        m,iou,lo=D.run(None,{'image_embeddings':e,'point_coords':pc,'point_labels':pl,'mask_input':mi,'has_mask_input':hm,'orig_im_size':f([h,w])});b=int(iou[0].argmax());mi=lo[:,b:b+1];hm=np.ones(1,f)
    np.save(f'h6/g/s{i:03d}.npy',m[0,b].astype(np.float16));a=(m[0,b]>0)[...,None];v=np.uint8(x*a+255*(1-a))
    for p,q in ok:cv2.circle(v,tuple(int(t) for t in p),12,(0,200,0) if q else (255,0,0),-1)
    R.append(cv2.resize(v,(880,816),interpolation=3));print(i,iou.round(2),flush=True)
cv2.imwrite('h3/z.jpg',np.vstack([np.hstack(R[k:k+2]) for k in range(0,len(R)//2*2,2)]),[1,88])
