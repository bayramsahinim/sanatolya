import sys,glob,cv2,numpy as np;sys.argv=['x'];exec(open('ak/sr.py').read().split("if __name__")[0]);torch.set_num_threads(3);sys.path.insert(0,'td');from prep import G,RED
f32=np.float32;U='uploads/'
# name: file, hue ranges that become red, least colour, least light
K=dict(mia=('6a36bd4f-image.jpg',((325,361),(0,5)),.45,.18),pnk=('07e01a0f-image.jpg',((312,361),(0,3)),.13,.2),cpl=('46616674-image.jpg',((318,350),),.4,.2),neo=('8f243819-image.webp',((0,52),(335,361),(185,232)),.5,.2),r34=('e2caf04c-image.webp',((400,401),),.62,.42),crew=('0086d438-image.webp',((340,361),(0,9)),.62,.25))
R=[]
for k,(f,hs,s0,v0) in K.items():
    if k not in('pnk','r34'):continue
    x=cv2.imread(U+f);x=one(one(x,1.),.5);h,w=x.shape[:2];b=x.astype(f32)/255;l=b@f32([.18,.50,.32]);p,q=np.percentile(l,[1.5,99.5]);g=np.clip((l-p)/(q-p),0,1)**(.80 if k!='pnk' else 1.);g=.45*g+.55*g*g*(3-2*g);g=np.clip(g+.3*(g-G(g,3.)),0,1)
    c=cv2.cvtColor(b,cv2.COLOR_BGR2HSV);H,S,V=c[...,0],c[...,1],c[...,2];mk=sum(((H>=a)&(H<=e)).astype(f32) for a,e in hs)*np.clip((S-s0)/.12,0,1)*np.clip((V-v0)/.12,0,1)
    if k=='neo':mk[:int(.33*h)]=0
    if k=='pnk':
        z=np.zeros((h,w),np.uint8);[cv2.fillPoly(z,[np.int32(np.array(p)*4)],255) for p in([(140,325),(178,345),(166,442),(150,458),(92,447),(92,418),(140,410)],[(284,262),(320,262),(320,420),(360,428),(360,464),(300,464),(290,400)],[(160,165),(300,165),(300,420),(275,452),(178,452),(150,400)])];mk*=1-G(z.astype(f32)/255,3.);mk[:int(.30*h)]*=(np.clip((S-.4)/.1,0,1))[:int(.30*h)]
    n,L,st,_=cv2.connectedComponentsWithStats(np.uint8(mk>.4));mk*=np.isin(L,[i for i in range(1,n) if st[i,4]>(.0012 if k!='mia' else .02)*h*w]);mk=G(mk,1.6)[...,None]
    v=np.clip(V/np.percentile(V[mk[...,0]>.5] if (mk>.5).any() else V,90),0,1.2)[...,None];o=g[...,None]*f32([1.,.985,.985]);o=o*(1-mk)+mk*(RED*v**1.1*1.06+np.clip(v-.95,0,1)*1.)
    np.save(f'td2/p/{k}.npy',np.clip(o,0,1).astype(np.float16));R.append(cv2.resize(np.uint8(np.clip(o,0,1)*255),(int(w*560/h),560),interpolation=3));print(k,x.shape,flush=True)
z=[np.hstack(R)];W=max(q.shape[1] for q in z);cv2.imwrite('td2/f/ph3.jpg',np.vstack([cv2.copyMakeBorder(q,0,0,0,W-q.shape[1],cv2.BORDER_CONSTANT) for q in z]))
