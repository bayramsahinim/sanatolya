import sys;sys.path[:0]=['ak','g6'];import cv2,numpy as np;from sr import one
U='/root/.claude/uploads/8ba8f4d5-50cb-5051-9efd-7812beae3a49/'
k,f=sys.argv[1:3];x=cv2.imread(f'{U}{f}-image.jpg')
if k in('eP','eD'):x=cv2.fastNlMeansDenoisingColored(x,None,3,4,5,15)
if k=='eF':x=cv2.fastNlMeansDenoisingColored(x,None,2,2,5,15)
for _ in range(2 if k!='eC' else 2):
    if max(x.shape[:2])>1100:break
    y=one(x,.8);z=cv2.resize(x,(y.shape[1],y.shape[0]),interpolation=cv2.INTER_LANCZOS4);x=cv2.addWeighted(y,.62,z,.38,0)
if min(x.shape[:2])<1500:x=cv2.resize(x,None,fx=1600/x.shape[1],fy=1600/x.shape[1],interpolation=cv2.INTER_LANCZOS4)
cv2.imwrite(f'g7/{k}.png',x);print(k,x.shape)
