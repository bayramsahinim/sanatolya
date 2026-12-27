import sys,os
exec(open('h5/cut.py').read().split("im=cv2")[0]);exec("def mat"+open('h5/cut.py').read().split("def mat")[1].split("a=mat(im)")[0])
for i in map(int,sys.argv[1:]):
    if not os.path.exists(f'h6/g/m{i:03d}.npy'):np.save(f'h6/g/m{i:03d}.npy',mat(cv2.imread(f'h5/g/u{i:03d}.png')).astype(np.float16))
