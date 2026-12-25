import cv2,numpy as np,sys
def run(f,T,crop):
    c=cv2.VideoCapture(f);p=None;o=[]
    while len(o)<T*30:
        k,x=c.read()
        if not k:break
        x=x[40:680] if crop else x
        g=cv2.resize(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY),(240,150))
        if p is not None:
            w=cv2.calcOpticalFlowFarneback(p,g,None,.5,3,21,3,5,1.1,0);o.append((np.hypot(w[...,0],w[...,1]).mean()/240*100,np.abs(g.astype(int)-p).mean()))
        p=g
    o=np.array(o);h=cv2.cvtColor(x,cv2.COLOR_BGR2HSV)
    print(f[-26:],'| mean motion %%width/frame %.2f | median %.2f | frames nearly still (<0.15) %.0f%% | mean change %.1f'%(o[:,0].mean(),np.median(o[:,0]),100*(o[:,0]<.15).mean(),o[:,1].mean()))
import glob
if len(sys.argv)>1: run(sys.argv[1],22,0)
else:
    for f in sorted(glob.glob('/root/.claude/uploads/*/*.mp4')):run(f,10.4,1)
    run('film.mp4',22,0)
