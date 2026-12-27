"the man in the red jersey and the man with the cap: points and matte"
import onnxruntime as o,cv2,numpy as np
s=o.SessionOptions();s.intra_op_num_threads=2;s.enable_cpu_mem_arena=False;f=np.float32;E,D=[o.InferenceSession(f'sam/vit_b-{n}-quant.onnx',s) for n in('encoder','decoder')];R=[]
J={'t':([(760,130),(760,75),(620,140),(850,110),(750,230),(740,320),(700,450),(450,480),(320,560),(230,570),(110,620),(150,580),(50,700),(980,500),(1010,600),(1080,610),(1140,710),(1105,655),(700,800),(650,920),(840,900),(620,980),(830,960)],[(1040,200),(850,240),(1000,360),(1100,500),(960,800),(400,250),(300,350),(300,800),(500,700),(900,60),(560,60),(1180,900),(930,700),(870,320),(530,280),(900,1000)],(20,45,1185,1030)),
 'g':([(350,150),(355,80),(330,60),(400,100),(300,300),(250,450),(350,560),(60,370),(100,280),(180,120),(240,70),(480,500),(500,380),(560,260),(540,210),(590,240),(320,320),(420,300),(300,650),(330,780),(150,250)],[(40,60),(560,60),(580,600),(60,560),(480,200),(440,60),(230,180),(100,700),(480,300),(270,110),(520,330)],(20,35,605,800))}
import sys
for n in sys.argv[1:]:
    x=cv2.imread(f'h6/p/{n}0.jpg');P,Q,bx=J[n];h,w=x.shape[:2];k=1024/max(h,w);y=cv2.resize(x,(round(w*k),round(h*k)),interpolation=3)[...,::-1].astype(f);y=(y-f([123.675,116.28,103.53]))/f([58.395,57.12,57.375]);z=np.zeros((1024,1024,3),f);z[:y.shape[0],:y.shape[1]]=y
    e=E.run(None,{'x':z.transpose(2,0,1)[None]})[0];M=0
    pc=f([[a*k,b*k] for a,b in P+Q+[bx[:2],bx[2:]]])[None];pl=f([1]*len(P)+[0]*len(Q)+[2,3])[None];mi=np.zeros((1,1,256,256),f);hm=np.zeros(1,f)
    for it in range(3):
        m,iou,lo=D.run(None,{'image_embeddings':e,'point_coords':pc,'point_labels':pl,'mask_input':mi,'has_mask_input':hm,'orig_im_size':f([1024,1024])});mi=lo;hm=np.ones(1,f)
    m=cv2.resize(cv2.resize(lo[0,0],(1024,1024),interpolation=1)[:y.shape[0],:y.shape[1]],(w,h),interpolation=2);np.save(f'h6/p/{n}s.npy',m.astype(np.float16));print(n,iou);a=(m>0)[...,None];R.append(cv2.resize(np.uint8(x*a+f([120,255,120])*(1-a)),(int(w*900/h),900)))
cv2.imwrite('h3/z1.jpg',np.hstack(R),[1,90])
