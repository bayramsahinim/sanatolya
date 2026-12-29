import cv2,numpy as np
from scipy.interpolate import splprep,splev
S='pl/';g=cv2.imread(S+'w/gg.png',0);f=np.float32
A=[(78,590),(84,500),(100,430),(125,350),(160,285),(210,230),(270,190),(350,160),(450,140),(560,132),(700,132),(850,140),(1000,155),(1080,172),(1135,205),(1170,245),(1186,290),(1180,345),(1155,410),(1110,480),(1040,560),(950,640),(850,710),(740,768),(620,820),(510,850),(400,858),(300,842),(210,800),(140,740),(95,670)]
B=[(1440,400),(1438,330),(1455,285),(1490,240),(1545,195),(1620,160),(1720,130),(1840,110),(1980,102),(2110,102),(2200,120),(2255,155),(2280,205),(2282,270),(2270,340),(2240,410),(2190,500),(2110,600),(2010,685),(1900,745),(1800,785),(1720,788),(1650,760),(1590,700),(1530,620),(1480,530),(1450,460)]
v=cv2.cvtColor(g,8);out=[]
for L,n in((A,'gl'),(B,'gr')):
    p=np.array(L+[L[0]],float)+(1350,1250);k,_=splprep(p.T,s=len(L)*8,per=1);q=np.array(splev(np.linspace(0,1,400),k)).T;m=np.zeros(g.shape,np.uint8);cv2.fillPoly(m,[np.int32(q*16)],255,cv2.LINE_AA,4);cv2.imwrite(S+f'w/{n}.png',m);out.append(q);v[...,2]=np.maximum(v[...,2],m//2)
np.savez(S+'w/lens.npz',l=out[0],r=out[1]);cv2.imwrite(S+'q/a.jpg',cv2.resize(v[1250:2200,1350:3750],None,fx=.6,fy=.6,interpolation=3))

import openvino as ov
x=cv2.imread(S+'w/ca.jpg');x=cv2.copyMakeBorder(x,0,0,492,492,cv2.BORDER_REPLICATE);h,w=x.shape[:2]
M=ov.Core().compile_model(S+'../models/bi.onnx','CPU',{'INFERENCE_PRECISION_HINT':'bf16'})
def run(q):
    z=cv2.resize(q,(1024,1024),interpolation=3)[...,::-1]/255.;z=((z-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(f);r=M(z)[len(M.outputs)-1][0,0]
    if r.max()>1.01 or r.min()<-.01:r=1/(1+np.exp(-r))
    return cv2.resize(r,(q.shape[1],q.shape[0]),interpolation=2).clip(0,1)
a=run(x);b=a.copy();t=run(x[250:2050,1000:2800]);u=np.zeros((1800,1800),f);u[120:-120,120:-120]=1;u=cv2.GaussianBlur(u,(0,0),50);b[250:2050,1000:2800]=b[250:2050,1000:2800]*(1-u)+t*u
cv2.imwrite(S+'w/cam.png',np.uint8(b[:,492:-492]*255));y=cv2.imread(S+'w/ca.jpg');m=b[:,492:-492,None];c=np.uint8(y*m+(40,40,200)*(1-m));cv2.imwrite(S+'q/b.jpg',cv2.resize(c,None,fx=.4,fy=.4,interpolation=3))
