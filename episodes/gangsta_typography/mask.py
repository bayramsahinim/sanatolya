import cv2,numpy as np
Z={'cube':(1.888,[(135,245),(100,285),(82,350),(65,425),(62,455),(95,482),(200,482),(300,462),(352,440),(385,400),(402,352),(396,300),(376,245),(345,208),(300,200),(290,190),(285,140),(278,100),(262,55),(200,42),(140,60),(128,110),(128,180)]),
'eazy':(1.965,[(218,95),(245,85),(275,45),(320,24),(370,30),(402,58),(425,95),(436,150),(441,226),(470,262),(487,300),(484,360),(440,412),(330,402),(225,398),(120,384),(100,350),(118,312),(150,300),(198,318),(212,285),(245,250),(292,230),(285,200),(268,160),(262,122),(222,118)]),
'pac':(3.85,[(80,40),(95,12),(130,1),(170,12),(182,60),(190,75),(184,100),(200,122),(240,145),(275,180),(291,205),(291,470),(190,483),(118,488),(50,482),(15,470),(28,440),(18,418),(48,370),(70,290),(84,215),(100,165),(122,152),(108,125),(98,95)])}
row=[]
for k,(s,p) in Z.items():
    im=cv2.imread(f'ph/{k}_c.png');i=cv2.imread(f'ph/{k}_m.png',0)
    pl=np.zeros(im.shape[:2],np.uint8);cv2.fillPoly(pl,[np.int32(np.array(p)*s)],1)
    E=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
    n=int(13*s)|1;inn=cv2.erode(pl,E(n));out=cv2.dilate(pl,E(n))
    g=np.where(out>0,np.where(pl>0,3,2),0).astype(np.uint8);g[inn>0]=1;g[(i>235)&(pl>0)]=1
    f=.5;sm=cv2.resize(im,None,fx=f,fy=f);gs=cv2.resize(g,(sm.shape[1],sm.shape[0]),interpolation=cv2.INTER_NEAREST)
    cv2.grabCut(sm,gs,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
    m=((gs==1)|(gs==3)).astype(np.uint8);m=cv2.morphologyEx(cv2.morphologyEx(m,cv2.MORPH_CLOSE,E(9)),cv2.MORPH_OPEN,E(9))
    nn,l,st,_=cv2.connectedComponentsWithStats(m);m=(l==1+st[1:,4].argmax()).astype(np.float32)
    m=cv2.resize(cv2.GaussianBlur(m,(0,0),3),(im.shape[1],im.shape[0]),interpolation=cv2.INTER_CUBIC);m=np.clip((m-.5)*4+.5,0,1)
    cv2.imwrite(f'ph/{k}_a.png',np.uint8(m*255))
from eng import *
for k in Z:
    im=cv2.imread(f'ph/{k}_c.png');m=cv2.imread(f'ph/{k}_a.png',0).astype(np.float32)/255
    a=sticker(im,m,scale=1100/im.shape[0],p=6,mix=.3,border=11);b=show(a);row.append(cv2.resize(b,(int(b.shape[1]*1000/b.shape[0]),1000)))
cv2.imwrite('ph/st.jpg',np.hstack(row))
