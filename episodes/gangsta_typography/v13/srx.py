import sys;sys.path.insert(0,'v11')
from sr import *
for i in map(int,sys.argv[1:]):cv2.imwrite(f'v11/hi/{i:04d}.jpg',one(cv2.imread(f'v11/ref/f/{i:04d}.png'),.5),[1,95])
