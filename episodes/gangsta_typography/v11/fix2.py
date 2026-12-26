import sys;sys.path.insert(0,'v11')
from lam import *
BX={}
for i,(a,b) in {446:(620,700),447:(610,680),448:(615,685),449:(605,675)}.items():BX[i]=('o',a-16,b+16,290,435)
for i,(a,b) in {450:(585,670),451:(608,705),452:(600,705),453:(610,690),454:(620,690),455:(618,690),456:(620,690),457:(600,675),458:(605,680)}.items():BX[i]=('o',a-16,b+16,232,484)
for i,(a,b) in {459:(580,675),460:(620,710),461:(580,675)}.items():BX[i]=('o',a-16,b+16,272,452)
BX[351]=BX[352]=('m',592,694,286,402)
BX[313]=('o',570,690,265,455)
for i in range(351,369):BX[i]=('m',592,694,286,402)
for i in range(359,363):BX[i]=('m',592,694,286,394)
BX[351]=('m',600,694,300,424);BX[352]=('m',600,694,300,430)
for i in map(int,sys.argv[1:]):
    src,a,b,xa,xb=BX[i];x=cv2.imread(f'v11/ref/f/{i:04d}.png' if src=='o' else f'v11/mgb/{i:04d}.png');n=512;x0,y0=104,392;c=x[y0:y0+n,x0:x0+n];k=np.zeros((n,n),f32);k[a-y0:b-y0,xa-x0:xb-x0]=1
    r=L.run(None,{L.get_inputs()[0].name:(c[...,::-1].astype(f32)/255).transpose(2,0,1)[None],L.get_inputs()[1].name:k[None,None]})[0][0].transpose(1,2,0)[...,::-1]
    r=r*(255 if r.max()<3 else 1);w=cv2.GaussianBlur(k,(0,0),2)[...,None];y=x.copy();y[y0:y0+n,x0:x0+n]=np.uint8(np.clip(c*(1-w)+r*w,0,255));cv2.imwrite(f'v11/mg/{i:04d}.png',y)
