import cv2,numpy as np,subprocess,sys
from multiprocessing import Pool
cv2.setNumThreads(1);U='song.mp3'
L=[('A',k) for k in range(137)]+[('B',k) for k in range(149)]+[('C',k) for k in range(173)]+[('D',k) for k in range(218)];N=len(L);P_=lambda i:'b/full/%s/%04d.png'%L[i]
y,x=np.mgrid[:1080,:1920].astype(np.float32);u,v=(x-960)/960,(y-540)/540;vg=(1-.20*np.clip(u*u*.6+v*v*.5-.15,0,1))[...,None]
def go(i):
    f=cv2.imread(P_(i));g=cv2.resize(f.mean(2).astype(np.float32),(240,135));m=0
    if i and L[i][0]==L[i-1][0]:m=np.hypot(*np.moveaxis(cv2.calcOpticalFlowFarneback(np.uint8(cv2.resize(cv2.imread(P_(i-1)).mean(2).astype(np.float32),(240,135))),np.uint8(g),None,.5,4,21,3,5,1.1,0),-1,0)).mean()/2.4
    f=cv2.resize(f,(1920,1080),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)/255;f=np.clip(f+.35*(f-cv2.GaussianBlur(f,(0,0),1.3)),0,1);e=.0006+.0016*min(m/6,1)
    q=lambda c,s:cv2.warpAffine(c,np.float32([[1+s,0,-960*s],[0,1+s,-540*s]]),(1920,1080),borderMode=cv2.BORDER_REPLICATE)
    f=np.dstack([q(f[...,0],e),f[...,1],q(f[...,2],-e)]);b=cv2.GaussianBlur(cv2.resize(np.clip(f-.72,0,1),(480,270),interpolation=cv2.INTER_AREA),(0,0),5.5);f=1-(1-f)*(1-.55*cv2.resize(b,(1920,1080)))
    f=np.clip(f*vg,0,1);f=f+.16*(f*f*(3-2*f)-f);n=cv2.GaussianBlur(np.random.RandomState(i).randn(1080,1920).astype(np.float32),(0,0),.8);l=f.mean(2);f+=(.036*n*(.35+1.3*l*(1-l)*2))[...,None]
    return np.uint8(np.clip(f*1.03-.012,0,1)*255),m
if __name__=='__main__':
    P=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1920x1080 -r 30 -i - -i {U} -map 0:v -map 1:a -t {N/30:.4f} -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart {sys.argv[1]}'.split(),stdin=subprocess.PIPE);S=[];M=[]
    with Pool(4) as p:
        for i,(f,m) in enumerate(p.imap(go,range(N),chunksize=2)):
            P.stdin.write(f.tobytes());M.append(m)
            if i%8==0:S.append(cv2.putText(cv2.resize(f,(480,270),interpolation=cv2.INTER_AREA),f'{i/30:.2f}',(6,262),0,.6,(0,255,0),2))
    P.stdin.close();P.wait()
    for j in range(0,len(S),28):
        s=S[j:j+28]
        while len(s)%4:s.append(s[0]*0)
        cv2.imwrite(f'b/S{j//28}.jpg',np.vstack([np.hstack(s[i:i+4]) for i in range(0,len(s),4)]))
    print(N,'median motion',np.median(M),'still %',100*np.mean(np.array(M)<.02))
