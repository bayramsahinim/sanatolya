import sys;sys.path[:0]=['ak'];import cv2;from sr import one
k=sys.argv[1];x=cv2.imread(f'g7/{k}.png');y=one(x,.8);z=cv2.resize(x,(y.shape[1],y.shape[0]),interpolation=cv2.INTER_LANCZOS4);cv2.imwrite(f'g7/{k}.png',cv2.addWeighted(y,.55,z,.45,0));print(y.shape)
