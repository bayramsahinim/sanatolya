"One minute. The drifts are played whole, from the first slide to the smoke, and the smoke or the car itself brings the next picture"
import sys
_b=open('td2/movie.py').read();_b=_b[:_b.index('S=[(0,s1,None,0,0)')];_bb=sys.argv;exec(_b);_a=_bb
_np2=npy
@lru_cache(None)
def npy(k):
    import os
    return np.load(f'td3/p/{k}.npy').astype(f32) if os.path.exists(f'td3/p/{k}.npy') else _np2(k)
_pic=pic
@lru_cache(None)
def pic(k):
    import os
    return np.load(f'td3/p/{k}.npy').astype(f32)[...,:3].copy() if os.path.exists(f'td3/p/{k}.npy') else _pic(k)
@lru_cache(7)
def nig(i):return cv2.imread(f'td3/g/{i:05d}.jpg')
@lru_cache(3)
def flow(i):
    a,b=(cv2.cvtColor(cv2.resize(nig(k),(960,400),interpolation=3),cv2.COLOR_BGR2GRAY) for k in(i,i+1));D_=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    return [cv2.resize(cv2.GaussianBlur(D_.calc(p,q,None),(0,0),2.),(1920,800))*2 for p,q in((a,b),(b,a))]
_gy,_gx=np.mgrid[0:800,0:1920].astype(np.float32)
@lru_cache(4)
def tween(i,k):
    "the picture between two frames, worked out from the movement"
    k/=8.
    if k==0:return nig(i).astype(f32)/255
    f,g=flow(i);a=cv2.remap(nig(i),_gx-f[...,0]*k,_gy-f[...,1]*k,1,borderMode=cv2.BORDER_REPLICATE).astype(f32);b=cv2.remap(nig(i+1),_gx-g[...,0]*(1-k),_gy-g[...,1]*(1-k),1,borderMode=cv2.BORDER_REPLICATE).astype(f32);return (a*(1-k)+b*k)/255
def dk(t,keys,path,z=1.02,sh=1.,cy=400,push=0.):
    "a whole drift: keys = (time, frame of the clip); fast in, slow where it slides, fast out"
    f=float(np.interp(t,[k[0] for k in keys],[k[1] for k in keys]));q=int(round(f*8));i,k=q//8,q%8
    if i>=keys[-1][1]:i,k=keys[-1][1],0
    cx=float(np.interp(f,[p[0] for p in path],[p[1] for p in path]));z=z+.018*bt(t,7.)+push*(t-keys[0][0]);s=1.35*z;g=W/2/s;v=min(max(cy,H/2/s),800-H/2/s);return lay_full(tween(i,k),s,min(max(cx,g),1920-g),v,hand(t,sh))
# ---------------------------------------------------------------- the drifts
def g1(t):
    F=dk(t,((1.9,264),(2.7,284),(3.6,304),(4.25,319)),((264,900),(279,825),(290,800),(300,960),(311,1120)));nline(F,[('*',2.30),('*',2.55),('*',2.85)],960,930,620,t,3.20);nline(F,[('*',3.24),('*',3.60),('*',3.86),('*',4.10)],960,930,900,t,5.);return F
def g2(t):
    F=dk(t,((7.9,1387),(9.2,1411)),((1385,935),(1392,900),(1410,880)));shade_top(F,.5);nline(F,[('*',7.80),('*',8.08),('*',8.32)],400,170,560,t,8.95);write(F,'*',1480,300,560,t,8.54,9.3,col=RED,side=WHT*.95,depth=15);return F
CP=((2889,760),(2904,790),(2912,860),(2924,960),(2976,1000),(2990,1020),(3004,1040),(3019,1060))
def g3(t):
    F=dk(t,((8.8,2891),(9.9,2922),(10.9,2958),(11.35,2976),(13.45,3018)),CP);smoke(F,(1560,820),t,11.1,13.4,vx=330,vy=-130,rate=20,size=440,life=.9,op=.45);shade_top(F,.45*(1-ss(10.6,10.9,t)))
    write(F,'*',430,190,560,t,8.92,10.7,col=WHT,side=BLK,depth=13);nline(F,[('*',9.22)],850,220,95,t,10.7);red(F,'*',1390,190,840,t,9.52,10.7,side=WHT*.9,depth=15)
    for t0,x,y,a,d in((11.38,360,150,-.05,-700),(12.02,960,165,.03,700),(12.50,1560,150,-.03,700)):drift(F,x,y,520,t,t0,12.80,a,fr=d)
    write(F,'*',430,190,560,t,12.86,99,col=BLK,side=WHT,depth=13);return F
