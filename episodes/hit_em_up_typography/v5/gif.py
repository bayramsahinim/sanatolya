import sys,os;j,J=int(sys.argv[1]),int(sys.argv[2]);os.environ['TH']=sys.argv[3]
src=open('h3/sr.py').read().split("O=cv2.DIS")[0];exec(src)
N=[int(a) for a in sys.argv[4:]];O=cv2.DISOpticalFlow_create(2);Y,X=np.mgrid[0:408,0:540].astype(f)
rd=lambda i:cv2.fastNlMeansDenoisingColored(cv2.imread(f'h5/g/{i+1:03d}.png'),None,7,9,5,15)
for i in N[j::J]:
    if os.path.exists(f'h5/g/u{i:03d}.png'):continue
    a=rd(i);g=cv2.cvtColor(a,6);S=a.astype(f);W=np.ones((408,540,1),f)
    for d in(-2,-1,1,2):
        if not 0<=i+d<40:continue
        b=rd(i+d);fl=O.calc(g,cv2.cvtColor(b,6),None);m=cv2.remap(b,X+fl[...,0],Y+fl[...,1],2,borderMode=1).astype(f);e=cv2.GaussianBlur(np.abs(m-a).mean(2),(0,0),2);k=np.exp(-(e/9)**2)[...,None]*.8;S+=m*k;W+=k
    x=(S/W)[:,60:500];x=net(D,np.pad(x,((0,0),(0,0),(0,0))));r=net(U,x);cv2.imwrite(f'h5/g/u{i:03d}.png',np.uint8(r.clip(0,255)+.5));print(i,r.shape,flush=True)
