import cv2,numpy as np,subprocess,sys
N=137;U='/root/.claude/uploads/8ba8f4d5-50cb-5051-9efd-7812beae3a49/daa85031-download.mp3';O=sys.argv[1]
P=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1920x1080 -r 30 -i - -i {U} -map 0:v -map 1:a -t {N/30:.4f} -af afade=t=out:st={N/30-.12:.3f}:d=0.12 -c:v libx264 -preset slow -crf 15 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart {O}'.split(),stdin=subprocess.PIPE)
y,x=np.mgrid[:1080,:1920].astype(np.float32);u,v=(x-960)/960,(y-540)/540;vg=(1-.20*np.clip(u*u*.6+v*v*.5-.15,0,1))[...,None];r=np.random.RandomState(2);pg=None;S=[];mo=[]
for k in range(N):
    f=cv2.imread(f'b/out/{k:04d}.png');f=cv2.resize(f,(1920,1080),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)/255;f=np.clip(f+.35*(f-cv2.GaussianBlur(f,(0,0),1.3)),0,1);g=cv2.resize(f.mean(2),(240,135));m=0 if pg is None else np.hypot(*np.moveaxis(cv2.calcOpticalFlowFarneback(np.uint8(pg*255),np.uint8(g*255),None,.5,4,21,3,5,1.1,0),-1,0)).mean()/2.4;pg=g;mo.append(m)
    e=.0006+.0016*min(m/6,1)                                   # lens fringe grows with speed
    q=lambda c,s:cv2.warpAffine(c,np.float32([[1+s,0,-960*s],[0,1+s,-540*s]]),(1920,1080),borderMode=cv2.BORDER_REPLICATE)
    f=np.dstack([q(f[...,0],e),f[...,1],q(f[...,2],-e)]);b=cv2.GaussianBlur(np.clip(f-.72,0,1),(0,0),22);f=1-(1-f)*(1-.55*b)
    f=f*vg;f=np.clip(f,0,1);f=f+.16*(f*f*(3-2*f)-f);n=cv2.GaussianBlur(r.randn(1080,1920).astype(np.float32),(0,0),.8);l=f.mean(2);f+=(.040*n*(.35+1.3*l*(1-l)*2))[...,None]
    f=np.uint8(np.clip(f*1.03-.012,0,1)*255);P.stdin.write(f.tobytes())
    if k%7==0:S.append(cv2.resize(f,(480,270),interpolation=cv2.INTER_AREA))
P.stdin.close();P.wait()
while len(S)%4:S.append(S[0]*0)
cv2.imwrite('b/s.jpg',np.vstack([np.hstack(S[i:i+4]) for i in range(0,len(S),4)]));print('motion %/frame',np.round(mo,1).tolist())