AP=((1856,740),(1942,740),(1951,790),(1967,770),(1983,960),(1998,980))
def g4(t):
    F=dk(t,((13.05,1862),(14.2,1906),(15.0,1938),(16.3,1972),(17.15,1998)),AP);shade_top(F,.5);write(F,'*',430,190,560,t,12.86,14.6,col=WHT,side=BLK,depth=13);nline(F,[('*',13.08)],850,220,95,t,14.6);red(F,'*',1390,190,840,t,13.30,14.6,side=WHT*.9,depth=14)
    for t0,x,y,a,d in((15.10,360,150,-.05,-700),(15.78,960,165,.03,700),(16.26,1560,150,-.03,700)):drift(F,x,y,520,t,t0,99,a,fr=d,side=WHT*.9)
    return F
def g5(t):return dk(t,((20.1,409),(21.55,424),(22.05,433),(22.5,452)),((409,1050),(416,1125),(422,1110),(430,1000),(456,960)))
def g6(t):return dk(t,((27.9,6519),(29.45,6544)),((6519,900),(6530,760),(6544,711)))
def g7(t):
    F=dk(t,((40.0,1826),(41.35,1853)),((1826,1250),(1836,1190),(1842,1000),(1853,960)));shade_top(F,.6);nline(F,[(a,q+D3) for a,q in(('*',1.52),('*',1.72),('*',2.30),('*',2.55),('*',2.85))],620,130,980,t,41.2);return F
def g8(t):
    F=dk(t,((41.0,5543),(42.7,5590)),((5542,960),(5580,1080)));F*=.85;nline(F,[(a,q+D3) for a,q in(('*',3.24),('*',3.60),('*',3.86),('*',4.10))],960,860,820,t,42.6);red(F,'*',960,520,1250,t,42.18,42.7,side=WHT*.95,depth=17);jp(F,'*',1690,190,330,t,42.24,42.7,WHT,BLK);return F
def g9(t):
    F=dk(t,((47.8,4916),(48.4,4936),(49.6,4957),(50.75,4977)),((4914,711),(4933,711),(4945,880),(4951,800),(4957,711),(4963,745),(4970,1045),(4983,1209)));shade_top(F,.5)
    for t0,x,y,a,d in((49.18,360,150,-.05,-700),(49.82,960,165,.03,700),(50.12,1560,150,-.03,700)):drift(F,x,y,520,t,t0,99,a,fr=d,side=WHT*.9)
    return F
def g10(t):
    F=dk(t,((50.3,2622),(51.2,2648),(52.2,2676)),((2618,980),(2636,1040),(2651,1020),(2664,1110),(2677,1150)));shade_top(F,.6);write(F,'*',430,190,560,t,50.66,99,col=WHT,side=BLK,depth=13);nline(F,[('*',50.88)],850,220,95,t,99);red(F,'*',1390,190,840,t,51.10,99,side=WHT*.9,depth=14);return F
# ---------------------------------------------------------------- the new photographs
def p1(t):
    F,_=pho('civ',t,30.1,1.02,.05,.5,.37,sh=.3);shade_bot(F,.75,400);nline(F,[('*',29.10),('*',29.25),('*',29.37),('*',29.57),('*',29.80)],960,930,980,t,99);return F
def p2(t):
    "three on one stage, one for each letter"
    F=full(BLK);w=W//3
    for j,(k,cx,cy,T0,l) in enumerate((('s2c',.5,.38,31.00,'*'),('pnk',.50,.36,31.18,'*'),('r32',.60,.45,31.36,'*'))):
        e=1-eo(T0-.12,T0+.12,t)
        if e>=1:continue
        x=pic(k);h,ww=x.shape[:2];z=max(w/ww,H/h)*(1.04+.05*(t-30.8)+.02*bt(t));u=min(max(cx*ww,w/2/z),ww-w/2/z);v=min(max(cy*h,H/2/z),h-H/2/z);I=cv2.warpAffine(x,f32([[z,0,w/2-u*z],[0,z,H/2-v*z]]),(w,H),flags=cv2.INTER_LINEAR if z>.8 else cv2.INTER_AREA);o=int(e*H)*(1 if j%2 else -1);a,b=max(0,o),min(H,H+o);F[a:b,j*w+(3 if j else 0):(j+1)*w-(3 if j<2 else 0)]=I[a-o:b-o,(3 if j else 0):w-(3 if j<2 else 0)]
    shade_bot(F,.93,560)
    for j,(l,T0) in enumerate((('*',31.02),('*',31.20),('*',31.38))):write(F,l,w*(j+.5),860,(250,105,215)[j],t,T0,99,col=RED,side=WHT*.95,depth=14)
    return F
def p3(t):
    F,_=pho('s2a',t,44.8,1.02,.05,.5,.52,sh=.3);shade_top(F,.6);nline(F,[(a,q+D3) for a,q in(('*',7.12),('*',7.38),('*',7.55))],430,140,640,t,46.);return F
def p4(t):
    F,_=pho('s2b',t,37.25,1.04,.10,.5,.34,sh=.4);shade_bot(F,.6,420);me(F,'*',t,37.36,1230,880,860,WHT,BLK);return F
def p5(t):
    F,_=pho('dr',t,36.3,1.02,.10,.547,.47,sh=1.6);l=F.mean(2,keepdims=True);F=l*A([.16,.10,1.15],f32)+np.clip(l-.55,0,1)*1.2;me(F,'*',t,36.40,960,880,1000,WHT,BLK);return F
