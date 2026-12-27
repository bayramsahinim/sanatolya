import sys,glob,cv2,numpy as np,onnxruntime as ort;sys.argv=['x'];exec(open('ak/sr.py').read().split("if __name__")[0]);torch.set_num_threads(3);sys.path.insert(0,'td');from prep import G,RED
f32=np.float32;U='uploads/';so=ort.SessionOptions();so.intra_op_num_threads=3;S_=ort.InferenceSession('isnet.onnx',so,providers=['CPUExecutionProvider'])
K=dict(tz=('8d0f54df-image.jpg',(),1.,1.),dr=('5357d744-image.jpg',((8,52),),.45,.12),mus=('0fdadfac-image.jpg',(),1.,1.),pea=('836b7f08-image.jpg',((236,335),),.22,.12))
R=[]
for k,(f,hs,s0,v0) in K.items():
    if k!='pea':continue
    x=cv2.imread(U+f)
    if k=='tz':x=x[170:410]
    if k=='dr':  # the dealer's advert on the door goes: the panel is plain black
        y=x.copy();q=np.zeros(x.shape[:2],np.uint8);cv2.fillPoly(q,[np.int32([(150,106),(284,111),(284,140),(268,150),(152,146)])],255);l=x.max(2);n=cv2.dilate(np.uint8((l>38)&(q>0)),np.ones((5,5),np.uint8))*255&q;x=cv2.inpaint(y,n,4,cv2.INPAINT_TELEA);x[q>0]=np.minimum(x[q>0],34)
    x=one(x,1.);x=one(x,.5) if k!='pea' else x;h,w=x.shape[:2];i=(cv2.resize(x,(1024,1024),interpolation=3)[...,::-1].astype(f32)/255-.5).transpose(2,0,1)[None];a=S_.run(None,{S_.get_inputs()[0].name:i})[0][0,0];a=cv2.resize((a-a.min())/(a.max()-a.min()),(w,h))
    if k=='tz':a=np.maximum(a,np.clip((.93-x.min(2)/255.)/.10,0,1)*0+a)
    a=np.clip((a-.45)/.42,0,1);b=x.astype(f32)/255;l=b@f32([.18,.50,.32]);p,q=np.percentile(l[a>.5] if k in('mus','tz') else l,[1.,99.5]);g=np.clip((l-p)/(q-p),0,1)**dict(tz=.62,dr=.8,mus=.8,pea=.9)[k];g=.5*g+.5*g*g*(3-2*g);g=np.clip(g+.3*(g-G(g,3.)),0,1);o=g[...,None]*f32([1.,.985,.985])
    if hs:
        c=cv2.cvtColor(b,cv2.COLOR_BGR2HSV);H,S,V=c[...,0],c[...,1],c[...,2];mk=sum(((H>=u)&(H<=e)).astype(f32) for u,e in hs)*np.clip((S-s0)/.12,0,1)*np.clip((V-v0)/.12,0,1)*(1. if k=='pea' else cv2.dilate(a,np.ones((9,9)))>.3)
        if k=='pea':z=np.zeros((h,w),np.uint8);cv2.fillPoly(z,[np.int32(np.array([(240,425),(300,415),(338,460),(336,520),(350,600),(340,680),(352,770),(338,790),(345,880),(330,1060),(220,1075),(208,900),(210,740),(225,700),(220,540),(235,500)])*2)],255);mk=mk*(1-G(z.astype(f32)/255,3.))
        n,L,st,_=cv2.connectedComponentsWithStats(np.uint8(mk>.4));mk*=np.isin(L,[j for j in range(1,n) if st[j,4]>.0004*h*w]);mk=G(mk,1.6)[...,None];v=np.clip(V/np.percentile(V[mk[...,0]>.5],88),0,1.2)[...,None];o=o*(1-mk)+mk*(RED*v**1.1*1.06+np.clip(v-.95,0,1))
    n,L,st,_=cv2.connectedComponentsWithStats(np.uint8(a>.3));a=a*G(np.isin(L,[j for j in range(1,n) if st[j,4]>.01*h*w]).astype(f32),1.5)
    np.save(f'td2/p/{k}.npy',np.dstack([np.clip(o,0,1),a]).astype(np.float16));y=o*a[...,None]+np.array([.94,.955,.965])*(1-a[...,None])
    for z in(o,y):R.append(cv2.resize(np.uint8(np.clip(z,0,1)*255),(int(w*470/h),470),interpolation=3))
    print(k,x.shape,flush=True)
z=[np.hstack(R[:4]),np.hstack(R[:1])];W=max(q.shape[1] for q in z);cv2.imwrite('td2/f/ph4.jpg',np.vstack([cv2.copyMakeBorder(q,0,0,0,W-q.shape[1],cv2.BORDER_CONSTANT) for q in z]))
