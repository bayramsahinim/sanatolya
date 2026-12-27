import openvino as ov,numpy as np,cv2,os,time,sys
f=np.float32;C=ov.Core();cf={'INFERENCE_PRECISION_HINT':'bf16','NUM_STREAMS':'1','INFERENCE_NUM_THREADS':int(os.environ.get('TH','4'))}
D,U=[C.compile_model(f'h3/w/{n}.xml','CPU',cf) for n in('1xDeH264_realplksr','4xNomosWebPhoto_RealPLKSR')]
def net(m,x):return m((x[...,::-1]/255).astype(f).transpose(2,0,1)[None])[0][0].transpose(1,2,0)[...,::-1].clip(0,1)*255
O=cv2.DISOpticalFlow_create(2);X,Y=np.meshgrid(np.arange(960,dtype=f),np.arange(720,dtype=f))
rd=lambda n,d=0:cv2.imread(f'h2/{n[0]}/{int(n[1:])+1+d:04d}.png')
def fuse(n,R=2):
    a=rd(n);g=cv2.cvtColor(a,6);S=a.astype(f);N=np.ones((720,960,1),f)
    for d in range(-R,R+1):
        b=rd(n,d) if d else None
        if b is None:continue
        fl=O.calc(g,cv2.cvtColor(b,6),None);m=cv2.remap(b,X+fl[...,0],Y+fl[...,1],2,borderMode=1).astype(f);e=cv2.GaussianBlur(np.abs(m-a).mean(2),(0,0),2);k=np.exp(-(e/7)**2)[...,None]*.9;S+=m*k;N+=k
    return S/N
def do(n):
    u=fuse(n);w=cv2.GaussianBlur(u.min(2),(0,0),2)<205;w[:, :14]=w[:,-14:]=w[:14]=w[-6:]=0;ys,xs=np.where(w);full=cv2.resize(u,(2560,1920),interpolation=2)
    if len(ys)<50:return full
    P=30;y0,y1,x0,x1=max(0,ys.min()-P)//24*24,min(720,-(-(ys.max()+P)//24)*24),max(0,xs.min()-P)//24*24,min(960,-(-(xs.max()+P)//24)*24)
    a=net(D,u[y0:y1,x0:x1]);a=cv2.resize(a,((x1-x0)*2//3,(y1-y0)*2//3),interpolation=3);r=net(U,a);k=8/3
    Y0,X0=round(y0*k),round(x0*k);h,ww=r.shape[:2];m=np.ones((h,ww),f)
    q=cv2.copyMakeBorder(np.zeros((h-2,ww-2),np.uint8)+1,1,1,1,1,0,value=0);m=np.clip(cv2.distanceTransform(q,2,5)/40,0,1)
    if y0==0:m[:60]=m[60:61]
    if y1==720:m[-60:]=m[-61:-60]
    if x0==0:m[:, :60]=m[:,60:61]
    if x1==960:m[:,-60:]=m[:,-61:-60]
    m=m[...,None];full[Y0:Y0+h,X0:X0+ww]=full[Y0:Y0+h,X0:X0+ww]*(1-m)+r*m;return full
if __name__=='__main__':
    j,J=int(sys.argv[1]),int(sys.argv[2]);L=open('h3/need.txt').read().split()
    for n in L[j::J]:
        o=f'h3/u/{n}.jpg'
        if os.path.exists(o):continue
        t=time.time();x=do(n);cv2.imwrite(o+f'.{j}.jpg',np.uint8(x.clip(0,255)+.5),[1,96]);os.replace(o+f'.{j}.jpg',o);print(n,round(time.time()-t,1),flush=True)
