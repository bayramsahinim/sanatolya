import cv2,numpy as np
from isn import isnet
from por import portrait
from e3 import *
K=2593/1500
poly=np.array([(536,792),(523,808),(522,790),(538,770),(540,745),(560,729),(600,728),(624,742),(634,772),(637,792),(630,815),(626,845),(660,853),(715,872),(750,915),(778,1000),(776,1050),(748,1078),(757,1110),(737,1165),(708,1250),(702,1345),(700,1425),(615,1428),(613,1385),(638,1335),(632,1255),(600,1298),(540,1306),(455,1296),(418,1240),(428,1190),(480,1108),(515,1085),(500,1075),(492,1040),(494,1002),(510,965),(517,905),(548,893),(536,860),(530,820)])*K
im=cv2.imread('v2/ez1.png');x0,y0,x1,y1=640,1180,1440,2520;c=im[y0:y1,x0:x1];p=np.int32(poly-[x0,y0])
pl=np.zeros(c.shape[:2],np.uint8);cv2.fillPoly(pl,[p],1);E=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
g=np.zeros_like(pl);g[cv2.dilate(pl,E(15))>0]=2;g[pl>0]=3;g[cv2.erode(pl,E(19))>0]=1
b=cv2.bilateralFilter(c,9,30,7);cv2.grabCut(b,g,None,np.zeros((1,65)),np.zeros((1,65)),3,cv2.GC_INIT_WITH_MASK)
m=np.uint8((g==1)|(g==3));m=cv2.morphologyEx(cv2.morphologyEx(m,cv2.MORPH_CLOSE,E(11)),cv2.MORPH_OPEN,E(11));m=cv2.GaussianBlur(m.astype(np.float32),(0,0),2.5);m=np.clip((m-.5)*3+.5,0,1)
# source grain is film grain: light denoise only
c=cv2.fastNlMeansDenoisingColored(c,None,5,5,5,15);cv2.imwrite('v2/ezb_n.png',cv2.resize(c,None,fx=1.5,fy=1.5,interpolation=cv2.INTER_CUBIC));cv2.imwrite('ph/ezb_a.png',np.uint8(m*255))
a=portrait('ezb',1300,rimc=(255,170,70));v=[cv2.resize(show(a,(26,16,30)),(int(1000*a.shape[1]/a.shape[0]),1000))]
# car
r=cv2.imread('v2/lr7.png');r[453:490,612:756]=cv2.GaussianBlur(r[453:490,612:756],(0,0),7)   # hide the number plate
q=isnet(r);q=np.clip((q-.45)*4+.5,0,1);n,l,s,_=cv2.connectedComponentsWithStats(np.uint8(q>.5));q=q*(cv2.dilate(np.uint8(l==1+s[1:,4].argmax()),E(5)));cv2.imwrite('v2/car_m.png',np.uint8(q*255));cv2.imwrite('v2/car_c.png',r)
o=np.uint8(r*q[...,None]+np.array([40,30,120])*(1-q[...,None]));v.append(cv2.resize(o,(1333,1000)));cv2.imwrite('v2/m2.jpg',np.hstack(v))
