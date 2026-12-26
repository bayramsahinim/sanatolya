import sys;sys.path[:0]=['ak'];import cv2,numpy as np
from sr import one
U='/root/.claude/uploads/8ba8f4d5-50cb-5051-9efd-7812beae3a49/';k,f=sys.argv[1].split('=');import glob
x=cv2.imread(glob.glob(U+f+'*')[0]);x=one(x,1.);x=one(x,.5) if max(x.shape)<1700 else x;cv2.imwrite(f'g7/{k}.png',x);print(k,x.shape)
