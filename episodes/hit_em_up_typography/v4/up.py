import sys,os;os.environ['TH']='2'
src=open('h3/sr.py').read().split("O=cv2.DIS")[0].replace("[C.compile_model(f'h3/w/{n}.xml','CPU',cf) for n in('1xDeH264_realplksr','4xNomosWebPhoto_RealPLKSR')]","[None,C.compile_model('h3/w/4xNomosWebPhoto_RealPLKSR.xml','CPU',cf)]");exec(src)
n=sys.argv[1];im=cv2.imread(f'h4/p/{n}0.jpg').astype(f)
if n=='l':im=im[0:936,168:792]
else:im=im[430:1190,168:960]
s=.8;x=cv2.resize(im,None,fx=s,fy=s,interpolation=3);h,w=x.shape[:2];O=np.zeros((h*4,w*4,3),f);Z=np.zeros((h*4,w*4,1),f);T=240;P=24
for y in range(0,h,T):
    for q in range(0,w,T):
        a,b,c,d=max(0,y-P),min(h,y+T+P),max(0,q-P),min(w,q+T+P);a=max(0,b-T-2*P);c=max(0,d-T-2*P);r=net(U,x[a:b,c:d]);m=np.ones(r.shape[:2],np.uint8);m=np.clip(cv2.distanceTransform(cv2.copyMakeBorder(m[1:-1,1:-1],1,1,1,1,0,value=0),2,5)/60,.001,1)[...,None]
        O[a*4:b*4,c*4:d*4]+=r*m;Z[a*4:b*4,c*4:d*4]+=m
O/=Z;y=cv2.resize(O,(im.shape[1]*2,im.shape[0]*2),interpolation=3);o=cv2.resize(im,(im.shape[1]*2,im.shape[0]*2),interpolation=4);y=.75*y+.25*o
cv2.imwrite(f'h4/p/{n}2.png',np.uint8(y.clip(0,255)+.5));print(n,y.shape)
