"vertical cover: the chains in gold, the red sun behind the head, no text"
s=open('cov/cov.py').read();exec(s[:s.index("PI=(48")])
def cover(out,sc=1.0,top=20,sy=640,sr=470):
    L();F=bg();cx=940;ox=540-cx*sc;sun(F,540,sy,sr)
    P=np.load('ak/P4.npy').astype(f32);o=cv2.imread('ak/p4.png').astype(f32)/255;a=cv2.imread('ak/p4_a.png',0).astype(f32)/255
    a=np.clip((a-.55)/.4,0,1);n=np.zeros(a.shape,np.uint8);cv2.fillPoly(n,[np.int32([(675,1000),(1300,1000),(1275,1170),(1190,1182),(1108,1186),(1085,1225),(1000,1295),(860,1306),(725,1280),(690,1160)])],255);n=G(n.astype(f32)/255,3.)[...,None];P=P*(1-n)+n*(o@f32([.114,.587,.299]))[...,None]
    q=np.zeros(a.shape,np.uint8);cv2.fillPoly(q,[np.int32([(1070,486),(1272,532),(1276,552),(1255,610),(1225,620),(1200,550),(1070,512)])],255);t=G(q.astype(f32)/255,1.5);a=np.maximum(a,t);P=P*(1-t[...,None])+o*t[...,None]
    y,x=np.mgrid[0:1900,0:1900].astype(f32);st=np.exp(-(((x-660)**2+(y-879)**2)/22**2));a=np.maximum(a,np.clip(st*1.6,0,1)*(x>640))
    g=np.clip(P.mean(2)/.97,0,1)
    M=A([[sc*C.z,0,ox*C.z],[0,sc*C.z,(top-20)*C.z]]);w=lambda im:cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    p,al,gm=w(P),np.clip(w(a),0,1)[...,None],np.clip(w(g),0,1)[...,None]
    d=(P-G(P,2.));p=p+.35*w(d)
    # what is not the man himself multiplies: lens glass and the gaps between the chains take the colour behind them
    F=F*gm*(1-al)+p*al
    ex,ey=ox+660*sc,(top-20)+879*sc;X,Y=np.abs(wx()-ex),np.abs(wy()-ey);r=np.hypot(X,Y);f=np.exp(-r/11)+.85*np.exp(-Y/2.2)*np.exp(-X/75)+.55*np.exp(-X/2.2)*np.exp(-Y/50);F=F+(1.05-F)*np.clip(f,0,1)[...,None]
    k=np.clip((wy()-1500)/600,0,1)[...,None]**1.3*.45;F=F*(1-k)+k*BLK
    fin(F,2,out)
cover('/home/user/sanatolya/output/Akon_Ghetto_kapak_9x16.png',top=40)
