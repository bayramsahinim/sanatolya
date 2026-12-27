# v9: goes on from ../v8/movie.py (sung words are masked)
# ================================================================ v9: other people, no jumping car, the machine wakes up at the first words of the rap
_ga=dict(__name__='gr');exec(open('td9/gr.py').read(),_ga);_K=_ga['K'];_K.update(nos=((-6,40,.48,.66,.18,.34),lambda X,Y:X>-1),gau=((-22,24,.40,.60,.10,.22),lambda X,Y:X>-1),wh=((-22,20,.50,.66,.14,.28),lambda X,Y:X>-1),evd=((-24,22,.36,.52,.10,.22),lambda X,Y:X>-1),ped=(None,None))
pic8_=pic;fgp8_=fgp
@lru_cache(None)
def pic(k):
    f=f'td9/p/{k}.npy';return np.load(f).astype(f32) if os.path.exists(f) else pic8_(k)
@lru_cache(None)
def fgp(k):
    m=f'td9/ph/{k}_m.png'
    if not os.path.exists(m):return fgp8_(k)
    x=pic(k);h,w=x.shape[:2];m=cv2.resize(cv2.imread(m,0),(w,h)).astype(f32)/255;m=np.clip((m-.12)/.72,0,1);return np.dstack([x,m]),float(np.average(np.arange(w),weights=m.sum(0)+1e-6))
@lru_cache(4)
def gifp(i):return _ga['grade'](cv2.imread(f'td9/ph/g{i:03d}.png'),'gif',1,99.5)
@lru_cache(12)
def cg(i,n):
    if n=='gau':y=np.asarray(nif(i),f32);return y/255 if y.max()>2 else y
    _ga['IDX']=i
    x=cv2.imread(f'td3/hi/{i:05d}.jpg');x=cv2.resize(x,(1920,800),interpolation=cv2.INTER_AREA);y=_ga['grade'](x,n,*{'evd':(1,99.6,1.25),'wh':(1,99.4,1.1),'ped':(8,99.7,.8),'nos':(2,97.0,.8),'gau':(6,99.8,.9)}[n])
    if n=='ped':l=y.mean(2,keepdims=True);y=l*A([.10,.05,1.05],f32)+np.clip(l-.55,0,1)*1.6
    return np.clip(y,0,1).astype(f32)
def title(F,t):shade_top(F,.75,520);gl(F,'***',262,185,440,t,.02,99,-420,a=-.04,col=RED,side=WHT*.95);gl(F,'***',1430,185,560,t,.45,99,520,a=.04,col=RED,side=WHT*.95)
def d0(t):
    i=17+min(9,int(t*20)) if t<.45 else 4+min(8,int((t-.45)*20));z=1.0+.05*t if t<.45 else 1.10+.05*(t-.45);x=gifp(i);F=lay_full(x,W/1080*z*1.012,540,455,hand(t,.5));title(F,t);shade_bot(F,.6,300);return F
def d2(t):
    "the red that filled the street draws in to a sun behind the newcomer"
    R=mix(1500,455,eo(5.58,6.02,t))*(1+.03*gp(t));z=1.0+.10*eo(6.60,6.74,t)
    F=pf('uni',t,5.5,1.03*z,.02,.50,.262,sh=.4,txt=lambda F:sun(F,960,430,R),par=.012);shade_bot(F,.6,300);g=np.clip(np.abs(gx_-960)/960-.38,0,1)[...,None];F*=1-.75*g
    red(F,'***',300,330,430,t,5.68,99,side=WHT*.95,depth=14);nline(F,[('***',5.95)],305,520,130,t,99);nline(F,[('***',6.12),('***',6.40)],1625,235,320,t,99);write(F,'***',1625,390,440,t,6.60,99,col=WHT,side=RED,depth=14);nline(F,[('***',6.88)],1630,560,130,t,99);return F
def d4(t):F=sj('four',t,((7.0,1.03,.5,.38),(7.56,1.55,.80,.36)),sh=.6);shade_bot(F,.75,380);return F
def d7(t):
    f=rt(t,11.2,13.0,2312,2346);i=int(f);u=f-i;x=cg(i,'evd');y=cg(min(2347,i+1),'evd');cx=max(720,float(np.interp(f,(2313,2333,2348),(500,570,650))));F=lay_full(x if u<.5 else y,1.37,cx,400,hand(t,.6));shade_top(F,.6);dr3(F,t,(11.38,12.05,12.50));return F
