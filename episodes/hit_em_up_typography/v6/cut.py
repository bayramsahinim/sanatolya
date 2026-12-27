"mattes of the photographs"
exec(open('h5/cut.py').read().split("im=cv2")[0]);exec("def mat"+open('h5/cut.py').read().split("def mat")[1].split("a=mat(im)")[0])
R=[]
for n,p in(('s','h6/p/s2.png'),('h','h6/p/h2.png'),('m','h6/p/m2.png'),('w','h4/p/w2.png')):
    x=cv2.imread(p);a=mat(x);np.save(f'h6/p/{n}a.npy',a.astype(np.float16));a=a[...,None];y=np.uint8(x*a+f([120,255,120] if n in'mw' else [255,255,255])*(1-a));k=760/y.shape[0];R.append(cv2.resize(y,None,fx=k,fy=k,interpolation=3))
cv2.imwrite('h3/z.jpg',np.hstack(R),[1,92])
