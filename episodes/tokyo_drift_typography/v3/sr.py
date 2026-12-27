import sys,os,glob
j=int(sys.argv[1]);sys.argv=['x'];exec(open('ak/sr.py').read().split("if __name__")[0]);cv2.setNumThreads(1)
for f in sorted(glob.glob('td3/src/*.png'))[j::4]:
    o=f.replace('src','hi').replace('.png','.jpg')
    if not os.path.exists(o):cv2.imwrite(o,one(cv2.imread(f),.55),[1,95])
