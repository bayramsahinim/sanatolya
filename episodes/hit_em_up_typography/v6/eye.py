import sys,os;os.environ['TH']='1'
src=open('h6/up.py').read().split("n=sys.argv[1]")[0];exec(src)
x=cv2.imread('h6/p/d2.png').astype(f)[1085:1265,493:753];y=net(U,x);cv2.imwrite('h6/p/eye.png',np.uint8(y.clip(0,255)+.5))
exec(open('h5/cut.py').read().split("im=cv2")[0]);exec("def mat"+open('h5/cut.py').read().split("def mat")[1].split("a=mat(im)")[0])
np.save('h6/p/ba.npy',mat(cv2.imread('h4/p/b0.jpg')).astype(np.float16))
