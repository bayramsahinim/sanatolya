"orange versions (so*.png) of the ivory SLIP letters (sl*.png)"
import cv2,numpy as np
for k in range(4):
    i=cv2.imread(f'b/p/sl{k}.png',-1);f=i.astype(np.float32);v=f[...,:3].mean(2,keepdims=True)/218;f[...,:3]=np.clip(np.array([30,106,236],np.float32)*v**1.2,0,255)
    a=(i[...,3]>128).astype(np.uint8);d=cv2.distanceTransform(cv2.copyMakeBorder(a,1,1,1,1,cv2.BORDER_CONSTANT),cv2.DIST_L2,5)[1:-1,1:-1];w=np.clip((d-7)/3,0,1)[...,None];f[...,:3]=f[...,:3]*w+i[...,:3]*(1-w)
    cv2.imwrite(f'b/p/so{k}.png',np.uint8(f));h=cv2.imread(f'b/p/sl{k}_h.png',-1);cv2.imwrite(f'b/p/so{k}_h.png',h)
