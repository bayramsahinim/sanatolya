# ================================================================ v11: sharp film (1080p) in place of the small clip; paint keeps its own light
import glob as _gl
NFR={}
for _x in sorted(_gl.glob('td11/g/*.png')):_n=os.path.basename(_x)[:-7];NFR[_n]=NFR.get(_n,0)+1
@lru_cache(8)
def ng(n,i):return cv2.imread(f'td11/g/{n}{i:03d}.png').astype(f32)/255
def flw(a,b):
    h,w=a.shape[:2];q=[cv2.cvtColor(np.uint8(cv2.resize(z,(w//2,h//2),interpolation=3)**.6*255),cv2.COLOR_BGR2GRAY) for z in(a,b)];D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);return [cv2.GaussianBlur(D.calc(q[i],q[1-i],None),(0,0),1.6) for i in(0,1)]
@lru_cache(4)
def nfl(n,i):return flw(ng(n,i),ng(n,i+1))
@lru_cache(5)
def ntw(n,i,q):
    "between two film frames; where the two directions do not agree the nearest real frame stays as it is"
    a=ng(n,i)
    if q==0:return a
    b=ng(n,i+1);k=q/4;f,r=nfl(n,i);h,w=f.shape[:2];Y,X=np.mgrid[0:h,0:w].astype(f32);e=np.abs(f+cv2.remap(r,X+f[...,0],Y+f[...,1],1,borderMode=cv2.BORDER_REPLICATE)).sum(2);g=np.abs(r+cv2.remap(f,X+r[...,0],Y+r[...,1],1,borderMode=cv2.BORDER_REPLICATE)).sum(2)
    bad=cv2.GaussianBlur(cv2.dilate(np.clip((np.maximum(e,g)-2.)/4,0,1),np.ones((9,9))),(0,0),5.)
    if bad.mean()>.30:return a if k<.5 else b
    H2,W2=a.shape[:2];U=lambda z:cv2.resize(z,(W2,H2))*2;F_,R_=U(f),U(r);Y,X=np.mgrid[0:H2,0:W2].astype(f32)
    P=cv2.remap(a,X-k*F_[...,0],Y-k*F_[...,1],1,borderMode=cv2.BORDER_REPLICATE)*(1-k)+cv2.remap(b,X-(1-k)*R_[...,0],Y-(1-k)*R_[...,1],1,borderMode=cv2.BORDER_REPLICATE)*k
    m=np.clip(cv2.resize(bad,(W2,H2)),0,1)[...,None];return P*(1-m)+(a if k<.5 else b)*m
rt_=rt
def rr(t,t0,t1,f0,f1):return .45*rt_(t,t0,t1,f0,f1)+.55*(f0+(f1-f0)*cl((t-t0)/(t1-t0)))
def nq(t,n,f,path=((0,960,540),),z=1.035,sh=.7):
    c=NFR[n];f=min(max(f,0),c-1);i,q=divmod(int(round(f*4)),4)
    if i>=c-1:i,q=c-1,0
    a=[p[0] for p in path];cx=float(np.interp(f,a,[p[1] for p in path]));cy=float(np.interp(f,a,[p[2] for p in path]));g,h=W/2/z,H/2/z;return lay_full(ntw(n,i,q),z,min(max(cx,g),1920-g),min(max(cy,h),1080-h),hand(t,sh))
def c1(t):F=nq(t,'maz',rr(t,1.5,3.9,0,56),z=1.035+.03*max(0,t-1.5));shade_bot(F,.75,400);return F
def c2(t):
    F=nq(t,'bus',rr(t,4.3,5.75,0,34),z=1.035);shade_top(F,.6);shade_bot(F,.7,380);red(F,'*****',960,300,1250,t,4.40,99,side=WHT*.95,depth=17);jp(F,'**',960,600,270,t,4.74,99,WHT,BLK);return F
def c6(t):F=nq(t,'two',rr(t,9.2,11.5,0,50));shade_top(F,.7);fu(F,t,8.92,9.22,9.52,170);return F
def d7(t):
    f=rr(t,11.2,13.0,0,46);F=nq(t,'evo',f,((0,900,640),(23,960,660),(46,1000,660)),1.42);shade_top(F,.65);dr3(F,t,(11.38,12.05,12.50));return F
def c8(t):F=nq(t,'four',rr(t,12.7,15.2,0,57),((0,860,600),(20,1060,600),(57,1060,600)),1.12);shade_top(F,.65);fu(F,t,12.86,13.08,13.30);return F
def c9(t):
    F=nq(t,'dra',rr(t,15.0,16.30,0,14),((0,1120,640),(14,1120,640)),1.32+.05*max(0,t-15.)) if t<16.26 else nq(t,'drb',rr(t,16.20,17.2,0,15),((0,1000,620),(15,820,620)),1.20)
    shade_top(F,.6);dr3(F,t,(15.10,15.70,16.26));return F
PN=((17.02,'ped',0,10,655,530,1.32),(17.47,'shi',0,14,1215,530,1.06),(17.70,'whe',0,16,590,560,1.12),(17.95,'gau',0,12,760,560,1.09))
GHB=((0,6,12),(639,584,613),(657,660,652))
def _gs(t):q=t-17.95;return 1.09*(1+.05*max(0,q)+.06*gp(t))+eo(18.17,18.31,t)*.10+.12*eo(18.42,18.52,t)
def pan(j,t):
    h,n,a,b,u,v,s=PN[j];f=min(b,a+int(max(0,t-h)*(24 if j<3 else 16)));o=hand(t,.5)
    s=_gs(t) if j==3 else s*(1+.05*max(0,t-h)+.06*gp(t));x=mix((330,745,1175,1650)[j],700,eo(18.17,18.31,t) if j==3 else 0)
    return cv2.warpAffine(ng(n,f),f32([[s,0,x+o[0]-s*u],[0,s,540+o[1]-s*v]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def hub(t):
    s=_gs(t);f=min(12,int(max(0,t-17.95)*16));o=hand(t,.5);return 700+o[0]+s*(np.interp(f,GHB[0],GHB[1])-760),540+o[1]+s*(np.interp(f,GHB[0],GHB[2])-560)
def d11(t):F=nq(t,'rea',rr(t,18.6,19.75,0,14),z=1.05);shade_bot(F,.8,430);return F
def d13(t):F=nq(t,'fol',rr(t,21.3,22.8,1,37),z=1.04);shade_bot(F,.8,430);return F
def e2(t):
    F=nq(t,'cro',rr(t,28.9,30.35,0,21),z=1.04+.08*eo(29.52,29.64,t));shade_bot(F,.85,470);nline(F,[('**',29.10),('***',29.25),('*****',29.37),('**',29.57),('**',29.80)],960,930,980,t,99);return F
def h3_(t):F=nq(t,'blk',rr(t,36.75,37.5,0,17),z=1.06,sh=1.1);big(F,t,'**** **',36.92,960,1);return F
def h4_(t):F=nq(t,'vs',rr(t,37.2,38.0,0,NFR['vs']-2),z=1.04);big(F,t,'*** **',37.40,960,0);return F
def c21(t):
    e=eo(42.76,42.90,t);F=nq(t,'pro',rr(t,41.3,43.5,0,19),((0,1100,mix(620,650,e)),(19,980,mix(620,650,e))),1.16+.05*max(0,t-41.3)+.16*e);shade_top(F,.65);nline(F,[('*******',41.50),('**',41.92)],330,140,460,t,99);red(F,'************',1235,170,1180,t,42.26,99,side=WHT*.9,depth=15);return F
def c25(t):
    F=nq(t,'neo',rr(t,48.4,51.2,0,40),z=1.035+.10*eo(49.15,49.28,t)-.08*eo(49.83,49.96,t)+.14*eo(50.54,50.67,t));shade_top(F,.6);shade_bot(F,.7,420);write(F,'***',430,250,470,t,48.72,99,col=WHT,side=BLK,depth=15);red(F,'*****',1250,250,900,t,49.10,99,side=WHT*.95,depth=16);jp(F,'***',960,640,860,t,49.76,50.40,WHT,RED);k=gp(t,9.)*(t>49.72)
    if k>.08:
        r=np.random.default_rng(int(t*12.5));O=F.copy()
        for i in range(9):y=int(r.uniform(0,1000));h=int(r.uniform(16,110));F[y:y+h]=np.roll(O[y:y+h],int(r.uniform(-1,1)*230*k),1)
        l=F.mean(2,keepdims=True);F=F*(1-.55*k)+.55*k*l*A([.2,.1,2.1],f32)
    return F
def c26(t):F=nq(t,'thr',rr(t,50.8,54.4,0,NFR['thr']-1),z=1.05+.10*eo(51.72,51.85,t)-.10*eo(52.19,52.32,t)+.12*eo(52.90,53.03,t),sh=.9);shade_bot(F,.7,430);return F
S=[(s[0],globals()[s[1].__name__] if getattr(s[1],'__name__','') in('c1','c2','c6','d7','c8','c9','d11','d13','e2','h3_','h4_','c21','c25','c26') else s[1])+tuple(s[2:]) for s in S]
S=[s[:2]+(into(hub,60,60,20),)+s[3:] if s[1] is d11 else s for s in S]
