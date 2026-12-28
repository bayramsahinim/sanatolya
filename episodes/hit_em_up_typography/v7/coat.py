"head with hat, and coat: two questions to the point model for each frame"
import numpy as np;A_=np.array
exec(open('h6/sam.py').read().split("R=[]")[0]);import os,sys
C=A_([[540,382],[546,386],[553,390],[559,393],[567,395],[576,396],[588,397],[603,398],[622,398],[644,398],[669,397],[696,395],[723,391],[750,388],[768,385]],float)
def ask(e,P,Q,k,h,w,ys,box=None):
    ok=[(p,1) for p in P if 0<=p[0]<w and 0<=p[1]<h]+[(q,0) for q in Q if 0<=q[0]<w and 0<=q[1]<h];ex=[(box[0],2),(box[1],3)] if box is not None else [(A_([0,0]),-1)]
    pc=f([p*k for p,_ in ok+ex])[None];pl=f([q for _,q in ok+ex])[None];mi=np.zeros((1,1,256,256),f);hm=np.zeros(1,f)
    for it in range(3):
        m,iou,lo=D.run(None,{'image_embeddings':e,'point_coords':pc,'point_labels':pl,'mask_input':mi,'has_mask_input':hm,'orig_im_size':f([1024,1024])});mi=lo;hm=np.ones(1,f)
    return cv2.resize(cv2.resize(lo[0,0],(1024,1024),interpolation=2)[:ys[0],:ys[1]],(w,h),interpolation=2),float(iou.max())
for i in map(int,sys.argv[1:]):
    x=cv2.imread(f'h7/g/u{i:03d}.png');h,w=x.shape[:2];k=1024/max(h,w);y=cv2.resize(x,(round(w*k),round(h*k)),interpolation=3)[...,::-1].astype(f);y=(y-f([123.675,116.28,103.53]))/f([58.395,57.12,57.375]);z=np.zeros((1024,1024,3),f);z[:y.shape[0],:y.shape[1]]=y
    e=E.run(None,{'x':z.transpose(2,0,1)[None]})[0];c=C[i]
    H_=[c+q for q in A_([[0,0],[0,60],[-50,20],[60,20],[0,-125],[-80,-115],[75,-125],[0,-165],[100,-80],[-100,-85]])];N_=[c+q for q in A_([[0,-250],[-190,-120],[200,-150],[230,-30],[190,70],[-175,40],[-170,130],[0,230]])]
    a,p=ask(e,H_,N_,k,h,w,y.shape[:2],(c+A_([-140,-200]),c+A_([140,150])))
    b,q=ask(e,[c+at(v,i) for v in Pp.values()][2:],[c+at(v,i) for v in Pn.values()],k,h,w,y.shape[:2]);np.savez_compressed(f'h7/g/s{i:03d}.npz',a=a.astype(np.float16),b=b.astype(np.float16));print(i,round(p,2),round(q,2),flush=True)