v20,v22=p5,p4
def go(t):return s13(t-D2)
_s=open('td/movie.py').read();_s=_s[_s.index('def s6(t):'):];_s=_s[:_s.index('return F')+8].replace('def s6','def s6b').replace('y=600+','y=672+').replace('shad(F,x,892','shad(F,x,948').replace('(x+650,850)','(x+620,908)').replace('(x+60,870)','(x+60,925)').replace('.90*(1+','.86*(1+').replace('sun(F,1010,660','sun(F,1010,700');exec(_s)
def evo2(t):return s6b(t-D3)
S=[(0,s1,None,0,0),(2,a1,'spin',.14,.18),(3,s1,'spin-',.15,.18),(4.9,g1,'nest1',.32,.30),(8.7,s2,'zoom',.16,.20),(9.8,lambda t:s2x(t) if t<5.16 else s3(t),None,0,0),(14.8,lambda t:s3(t) if t<7.0 else s5(t),None,0,0),(17,g2,'spin',.16,.22),(19,g3,'zoom',.16,.20),(28,g4,'smk',.34,.30),(35.9,v1,'fld',.35,.35),
 (40,v2,'nest2',.36,.34),(43,g5,'spin-',.16,.22),(47.2,v6,'zoom',.15,.19),(49,v7,'whip',.15,.2),(51,v8,'spin',.15,.2),(52,v9,'whip-',.16,.2),(54,v10,'sun',.22,.10),(55.6,v11,'whipv-',.15,.18),(58,v12,'spin',.15,.22),(59.5,g6,'whip',.16,.2),(62,v14,'smk',.22,.22),(64,p1,'whip',.16,.2),(65.5,p2,'whipv',.13,.13),(67,v16,'fld2',.24,.24),(71,v17,'whipv',.16,.22),
 (76,v19,'whip-',.16,.18),(77,v20,'zoom',.12,.15),(78,v21,'spin-',.13,.16),(79,v22,'zoom',.12,.15),(80,v23,'whip',.12,.12),(81.2,v24,None,0,0),(84,c1,None,0,0),(85.55,g7,'nest3',.32,.30),(87.2,g8,'zoom',.15,.18),(90.2,c3,'sun',.13,.22),(92.9,c4,'whip',.17,.2),(95.4,p3,'spin',.14,.2),(96.9,go,'whip',.15,.2),(98.6,evo2,'whip',.15,.2),
 (101.6,g9,'zoom',.16,.20),(106.8,g10,'smk',.24,.24),(110,c10,'spin-',.15,.2),(111.75,c9,'whipv',.13,.16),(114.8,c11,None,0,0)]
_f=open('td2/movie.py').read();_f=_f[_f.rindex('\ndef film(t):'):_f.rindex("\nif __name__=='__main__'")]
_f=_f.replace("        if q[:4]=='carw'","        if q=='smk':return smk(*p)\n        if q[:4]=='carw'").replace('(1.98,2.64,8)','(1.98,2.62,8)')
def smk(fa,fb,t,a,b):
    "the smoke of the tyres rolls over the picture; when it opens, it is the next drift"
    u=cl((t-a)/(b-a));A_,B=fa(t),fb(t);look()
    def wind(seed,s,l):
        n=fbm(H//2,W,seed,s);n=cv2.resize(cv2.blur(n,(l,3)),(W*2,H),interpolation=cv2.INTER_CUBIC);return (n-n.min())/(n.max()-n.min())
    n=once('smk',lambda:wind(77,300,61));m=once('smk2',lambda:wind(78,90,31));o=int(1100*u);o2=int(1700*u);n_=.66*n[:,o:o+W]+.34*m[:,o2//2:o2//2+W];e=n_*.62+np.clip(gx_/W,0,1)*.38
    sm3=lambda q:q*q*(3-2*q);k=sm3(np.clip((u*2.5-e*1.1)*2.1,0,1));k2=sm3(np.clip(((u-.30)*2.5-e*1.1)*2.1,0,1));g=np.clip(k*(1-k2)*1.25,0,1)[...,None]*.94;sm=(.50+.50*n_)[...,None]*A([1.,.99,.985],f32);F=A_*(1-k2[...,None])+B*k2[...,None];return F*(1-g)+sm*g
exec(_f)
if __name__=='__main__':
    if _a[1]=='s':
        for a in map(float,_a[2:]):cv2.imwrite(f'td3/st/{a:05.2f}.jpg',frame(int(round(a*FPS))),[1,92])
    else:
        a,b=int(_a[2]),min(N,int(_a[3]));p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -crf 13 -pix_fmt yuv420p td3/r/x{a:04d}.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(a,b):p.stdin.write(frame(n).tobytes())
        p.stdin.close();p.wait();os.rename(f'td3/r/x{a:04d}.mp4',f'td3/r/r{a:04d}.mp4')
