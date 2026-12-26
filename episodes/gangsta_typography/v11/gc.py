import cv2,numpy as np
im=cv2.imread('/root/.claude/uploads/8ba8f4d5-50cb-5051-9efd-7812beae3a49/ca0bf662-image.jpg');d=dict(np.load('v11/ph.npz'));a=cv2.resize(d['pacP'][...,3],(736,736),interpolation=3)
P=lambda *p:np.int32([p])
m=np.full((736,736),cv2.GC_PR_BGD,np.uint8);m[a>120]=cv2.GC_PR_FGD;m[cv2.erode(a,np.ones((9,9),np.uint8))>235]=1;m[a<4]=2
fg=[P((134,262),(146,240),(163,222),(194,212),(233,237),(226,262),(212,285),(196,325),(178,300),(165,310),(150,290)),P((472,318),(500,290),(545,278),(585,315),(601,345),(596,392),(545,372),(520,330)),P((190,395),(270,370),(300,385),(300,560),(225,590),(215,480)),P((195,600),(440,600),(455,700),(200,722))]
bg=[P((436,268),(470,262),(478,300),(462,330),(470,352),(492,385),(488,400),(462,385),(440,350),(445,320)),P((0,0),(736,0),(736,190),(0,190)),P((236,250),(290,300),(300,345),(285,362),(240,365),(215,385),(190,385),(205,330)),P((462,640),(480,600),(560,736),(470,736)),P((0,0),(120,0),(120,736),(0,736)),P((180,680),(120,560),(150,600),(190,625)),P((610,190),(736,190),(736,736),(610,736))]
for p in fg:cv2.fillPoly(m,p,1)
for p in bg:cv2.fillPoly(m,p,0)
B=np.zeros((1,65));F=np.zeros((1,65));cv2.grabCut(im,m,None,B,F,6,cv2.GC_INIT_WITH_MASK);k=np.uint8((m==1)|(m==3));n,l,s,_=cv2.connectedComponentsWithStats(k);k=np.uint8(l==1+s[1:,4].argmax());k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
z=np.clip((cv2.GaussianBlur(cv2.resize(k.astype(np.float32),(2000,2000),interpolation=2),(0,0),3.2)-.5)*2.2+.42,0,1);d['pacP'][...,3]=np.uint8(z*255);np.savez('v11/ph.npz',**d);x=d['pacP'];o=[]
for c in((40,40,220),(240,240,240)):o.append(cv2.resize(np.uint8(x[...,:3]*z[...,None]+np.array(c)*(1-z[...,None])),(800,800),interpolation=3)[180:])
cv2.imwrite('v11/pp.jpg',np.hstack(o))
