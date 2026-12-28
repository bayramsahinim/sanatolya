"the man in the red jersey and the man with the cap: points and matte"
import onnxruntime as o,cv2,numpy as np
s=o.SessionOptions();s.intra_op_num_threads=2;s.enable_cpu_mem_arena=False;f=np.float32;E,D=[o.InferenceSession(f'sam/vit_b-{n}-quant.onnx',s) for n in('encoder','decoder')];R=[]
J={'n':([(440,620),(600,800),(700,650),(750,150),(960,280),(1030,440),(600,330),(880,540),(420,290),(1045,575),(800,700),(870,740),(520,950),(800,1050),(1050,850),(450,1130),(390,1080)],[(1120,200),(230,770),(200,1000),(150,550),(1165,1080),(820,40),(450,60),(150,200),(940,450),(200,1150),(320,830),(330,1000),(1170,760)],(285,45,1150,1198)),
 'z':([(400,220),(410,90),(500,170),(400,620),(250,430),(650,430),(530,330),(640,560),(700,640),(413,490),(140,640),(90,870),(120,1010),(380,885),(300,1050),(450,1000),(590,420),(200,540)],[(560,60),(720,250),(250,250),(60,550),(20,900),(660,760),(750,900),(570,950),(300,60),(250,130),(545,760),(610,230),(560,200)],(38,60,738,1156))}
import sys
for n in sys.argv[1:]:
    x=np.uint8(255*(cv2.imread(f'h7/p/{n}0.jpg')/255.)**(.6 if n=='z' else 1)) ;P,Q,bx=J[n];h,w=x.shape[:2];k=1024/max(h,w);y=cv2.resize(x,(round(w*k),round(h*k)),interpolation=3)[...,::-1].astype(f);y=(y-f([123.675,116.28,103.53]))/f([58.395,57.12,57.375]);z=np.zeros((1024,1024,3),f);z[:y.shape[0],:y.shape[1]]=y
    e=E.run(None,{'x':z.transpose(2,0,1)[None]})[0];M=0
    pc=f([[a*k,b*k] for a,b in P+Q+[bx[:2],bx[2:]]])[None];pl=f([1]*len(P)+[0]*len(Q)+[2,3])[None];mi=np.zeros((1,1,256,256),f);hm=np.zeros(1,f)
    for it in range(3):
        m,iou,lo=D.run(None,{'image_embeddings':e,'point_coords':pc,'point_labels':pl,'mask_input':mi,'has_mask_input':hm,'orig_im_size':f([1024,1024])});mi=lo;hm=np.ones(1,f)
    m=cv2.resize(cv2.resize(lo[0,0],(1024,1024),interpolation=1)[:y.shape[0],:y.shape[1]],(w,h),interpolation=2);np.save(f'h7/p/{n}s.npy',m.astype(np.float16));print(n,iou);a=(m>0)[...,None];R.append(cv2.resize(np.uint8(x*a+f([120,255,120])*(1-a)),(int(w*900/h),900)))
cv2.imwrite('h3/z.jpg',np.hstack(R),[1,90])
