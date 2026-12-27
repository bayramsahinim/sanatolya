"new photographs: the car stays red, people and everything round them black and white"
import cv2,numpy as np,torch,torchvision,os;torch.set_num_threads(1)
from collections import OrderedDict
f32=np.float32;G=lambda x,s:cv2.GaussianBlur(x,(0,0),s);RED=f32([.085,.045,.90]);md=None;os.makedirs('td3/p',exist_ok=True)
def find(x,n):
    global md
    o=f'td3/ph/{n}_who.npy'
    if os.path.exists(o):return np.load(o)
    if md is None:md=torchvision.models.detection.maskrcnn_resnet50_fpn_v2(weights=None,weights_backbone=None,num_classes=91,box_score_thresh=.5);md.load_state_dict(torch.load('models/mr.pth'));md.eval()
    with torch.inference_mode():r=md([torch.from_numpy((x[...,::-1]/255.).copy()).float().permute(2,0,1)])[0]
    P=np.zeros((2,)+x.shape[:2],f32)
    for l,q in zip(r['labels'],r['masks']):
        if int(l) in(1,3,8):k=0 if int(l)==1 else 1;P[k]=np.maximum(P[k],q[0].numpy())
    np.save(o,P);return P
def poly(n,h,w):
    "bodywork that only mirrors the sky, drawn by hand"
    B=dict(s2a=(950,[[(4,402),(40,374),(80,350),(150,322),(300,297),(400,286),(470,298),(560,310),(650,318),(640,345),(540,338),(470,362),(372,368),(290,398),(258,428),(225,440),(130,425),(8,425)],[(855,290),(945,292),(949,375),(925,372),(905,365),(860,345)],[(300,437),(470,420),(482,440),(480,510),(300,510)]]),
     s2b=(950,[[(50,190),(240,205),(240,330),(165,330),(60,300)],[(385,225),(500,212),(600,196),(665,212),(800,238),(949,285),(949,470),(822,470),(805,430),(745,378),(640,345),(520,326),(462,332),(440,340),(385,330)]]),
     s2c=(950,[[(185,292),(765,290),(805,390),(835,440),(775,492),(728,548),(720,570),(228,570),(215,500),(160,450),(118,445),(165,345)]]),
     pnk=(491,[[(10,395),(90,390),(125,405),(128,430),(100,440),(105,455),(150,470),(150,505),(50,510),(10,480)]]),
     r32=(711,[[(6,640),(20,612),(55,585),(160,548),(250,532),(340,532),(400,540),(446,552),(436,625),(395,625),(385,655),(345,665),(255,672),(150,652),(120,660),(112,692),(60,680),(8,668)]])).get(n)
    M=np.zeros((h,w),f32)
    if B:
        for p in B[1]:cv2.fillPoly(M,[np.int32(np.array(p)*(w/B[0])*16)],1.,cv2.LINE_AA,4)
    return G(M,3.)
def person(x,p):
    h,w=x.shape[:2];z=1000/max(h,w);y=np.uint8(cv2.resize(x,None,fx=z,fy=z,interpolation=3)*255);q=cv2.resize(p,(y.shape[1],y.shape[0]));K=lambda r:np.ones((r,r),np.uint8);a=np.uint8(q>.5);M=np.full(q.shape,2,np.uint8);M[a>0]=3;M[cv2.erode(np.uint8(q>.8),K(13))>0]=1;M[cv2.dilate(a,K(21))==0]=0
    cv2.grabCut(y,M,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK);m=np.uint8((M==1)|(M==3));m=cv2.morphologyEx(m,cv2.MORPH_OPEN,K(3));return np.clip(G(cv2.resize(m.astype(f32),(w,h),interpolation=cv2.INTER_CUBIC),1.6),0,1)
U=dict(s2a='504b7838',s2b='4b5cff86',civ='6ad156a4',s2c='09e81cac',r32='f8ccf98f',pnk='07e01a0f');R=[]
for n,u in U.items():
    f=f'td3/ph/{n}.png'
    if n=='pnk' and not os.path.exists(f):
        _k=dict(globals());sr={};exec(open('ak/sr.py').read().split('if __name__')[0],sr);z_=cv2.imread(f'uploads/{u}-image.jpg');cv2.imwrite(f,sr['one'](sr['one'](z_,1.),.5))
    if not os.path.exists(f):continue
    s=cv2.imread(f'uploads/{u}-image.jpg');s=s[69:485] if n=='s2a' else s;x=cv2.imread(f).astype(f32)/255;h,w=x.shape[:2];P=[cv2.resize(p,(w,h),interpolation=cv2.INTER_CUBIC) for p in find(s,n)]
    l=x@f32([.18,.50,.32]);a,b=np.percentile(l,(1,98.5));g=np.clip((l-a)/(b-a),0,1);g=.35*g+.65*g*g*(3-2*g);y=g[...,None]*f32([1.,.985,.985])
    hs=cv2.cvtColor(cv2.bilateralFilter(x,9,.1,7),cv2.COLOR_BGR2HSV);hr=((hs[...,0]+180)%360)-180
    # pale, shining red on the bonnets counts as red too: pinkish hue needs very little colour, orange needs a lot
    pk=np.clip((hr+62)/14,0,1)*np.clip((10-hr)/6,0,1)*np.clip((hs[...,1]-(.09 if n=='pnk' else .13))/(.09 if n=='pnk' else .13),0,1);rd=np.clip((24-abs(hr))/8,0,1)*np.clip((hs[...,1]-.42)/.2,0,1);k=np.maximum(pk,rd)*np.clip((hs[...,2]-.07)/.12,0,1)*(n!='civ')
    c=np.clip(G(cv2.dilate(P[1],np.ones((25,25))),8)*1.4-.1,0,1);pe=person(x,P[0]);sm=lambda a,b:(lambda t:t*t*(3-2*t))(np.clip((G(P[0],2.)-a)/(b-a),0,1));pe=np.maximum(pe*sm(.08,.30),sm(.45,.75))
    if n=='s2b':E_=np.zeros((h,w),f32);cv2.fillPoly(E_,[np.int32(np.array([(440,150),(486,150),(512,212),(529,262),(526,292),(500,302),(440,304),(390,310),(376,282),(440,288),(466,246)])*(w/950)*16)],1.,cv2.LINE_AA,4);pe=np.maximum(pe,G(E_,3.))
    e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(21,21));k=cv2.morphologyEx(cv2.morphologyEx(G(k*c,1.),cv2.MORPH_CLOSE,e),cv2.MORPH_OPEN,e)*(1-pe)
    dk_=np.clip((l-.10)/.10,0,1);B_=poly(n,h,w)*(1-pe)*dk_;k=np.maximum(k,B_*.96)
    v=x.max(2);v=np.clip(v/np.percentile(v[k>.5],95) if (k>.5).sum()>500 else v,0,1.15)
    k=k[...,None];r=(.05+.95*v**.95)[...,None];y=y*(1-k)+k*(RED*np.clip(r,0,1.1)+np.clip(g[...,None]-.72,0,1)*1.6);np.save(f'td3/p/{n}.npy',np.clip(y,0,1).astype(np.float16));q=np.uint8(np.clip(y,0,1)*255);R.append(cv2.resize(q,(int(w*640/h),640),interpolation=3));print(n,q.shape,flush=True)
cv2.imwrite('td3/f/ph.jpg',np.hstack(R),[1,90])
