import cv2,numpy as np,glob,sys
F=[cv2.putText(cv2.resize(cv2.imread(f),(640,360)),f[-8:-4],(6,350),0,.6,(0,255,0),2) for f in sorted(glob.glob(sys.argv[1]+'/*.png'))]
while len(F)%3:F.append(F[0]*0)
cv2.imwrite('b/t.jpg',np.vstack([np.hstack(F[i:i+3]) for i in range(0,len(F),3)]))