# four things that must be done before the car goes, each on its stroke
PN=((17.02,'ped',239,254,820,330,1.55),(17.47,'nos',1138,1142,1005,370,.74),(17.70,'wh',2353,2391,960,400,1.40),(17.95,'gau',1240,1261,570,345,1.38))
def pan(j,t):
    h,n,a,b,u,v,s=PN[j];q=t-h;f=min(b,a+int(max(0,q)*(30 if n!='nos' else 7)))
    if n=='gau':f=min(1261,1240+int(max(0,q)*22))
    e=eo(18.17,18.31,t) if j==3 else 0;s=s*(1+.05*max(0,q)+.06*gp(t))+e*.10+.12*eo(18.42,18.52,t)*(j==3);x=mix((330,745,1175,1650)[j],700,e);x0=cg(f,n);o=hand(t,.5)
    if n=='nos':return cv2.warpAffine(x0,f32([[0,s,x+30+o[0]-s*v],[-s,0,540+o[1]+s*u]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return cv2.warpAffine(x0,f32([[s,0,x+o[0]-s*u],[0,s,540+o[1]-s*v]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def hub(t):
    e=eo(18.17,18.31,t);q=t-17.95;s=1.38*(1+.05*max(0,q)+.06*gp(t))+e*.10+.12*eo(18.42,18.52,t);o=hand(t,.5);return 700+o[0]+s*(HB[0]-570),540+o[1]+s*(HB[1]-345)
HB=(453,432)
def d10_(t,fa=None):
    F=np.asarray(fa(t),f32).copy() if fa is not None and t<18.0 else full(BLK);look();X=gx_+.24*(gy_-540);E=(-300,500,960,1420,2300);w=eo(18.17,18.31,t)
    for j,p in enumerate(PN):
        e=1-ei(p[0]-.13,p[0],t)
        if e>=1:continue
        if j<3 and w>=1:continue
        I=pan(j,t);d=int((1,-1,1,-1)[j]*e*1150)
        if d:I=cv2.blur(np.roll(I,-d,0),(1,41))
        l=mix(E[j],-400,w) if j==3 else E[j];m=np.clip((X-l)/2+.5,0,1)*np.clip((E[j+1]-X)/2+.5,0,1)
        if d>0:m=m*(gy_<H-d)
        elif d<0:m=m*(gy_>-d)
        k=np.clip(3.2-np.abs(X-l),0,1)*(w<1)*(m>0 if d else 1);q=t-p[0];F=F*(1-m[...,None])+I*m[...,None]*(1+.9*math.exp(-q*16)*(q>=0));F=F*(1-k[...,None])+k[...,None]*WHT
    shade_bot(F,.75,420);return F
def d10(t):return d10_(t)
def panels(fa,fb,t,a,b):return d10_(t,fa)
panels.port=6
def d11(t):F=dq(t,rt(t,18.6,20.45,909,966),((908,960),(966,960)),((0,1.02,0,420),(19.59,1.10,0,435)));shade_bot(F,.8,460);return F
def d12(t):F=sj('talk',t,((20.2,1.03,.5,.27),(20.78,1.30,.36,.21),(21.16,1.06,.5,.27)),sh=.5);shade_bot(F,.85,470);return F
def d13(t):F=dq(t,rt(t,21.3,22.8,1387,1410),((1385,935),(1392,900),(1410,880)));shade_bot(F,.8,460);return F
def d14(t):F=sj('nel',t,((22.5,1.03,.5,.40),(23.37,1.20,.47,.36)),sh=.5,dr=.07);shade_bot(F,.85,430);return F
def burst(fa,fb,t,a,b):
    "the sun behind the car grows until it is all there is; on the stroke the party stands in it"
    h=26.46
    if t<h-.01:F=fa(t);look();m=disc(960,560,mix(380,1300,ei(a,h-.02,t)),3)[...,None];return F*(1-m)+m*RED
    k=math.exp(-(t-h)*13);F=fb(t);return F*(1-.8*k)+.8*k*RED
burst.port=4
def d15(t):
    F=sj('crew',t,((26.3,1.03,.5,.345),(26.72,1.22,.46,.27)),sh=.8);shade_bot(F,.85,470);write(F,'***',560,900,460,t,26.48,99,col=WHT,side=RED,depth=15);write(F,'***',1290,900,660,t,26.72,99,col=RED,side=WHT*.95,depth=15);return F
def d16(t):F=sj('duo',t,((27.0,1.03,.5,.42),(27.65,1.38,.80,.42),(27.98,1.06,.5,.42)),sh=.6);shade_bot(F,.85,430);return F
def d18(t):
    e=ss(33.5,34.7,t);F=pf('akh',t,33.4,mix(1.30,1.03,e)+.03*max(0,t-34.7)+.04*eo(35.42,35.55,t),0,.5,mix(.77,.725,e),txt=lambda F:(notes(F,t,33.6,0,15,True),notes(F,t,34.0,40,47,False),notes(F,t,34.6,20,35,True)),par=.01);notes(F,t,34.3,50,56,False);shade_bot(F,.7,380);nline(F,[('***',33.98),('***',34.25),('***',34.37)],370,920,560,t,34.66);nline(F,[('***',34.74),('***',34.97)],400,930,680,t,99);red(F,'***',1250,890,920,t,34.50,99,side=WHT,depth=17);return F
def c22(t):
    k=gp(t,8.) if t>43.7 else 0;F=b13(t);x=k*9*math.sin(t*70);return cv2.warpAffine(np.asarray(F,f32),f32([[1.012,0,x-11],[0,1.012,k*6*math.sin(t*61)-6]]),(W,H),borderMode=cv2.BORDER_REFLECT)
def d23(t):
    F=sj('conf',t,((45.2,1.03,.5,.45),(45.65,1.16,.47,.36),(46.0,1.05,.5,.45),(46.14,1.46,.475,.30)),sh=.6);shade_bot(F,.85,470);nline(F,[('***',45.30),('***',45.72),('***',45.90)],420,925,600,t,46.84);write(F,'***',1280,900,960,t,46.14,46.84,col=RED,side=WHT*.95,depth=15);return F
def half(j,t):
    "the two who race each other, eye to eye"
    F=full(BLK if j==0 else RED*.92);X=wx();Y=wy();d=1 if j==0 else -1
    for i in range(16):
        r=np.random.default_rng(i+40*j);yy=r.uniform(20,1060);L=r.uniform(200,800);x=(r.uniform(0,3400)-d*3600*r.uniform(.7,1.3)*(t-46))%3600-800;m=np.exp(-((Y-yy)/r.uniform(2,6))**2)*np.clip((X-x)/L if d<0 else (x+L-X)/L,0,1)*(X>x)*(X<x+L)*r.uniform(.2,.6);F=F*(1-m[...,None])+m[...,None]*((RED if i%2 else WHT) if j==0 else (BLK if i%2 else WHT))
    n,T0,u,v,x,y,s0=(('***',47.16,.46,.37,440,430,1.04),('***',47.74,.47,.46,1500,440,1.07))[j]
    if t<T0-.02:return F
    P=pic(n);h,w=P.shape[:2];s=s0*W/w*.893*(1+.035*max(0,t-T0)+.03*gp(t,9.));x+=(-1 if j==0 else 1)*1300*(1-eo(T0,T0+.24,t));M=f32([[s,0,x-s*u*w],[0,s,y-s*v*h]]);I=cv2.warpAffine(P,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);k=((X>x-s*u*w) if j else (X<x-s*u*w+s*w))[...,None];F=np.where(k,I,F).astype(f32);shade_bot(F,.8,430)
    if j==0:jp(F,'***',400,900,560,t,47.20,99,RED,WHT*.95)
    else:jp(F,'***',1440,900,560,t,48.12,99,WHT,RED)
    return F
def c6(t):F=dq(t,rt(t,9.2,11.5,2626,2673),((2618,980),(2636,1040),(2651,1020),(2664,1110),(2673,1140)),((0,1.0+.02*max(0,t-9.2),0,400),));shade_top(F,.6);fu(F,t,8.92,9.22,9.52,170);return F
def c8(t):F=dq(t,rt(t,12.7,15.2,1863,1918),((1856,740),(1942,740)),((0,1.0+.02*max(0,t-12.7),-40,400),));shade_top(F,.5);fu(F,t,12.86,13.08,13.30);return F
def c9(t):F=dq(t,rt(t,15.0,17.6,1919,1967),((1919,740),(1942,740),(1951,790),(1967,770)),((0,1.04+.03*max(0,t-15.0),-40,410),),.8);shade_top(F,.55);dr3(F,t,(15.10,15.70,16.26));return F
RP={5.56:(d2,rise,.38,.0),7.08:(d4,'whip-',.14,.06),11.34:(d7,'whip',.14,.06),17.02:(d10,panels,.14,.95),18.89:(d11,into(hub,60,60,20),.40,.04),21.96:None,20.78:(d12,'whip-',.12,.06),22.60:(d14,'carw:rx',.28,.28),26.45:(d15,burst,.30,.40),28.33:(c16,'whip',.14,.06),34.03:(d18,through(gemp,74,74,13,GEM),.62,.03),45.33:(d23,'whip',.16,.06)}
S8=S;S=[(0,d0,None,0,0),(T(.93),c0,'whip',.10,.05)]
for s in S8[1:]:
    q=next((v for v in RP if abs(s[0]-T(v))<1e-6),None)
    if q is None:S.append({c7:s}.get(s[1],s))
    elif RP[q]:S.append(((T(20.30) if q==20.78 else T(17.9) if q==17.02 else s[0]),)+RP[q])
S=[(T(17.02),d10,panels,.14,.95) if s[1] is d10 else s for s in S]+[(T(21.50),d13,'whipv',.12,.06),(T(27.16),d16,'zoom',.12,.06)];S.sort(key=lambda s:s[0])
BL=[(n*BE-a,n*BE+b,(lambda q:8 if q==1 else q)(getattr(k,'port',5))) for n,f,k,a,b in S if callable(k)]+[(.0,.12,3),(5.54,6.0,5),(18.17,18.35,5),(26.45,27.0,2),(35.9,37.6,2),(38.6,39.8,10),(46.9,48.3,3),(54.0,55.3,3),(56.09,56.69,6),(57.57,59.1,7)]

OL=tuple(o for o in OL if o is not OL[-1])+((lambda F,t:nline(F,[('***',46.88),('***',47.04)],420,970,300,t,47.20)),)
exec(_f.replace('b=1+.008*bt(t,9.)','b=1.'))
film0=film
CAR=((2.2,5.6),(9.2,17.0),(18.6,20.3),(21.4,22.6),(41.4,45.3),(51.0,56.2))
def film(t):
    F=np.asarray(film0(t),f32);look()
    if t<56.2:
        k=gp(t,10.);i=int(np.searchsorted(HA,t+1e-6))-1;c=any(a<=t<b for a,b in CAR);z=1+(.016 if c else .034)*k
        if k>.03 and i>=0:
            a=0 if c else (1,-1)[i%2]*.006*k*(HW[i]>.8);z+=abs(a)*.6;c,n=math.cos(a)*z,math.sin(a)*z;F=cv2.warpAffine(F,f32([[c,-n,960-c*960+n*540],[n,c,540-n*960-c*540]]),(W,H),borderMode=cv2.BORDER_REPLICATE)*(1+.07*k)
        else:F=F.copy()
    for p,t1,y,z,*x in JL:
        if p[0][1]-.1<t<t1+.2:jl(F,p,x[0] if x else 960,y,z,t,t1)
    for o in OL:o(F,t)
    return F

if __name__=='__main__':
    if _a[1]=='s':
        for a in map(float,_a[2:]):cv2.imwrite(f'td9/st/{a:06.3f}.jpg',frame(int(round(a*FPS))),[1,92])
    else:
        a,b=int(_a[2]),min(N,int(_a[3]));p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -crf 13 -pix_fmt yuv420p td9/r/x{a:04d}.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(a,b):p.stdin.write(frame(n).tobytes())
        p.stdin.close();p.wait();os.rename(f'td9/r/x{a:04d}.mp4',f'td9/r/r{a:04d}.mp4')
