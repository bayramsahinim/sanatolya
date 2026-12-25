import cv2,numpy as np
G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def fillin(a,m,tex,s=14):
    "a float img, m 0/1 mask of printing, tex high-frequency texture of same size"
    w=(1-m)[...,None]+1e-3;low=G(a*w,s)/G(w,s)[...,None];k=np.clip(G(m,1.6),0,1)[...,None];return np.clip(a*(1-k)+(low+tex)*k,0,255)
# ignition ring in polar coordinates
i=cv2.imread('v3/p/start_13.jpg').astype(np.float32);S=870/700;c=(272*S,416*S);R=260*S;N=1440
P=cv2.warpPolar(i,(330,N),c,R,cv2.INTER_CUBIC)            # rows = angle (0 = right, clockwise), cols = radius
r=np.arange(330)*R/330/S
band=((r>126)&(r<205)).astype(np.float32);ang=np.arange(N)*360/N;zone=((ang>158)&(ang<345)).astype(np.float32)
g=P.mean(2);loc=G(g,16);m=((g<loc*.93)&(band[None]*zone[:,None]>0)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3)));m=cv2.dilate(m,np.ones((13,9))).astype(np.float32)*band[None]
det=P-G(P,14);b=det[int(20*4):int(146*4)];t=np.vstack([b,b[::-1],b])[:N] ;t=np.roll(np.vstack([t,t[::-1]])[:N],640,0)
P2=fillin(P,m,t*.9)
back=cv2.warpPolar(P2,(i.shape[1],i.shape[0]),c,R,cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP);y,x=np.mgrid[:i.shape[0],:i.shape[1]];rr=np.hypot(x-c[0],y-c[1])/S;k=np.clip((rr-122)/4,0,1)*np.clip((209-rr)/4,0,1);k=k[...,None]
o=i*(1-k)+back*k;cv2.imwrite('v3/p/start_c.jpg',o,[1,96])
# burlap sack
s=cv2.imread('v3/p/sack_10.jpg').astype(np.float32);S2=1927/700;g=s.mean(2);loc=G(g,34);box=np.zeros(g.shape,np.float32);box[int(130*S2):int(645*S2),int(66*S2):int(362*S2)]=1
m=((G(g,3.2)<G(g,60)*.93)).astype(np.uint8);m=(cv2.dilate(m,np.ones((17,17)))*box).astype(np.float32)
m=np.maximum(m,cv2.boxFilter(m,-1,(41,41))>.35).astype(np.float32)*box
d=s-G(s,9);t=d[int(42*S2):int(125*S2),int(70*S2):int(395*S2)];n=int(np.ceil(s.shape[0]/t.shape[0]));T=np.vstack([t if q%2==0 else t[::-1] for q in range(n)])[:s.shape[0]];F=np.zeros_like(s);x0=int(70*S2);F[:,x0:x0+T.shape[1]]=T
cv2.imwrite('v3/p/sack_c.jpg',fillin(s,m,F,40),[1,96])
# phone dial digits
h=cv2.imread('v3/p/hello_12.jpg');S3=h.shape[0]/700;yy,xx=np.mgrid[:h.shape[0],:h.shape[1]];cx,cy=219*S3,494*S3;q=np.hypot(xx-cx,(yy-cy)*.98)/S3
m=((h.mean(2)>70)&(q>44)&(q<78)).astype(np.uint8)*255;cv2.imwrite('v3/p/hello_c.jpg',cv2.inpaint(h,cv2.dilate(m,np.ones((9,9))),7,cv2.INPAINT_TELEA),[1,96])
# studio screen
f=cv2.imread('v3/p/funky_70.jpg');S4=f.shape[0]/700;a=f[int(135*S4):int(245*S4),int(435*S4):int(560*S4)];mm=cv2.dilate((a.mean(2)>45).astype(np.uint8)*255,np.ones((25,25)));f[int(135*S4):int(245*S4),int(435*S4):int(560*S4)]=cv2.inpaint(a,mm,9,cv2.INPAINT_TELEA);cv2.imwrite('v3/p/studio_c.jpg',f,[1,96])
v=lambda p:(lambda x:cv2.resize(x,None,fx=700/x.shape[0],fy=700/x.shape[0]))(cv2.imread(f'v3/p/{p}_c.jpg'))
cv2.imwrite('c0.jpg',np.hstack([v('start'),v('sack'),v('hello'),v('studio')]))
