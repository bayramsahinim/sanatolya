"the colour of the real paint is turned to red; dark stays dark, chrome stays chrome. The tarmac is dark, the sand is light"
import cv2,sys,numpy as np
f32=np.float32;G=lambda x,s:cv2.GaussianBlur(x,(0,0),s);ST=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
SH=dict(A=(1826,2001),F=(2612,2678),C=(2889,3020),D=(4914,4984),R=(1385,1412),T=(5542,5606),G=(262,320),K=(6517,6546),N=(908,970))
def mat(i,h,w,k):
    c=cv2.imread(f'td3/car/{i:05d}.png',0)
    if c is None:
        if k in'NRT':return np.ones((h,w),f32)
        return np.zeros((h,w),f32)
    if k=='C' and 2937<=i<=2972:c=np.full_like(c,255)
    c=cv2.resize(c,(w,h),interpolation=2).astype(f32)/255;return c
def paint(x,i,k,wh):
    h,w=x.shape[:2];q=x.astype(f32)/255;b,g,r=q[...,0],q[...,1],q[...,2];c=mat(i,h,w,k);cs=np.clip(G(cv2.dilate(c,np.ones((13,13))),4.)*1.7-.25,0,1)
    day=k in'FC';l=q@f32([.12,.45,.43]) 
    if day:l=np.clip(q@f32([-.42,.42,1.0]),0,1.2)
    y=np.clip((l-.03)/wh,0,1.05)
    if day:
        road=(1-cs)*ST(-.10,.02,G(b,3)-G(r,3)+.02);gm=1.45 if k=='F' or i>=2972 else 1.12;y0=.80*y**gm;y=y0*(1-road)+road*((.62 if k=='F' else .54)*y**(1.35 if k=='F' or i>=2972 else 1.05)+(.0 if k=='F' or i>=2972 else .05))
    elif k=='G':y=np.clip(1.05*y**.76,0,1);y=.25*y+.75*y*y*(3-2*y)+.035
    else:y=.92*(.45*y**.86+.55*y*y*(3-2*np.minimum(y,1)))
    # local contrast: the grain of the road
    y=np.clip(y+.55*(y-G(y,9))*(1-.6*cs),0,1.08);out=y[...,None]*f32([1,.985,.985])
    s=cv2.bilateralFilter(q,11,.10,9);hs=cv2.cvtColor(G(s,1.5),cv2.COLOR_BGR2HSV);H,S,V=hs[...,0],hs[...,1],hs[...,2];H=((H+180)%360)-180
    lo,hi,s0,s1,v0,v1=dict(A=(-16,58,.34,.62,.07,.20),F=(-22,54,.36,.60,.08,.18),C=(-26,50,.20,.44,.05,.13),D=(-22,24,.24,.46,.05,.14),R=(-20,60,.40,.60,.06,.16),T=(-14,56,.50,.70,.12,.28),G=(-14,8,.5,.7,.1,.3),K=(-16,54,.44,.66,.10,.22),N=(-22,54,.38,.60,.045,.12))[k]
    if k=='C' and i>=2972:s0,s1=.34,.56
    m=ST(lo-8,lo+4,H)*(1-ST(hi-6,hi+8,H))*ST(s0,s1,S)*ST(v0,v1,V)
    if k in'CD':  # paint in the shade and behind thin smoke: pale, but only true red and only on the car
        core=np.clip(G(c,3.)*2-.9,0,1);pl=ST(-34,-20,H)*(1-ST(13,24,H))*ST(.10 if k=='C' else .13,.22,S)*ST(.03,.08,V)*core;m=np.maximum(m,pl)
    if k=='A':
        X=np.arange(w,dtype=f32)[None]/w*480;Y=np.arange(h,dtype=f32)[:,None]/h*200
        if i<1854:
            u=float(np.interp(i,(1826,1831,1836,1841,1846),(215,200,152,92,-20)));m=m*np.clip((X-u+3)/6,0,1)*(1 if i<1838 else np.clip((Y-float(np.interp(i,(1838,1842,1848),(20,52,60))))/6,0,1) if i>=1846 else 1)
        else:
            u=float(np.interp(i,(1856,1861,1866,1871,1876,1881,1886,1891,1896,1901,1906,1911,1916,1921,1926,1931,1936,1941,1946,1951,1961,1972),(188,208,228,240,243,225,212,203,190,178,175,172,180,198,230,262,297,325,335,350,345,336)));m=m*(1-np.clip((X-u+3)/6,0,1))
    e=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
    m=cv2.morphologyEx(cv2.morphologyEx(m,cv2.MORPH_OPEN,e(9)),cv2.MORPH_CLOSE,e(11))
    if k in 'AFCRDKN':m=m*np.clip(cs if k!='R' else np.maximum(cs,0),0,1)
    lum=q.max(2);n=5;bl=lambda z:cv2.blur(z,(2*n+1,2*n+1));mI,mp=bl(lum),bl(m);a=(bl(lum*m)-mI*mp)/(bl(lum*lum)-mI*mI+.001);m=np.clip((bl(a)*lum+bl(mp-a*mI))*1.12-.06,0,1)[...,None]
    v=np.clip(lum/wh,0,1.25);v=np.clip(v+.35*(v-G(v,9)),0,1.3)[...,None];v=v**(.85 if not day else .80);red=f32([.075,.04,.93])*np.minimum(v*1.06,1.06)+np.clip(v-.98,0,1)*f32([1.6,1.5,.6])
    out=out*(1-m)+red*m
    if k=='F':out=lines(out,i,cs)
    return np.clip(out,0,1)
