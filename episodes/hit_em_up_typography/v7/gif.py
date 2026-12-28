import sys,os;j,J=int(sys.argv[1]),int(sys.argv[2]);os.environ['TH']='1'
src=open('h3/sr.py').read().split("O=cv2.DIS")[0];exec(src)
O=cv2.DISOpticalFlow_create(2);Y,X=np.mgrid[0:408,0:540].astype(f);rw=[cv2.imread(f'h5/g/{i+1:03d}.png') for i in range(40)]
pre=[cv2.fastNlMeansDenoisingColored(q,None,5,12,3,11) for q in rw]
for i in [int(a) for a in sys.argv[3:]][j::J]:
    a=pre[i];g=cv2.GaussianBlur(cv2.cvtColor(a,6),(0,0),1);S=rw[i].astype(f)*.6+a.astype(f)*.6;W=np.full((408,540,1),1.2,f)
    for d in(-3,-2,-1,1,2,3):
        if not 0<=i+d<40:continue
        fl=O.calc(g,cv2.GaussianBlur(cv2.cvtColor(pre[i+d],6),(0,0),1),None);w=lambda z:cv2.remap(z,X+fl[...,0],Y+fl[...,1],2,borderMode=1).astype(f);m=w(pre[i+d]);r=.5*m+.5*w(rw[i+d]);e=cv2.GaussianBlur(np.abs(m-a).mean(2),(0,0),2.5);k=np.exp(-(e/8)**2)[...,None];S+=r*k;W+=k
    x=(S/W)[:,60:500];l=cv2.cvtColor(np.uint8(x.clip(0,255)),cv2.COLOR_BGR2YCrCb);l[...,1:]=cv2.GaussianBlur(l[...,1:],(0,0),1.1);x=cv2.cvtColor(l,cv2.COLOR_YCrCb2BGR).astype(f)
    b=cv2.resize(x,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC);n=net(U,cv2.GaussianBlur(x,(0,0),.55));r=.55*n+.45*cv2.GaussianBlur(b,(0,0),.8);cv2.imwrite(f'h7/g/u{i:03d}.png',np.uint8(r.clip(0,255)+.5));print(i,flush=True)
