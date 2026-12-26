"where does the man touch the sides of the clip?"
import cv2,sys,os,numpy as np;D=os.environ.get("D","g6/al")
for i in range(int(sys.argv[1]),int(sys.argv[2])):
    a=cv2.imread(f'{D}/{i:04d}.png',0)
    if a is None:continue
    f=lambda c:(lambda q:int(q[0]) if len(q) else None)(np.where(c>120)[0]);print(i,'L',f(a[:,4]),'R',f(a[:,-5]),end=' | ')
