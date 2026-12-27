"the head and the hat of the man in the coat; the body is taken from the red of the cloth"
import re,numpy as np;A_=np.array
s=open('h6/sam.py').read().split("R=[]")[0];exec(s)
import os
for i in map(int,sys.argv[1:]):
    if os.path.exists(f'h6/g/q{i:03d}.npy'):continue
    x=cv2.imread(f'h5/g/u{i:03d}.png');h,w=x.shape[:2];k=1024/max(h,w);y=cv2.resize(x,(round(w*k),round(h*k)),interpolation=3)[...,::-1].astype(f);y=(y-f([123.675,116.28,103.53]))/f([58.395,57.12,57.375]);z=np.zeros((1024,1024,3),f);z[:y.shape[0],:y.shape[1]]=y
    e=E.run(None,{'x':z.transpose(2,0,1)[None]})[0];c=at(FC,i)
    P=[c+at(v,i) for v in Pp.values()];l=[1]*len(P);Q=[c+at(v,i) for v in Pn.values()];l+=[0]*len(Q);ok=[(p,q) for p,q in zip(P+Q,l) if 0<=p[0]<w and 0<=p[1]<h]
    pc=f([p*k for p,_ in ok]+[[0,0]])[None];pl=f([q for _,q in ok]+[-1])[None];mi=np.zeros((1,1,256,256),f);hm=np.zeros(1,f)
    for it in range(3):
        m,iou,lo=D.run(None,{'image_embeddings':e,'point_coords':pc,'point_labels':pl,'mask_input':mi,'has_mask_input':hm,'orig_im_size':f([1024,1024])});mi=lo;hm=np.ones(1,f)
    m=cv2.resize(cv2.resize(lo[0,0],(1024,1024),interpolation=1)[:y.shape[0],:y.shape[1]],(w,h),interpolation=2);np.save(f'h6/g/q{i:03d}.npy',m.astype(np.float16));print(i,iou.round(2),flush=True)
