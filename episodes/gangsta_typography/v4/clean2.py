import cv2,numpy as np
G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
# road shield: replace bright paint inside an ellipse by asphalt from just below
a=cv2.imread('v3/p/trip_7.jpg').astype(np.float32);k=1.6;h,w=a.shape[:2];M=np.zeros((h,w),np.float32)
pts=np.array([[668,226],[690,214],[800,215],[925,224],[1000,232],[1016,242],[980,250],[800,252],[720,244]])*k+[0,700];cv2.fillPoly(M,[np.int32(pts)],1);M=G(M,3)[...,None]
src=np.roll(a,-62,0);low=G(a*(1-M),40)/np.maximum(G((1-M[...,0]),40),.05)[...,None];tex=src-G(src,14);a=a*(1-M)+np.clip(low*.9+tex*.8,0,255)*M;cv2.imwrite('v3/p/trip_c.jpg',a,[1,96])
# car windscreen: lettering becomes dark glass
b=cv2.imread('v3/p/lac_9.jpg').astype(np.float32);k=1280/1200;h,w=b.shape[:2];M=np.zeros((h,w),np.float32)
cv2.fillPoly(M,[np.int32((np.array([[378,668],[690,706],[728,742],[765,800],[700,806],[640,790],[400,768],[352,752]])-[0,362])*k)],1);M=G(M,2.5)[...,None]
y=np.linspace(0,1,h)[:,None,None];gl=np.float32([22,26,30])*(1.3-y)+G(b,26)*.22;b=b*(1-M)+gl*M;cv2.imwrite('v3/p/lac_c.jpg',b,[1,96])
# tied, full sack: pinch the neck, belly out, round shading -> BGRA png
s=cv2.imread('v3/p/sack_c.jpg').astype(np.float32);h,w=s.shape[:2];k=h/700;x0,x1,y0,y1=70*k,358*k,38*k,662*k
OH,OW=1300,1300;yy,xx=np.mgrid[:OH,:OW].astype(np.float32);v=yy/OH;u=(xx-OW/2)/(OW/2)
pr=np.interp(v[:,0],[0,.05,.13,.17,.21,.32,.5,.7,.86,.95,1],[.46,.42,.24,.19,.24,.60,.84,.93,.88,.74,.60]);pr=np.convolve(np.pad(pr,80,'edge'),np.ones(161)/161,'same')[80:-80][:,None].astype(np.float32)
q=u/pr;as_=np.arcsin(np.clip(q,-1,1))/(np.pi/2)
mx=(x0+x1)/2+as_*(x1-x0)/2*.97;my=y0+(.03+.94*v+.018*q*q*(v-.4))*(y1-y0)
o=cv2.remap(s,mx,my.astype(np.float32),cv2.INTER_CUBIC);o=np.clip(o+1.6*(o-G(o,3)),0,255);n=np.sqrt(np.clip(1-q*q,0,1))
fold=1+.20*np.sin(as_*26+3*np.sin(v*5))*np.exp(-((v-.19)/.10)**2);sh=np.clip((.30+.78*n)*(1.05-.22*np.clip(q,-1,1))*fold*(1.08-.35*np.clip((v-.75)/.25,0,1)),0,1.35)
o=o*sh[...,None];rope=np.exp(-((v-.168-.012*q*q)/.013)**2);tw=.75+.25*np.sin(as_*60+v*300);o=o*(1-rope[...,None])+np.float32([70,120,165])*(tw*(.4+.6*n))[...,None]*rope[...,None]
al=np.clip((1-np.abs(q))*pr*OW/2/2.2,0,1)*np.clip((OH-6-yy-26*q*q)/3,0,1)*np.clip((yy-6-14*np.abs(np.sin(as_*7)))/3,0,1)
cv2.imwrite('v3/p/sackfat.png',np.dstack([np.clip(o,0,255),al*255]).astype(np.uint8))
r=lambda x:cv2.resize(np.clip(x,0,255).astype(np.uint8),None,fx=600/x.shape[0],fy=600/x.shape[0]);cv2.imwrite('c0.jpg',np.hstack([r(np.clip(a*1.6,0,255)),r(b*1.),r(o*al[...,None])]))
