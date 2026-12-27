import sys,glob
n,u,k=sys.argv[1:4];exec(open('ak/sr.py').read().split('if __name__')[0])
x=cv2.imread(glob.glob('uploads/'+u+'*')[0]);cv2.imwrite(f'td5/ph/{n}0.png',x)
for i in range(int(k)):x=one(x,1. if i==0 else .5)
cv2.imwrite(f'td5/ph/{n}.png',x);print(n,x.shape)