import json,os
def edges(i):
    "where the tarmac ends, above and below, from its colour"
    x=cv2.resize(cv2.imread(f'td3/src/{i:05d}.png'),(480,200),interpolation=3).astype(f32)/255;d=G(x[...,0]-x[...,2],2.);v=G(x.mean(2),2.);c=cv2.resize(cv2.imread(f'td3/car/{i:05d}.png',0),(480,200));c=cv2.dilate(c,np.ones((9,9)))>60;m=((d>-.045)&(v>.22)&~c).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,9)));U=[];D=[]
    for X in range(4,476,4):
        col=np.where(m[70:,X])[0]+70
        if len(col)<6 or c[70:,X].any() and False:continue
        run=np.split(col,np.where(np.diff(col)>3)[0]+1);z=max(run,key=len)
        if len(z)<8:continue
        U.append((X,z[0]));D.append((X,z[-1]))
    return U,D
def fit(P,it=60):
    if len(P)<12:return None
    P=np.array(P,float);g=np.random.default_rng(1);best=(0,None)
    for _ in range(it*4):
        s=P[g.choice(len(P),3,False)]
        if np.ptp(s[:,0])<120:continue
        p=np.polyfit(s[:,0]/480,s[:,1],2);k=abs(np.polyval(p,P[:,0]/480)-P[:,1])<3.
        if k.sum()>best[0]:best=(k.sum(),k)
    if best[1] is None or best[0]<.35*len(P):return None
    return np.polyfit(P[best[1],0]/480,P[best[1],1],2)
_L=None
def lines(F,i,cs):
    "white lines along both edges of the road, as broad as the road is near, behind the cars"
    global _L
    if _L is None:_L=json.load(open('td8/lines.json')) if os.path.exists('td8/lines.json') else {}
    if str(i) not in _L:return F
    h,w=F.shape[:2];M=np.zeros((h,w),np.uint8);X=np.arange(0,481,6)
    for p,side in list(zip(_L[str(i)],(1,-1)))[1:]:
        if p is None:continue
        y=np.polyval(p,X/480)+side*(5.0 if side>0 else 6.5);a=[(int(x*w/480*8),int(v*h/200*8)) for x,v in zip(X,y)]
        for q,z in zip(a,a[1:]):cv2.line(M,q,z,255,int(round((5 if side>0 else 9)*w/1920)),cv2.LINE_AA,3)
    m=G(M.astype(f32)/255,.9)*(1-cs);g=np.random.default_rng(3).random((h//6,w//40)).astype(f32);m=m*np.clip(.62+.5*cv2.resize(g,(w,h),interpolation=2),0,1);return F*(1-.8*m[...,None])+.8*m[...,None]*.93
def lvl(k):
    a,b=SH[k];W=[]
    for i in range(a,b,3):
        z=cv2.imread(f'td3/src/{i:05d}.png')[::4,::4].astype(f32)/255;W.append(np.percentile(z@f32([.12,.45,.43]),99.3))
    return float(np.clip(np.median(W),.34,.95))
if __name__=='__main__':
    cv2.setNumThreads(1)
    if sys.argv[1]=='t':
        R=[]
        for i in map(int,sys.argv[3:]):
            k=next(k for k,(a,b) in SH.items() if a<=i<b);y=paint(cv2.imread(f'td3/hi/{i:05d}.jpg'),i,k,lvl(k));x=np.uint8(255*cv2.resize(y,(960,400),interpolation=3));cv2.putText(x,str(i),(8,26),0,.9,(0,220,0),2);R.append(x)
        while len(R)%2:R.append(R[0]*0)
        cv2.imwrite(f'td8/f/{sys.argv[2]}.jpg',np.vstack([np.hstack(R[j:j+2]) for j in range(0,len(R),2)]),[1,92])
    elif sys.argv[1]=='e':
        a,b=SH['F'];R={i:[fit(P) for P in edges(i)] for i in range(a,b)};O={}
        for i in R:
            o=[]
            for q in(0,1):
                Z=[R[j][q] for j in range(max(a,i-4),min(b,i+5)) if R[j][q] is not None];Y=np.array([np.polyval(z,np.array([.1,.5,.9])) for z in Z]);o.append(None if len(Z)<4 else np.polyfit([.1,.5,.9],np.median(Y,0),2).tolist())
            O[i]=o
        json.dump(O,open('td8/lines.json','w'));print({i:[None if p is None else np.round(np.polyval(p,[0,.5,1])).tolist() for p in O[i]] for i in list(O)[::6]})
    else:
        j,n=int(sys.argv[2]),int(sys.argv[3])
        for k in sys.argv[1]:
            wh=lvl(k)
            for i in range(*SH[k]):
                if i%n==j:cv2.imwrite(f'td8/g/{i:05d}.jpg',np.uint8(255*cv2.resize(paint(cv2.imread(f'td3/hi/{i:05d}.jpg'),i,k,wh),(1920,800),interpolation=cv2.INTER_AREA)),[1,95])
