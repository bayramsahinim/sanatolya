import os;os.chdir('.');exec(open('pl/core.py').read())
_mt=mt
@lru_cache(12)
def mt(n,j):
    if os.path.exists(f'pl/m/{n}_{int(j):05d}.png'):return _mt(n,j)
    for k in(0,-1,1):
        x=cv2.imread(f'pl/s/{n}_{int(j)+k:05d}.png',0)
        if x is not None:return cv2.resize(x,(1920,1080)).astype(f32)/255
    return np.zeros((1080,1920),f32)
def tx(F,t,ws,cx,cy,size,col=INK,wid=None):line(F,t,ws,cx*K,cy*K,size*K,col,wid=wid*K if wid else None)
def bob(t,a=6):return a*math.sin(t*2.1)
beat=lambda t:math.exp(-(((t-T0)%.75)*6))   #
#
def rainpic(t,dens=1.,seed=3):
    "*"
    r=np.random.RandomState(seed);A_=np.zeros((720,1280),f32)
    for n,v,l,w,a in((420,2.4,34,1,.20),(170,3.4,62,1,.34),(26,4.8,150,2,.20)):
        n=int(n*dens);L=np.zeros((720,1280),np.uint8);x,y,s=r.rand(n),r.rand(n),.85+.3*r.rand(n)
        for i in range(n):
            q=y[i]+v*s[i]*t;k=int(q);X=((x[i]+.377*k)%1.06-.03)*1280;Y=(q-k)*(720+2*l)-l;cv2.line(L,(int((X+.10*l)*8),int((Y+l)*8)),(int(X*8),int(Y*8)),int(255*a),w,cv2.LINE_AA,3)
        A_=np.maximum(A_,cv2.GaussianBlur(L,(0,0),.5+.5*w).astype(f32)/255*(1+.2*w))
    return cv2.resize(A_,(W,H),interpolation=1)
def rain(F,t,op=1.,dens=1.):
    if op<=.01:return
    a=rainpic(t,dens)*op;l=cv2.blur(F.mean(2),(9,9));d=ss(.35,.65,l);F*=(1-a*.75*d)[...,None];F+=(a*.85*(1-d))[...,None]*A(1,.99,.97)
@lru_cache(2)
def _drops(seed):
    r=np.random.RandomState(seed);return [(r.rand(),r.rand(),(3+17*r.rand()**4),r.rand(),r.rand()) for _ in range(260)]
def drops(F,t,t0,op=1.,n=260):
    "*"
    h,w=H//2,W//2;MX=np.zeros((h,w),f32);MY=MX.copy();HL=MX.copy();M=MX.copy()
    for i,(x,y,r,b,s) in enumerate(_drops(8)[:n]):
        a=cl((t-t0-b*1.6)/.08)
        if a<=0:continue
        r=r*(.6+.4*a);run=max(0,t-t0-b*1.6-.3)*(30+260*s)*(r>11);cx,cy=x*w+3*math.sin(run*.05+i),y*h+run;tl=min(run,90)
        x0,x1,y0,y1=int(cx-1.4*r-2),int(cx+1.4*r+3),int(cy-1.5*r-tl-2),int(cy+1.4*r+3)
        if x0<0 or y0<0 or x1>=w or y1>=h:continue
        gy,gx=np.mgrid[y0:y1,x0:x1].astype(f32);u,v=(gx-cx)/r,(gy-cy)/r;an=np.arctan2(v,u);k=1+.10*np.sin(2*an+i)+.07*np.sin(3*an+2.1*i)+.12*np.where(v<0,-v,0)*np.exp(-u*u*3);q=(u*u+v*v)/(k*k);m=cn((1-q)*r*.6,0,1)
        if tl>4:
            wd=.42*r*np.clip(1+v*r/(tl+1),0,1)**.6;tr=cn((wd-np.abs(gx-cx))*.8,0,1)*(v<0)*.55;m=np.maximum(m,tr)
        S_=(slice(y0,y1),slice(x0,x1));k=m>M[S_];MX[S_][k]=(-u*r*2.6*np.minimum(q,1))[k];MY[S_][k]=(-v*r*2.6*np.minimum(q,1))[k];M[S_]=np.maximum(M[S_],m)
        HL[S_]+=m*(np.exp(-((u+.32)**2+(v+.42)**2)*30)*.8+.10*np.clip(v,0,1)-.24*np.clip(-v,0,1)*ss(.2,1,q))
    M=cv2.resize(M,(W,H))
    if M.max()<.01:return F
    P=cv2.remap(F,X_+2*cv2.resize(MX,(W,H)),Y_+2*cv2.resize(MY,(W,H)),1,borderMode=4);M=M[...,None]*op;return F*(1-M)+cn(P+cv2.resize(HL,(W,H))[...,None],0,1)*M
def wl(t,y,amp=26):x=X_[0]/K;return y+amp*(.55*np.sin(x*.0052+t*5.2)+.30*np.sin(x*.0117-t*7.1+1)+.15*np.sin(x*.023+t*9.3))
def floodtext(F,t,y,words):
    Fw=flood(F,t,y)
    if y<1130:words(Fw,W_,W_)
    words(F,INK,R_)
    if y>1130:return F
    m=cn(Y_-wl(t,y)[None]*K+.5,0,1)[...,None];return F*(1-m)+Fw*m
def flood(F,t,y,t0=0,amp=26,op=.86):
    "*"
    if y>1130:return F
    x=X_[0]/K;s=y+amp*(.55*np.sin(x*.0052+t*5.2)+.30*np.sin(x*.0117-t*7.1+1)+.15*np.sin(x*.023+t*9.3));d=(Y_/K-s[None])
    u=cv2.remap(F,X_+(10*np.sin(Y_*.012+t*6)*cl(1)).astype(f32),Y_+(7*np.sin(X_*.010+t*5)).astype(f32),1,borderMode=4);l=u@LUM
    c=R_*(.30+.80*l+.16*np.exp(-np.clip(d,0,None)/70))[...,None];ca=.05*(np.sin(X_*.021+t*4+2*np.sin(Y_*.012-t*3))*np.sin(Y_*.027-t*3.4)).astype(f32);c=c*(1+ca[...,None]);full_=red()
    k=(ss(120,900,d)*.0)[...,None];c=u*(1-op)*.3+c;c=c*(1-k)+full_*k;m=cn(d*K+.5,0,1)[...,None];e=np.exp(-((d-4)/5)**2)[...,None]*m
    return cn(F*(1-m)+(c+e*A(.17,.15,.22))*m,0,1.05)
@lru_cache(2)
def shards(cx,cy,seed=5):
    "*"
    r=np.random.RandomState(seed);n=15;an=np.sort((np.arange(n)+.75*r.rand(n))/n*2*math.pi)-math.pi;gx,gy=np.meshgrid(np.arange(0,1920,2,dtype=f32)-cx,np.arange(0,1080,2,dtype=f32)-cy)
    R=np.hypot(gx,gy)+1e-3;th=np.arctan2(gy,gx);w=.035*np.sin(R*.011+3*th)*cn(R/400,0,1);th=(th+w+math.pi)%(2*math.pi)-math.pi;k=(np.searchsorted(an,th)-1)%n;lo=an[k];hi=an[(k+1)%n];wid=(hi-lo)%(2*math.pi);d=(th-lo)%(2*math.pi);mid=wid/2
    e=R*np.minimum(np.sin(np.minimum(d,1.5)),np.sin(np.minimum(wid-d,1.5)));re=R*np.cos(d-mid);rr=np.cumsum(np.array([52,105,170,250,330])*(.65+.7*r.rand(n,5)),1).astype(f32);ring=np.zeros(k.shape,np.int32);E=e
    for j in range(5):b_=rr[:,j][k]+.10*(d-mid)/wid*rr[:,j][k];ring+=(re>b_);E=np.minimum(E,np.abs(re-b_))
    I=k*6+ring;P=np.zeros((n*6,2),f32);c=np.maximum(np.bincount(I.ravel(),minlength=n*6),1);P[:,0]=np.bincount(I.ravel(),gx.ravel(),n*6)/c+cx;P[:,1]=np.bincount(I.ravel(),gy.ravel(),n*6)/c+cy;return P,I.astype(np.int32),E.astype(f32)
def crack(F,cx,cy,g):
    "*"
    P,I,E=shards(cx,cy);E=cv2.resize(E,(W,H));m=(1-ss(.4,1.7,E))*(np.hypot(X_/K-cx,Y_/K-cy)<g*1500);o=F.copy()
    q=cv2.resize(((P[:,0]*7+P[:,1]*3)%1-.5).astype(f32)[I],(W,H),interpolation=0)*(np.hypot(X_/K-cx,Y_/K-cy)<g*1500);o=o*(1+.13*q[...,None]);o=o*(1-.85*m[...,None]);s=(np.roll(m,(2,2),(0,1))-m).clip(0,1)[...,None];return cn(o+.7*s,0,1)
def burst(B,F,cx,cy,u):
    "*"
    P,I,E=shards(cx,cy);I=cv2.resize(I.astype(f32),(W,H),interpolation=0).astype(np.int32);o=B.copy();r=np.random.RandomState(2);e=u*u*.6+u*.4
    od=np.argsort(-np.hypot(P[:,0]-cx,P[:,1]-cy))
    for i in od:
        m=(I==i)
        ys,xs=np.where(m[::4,::4])
        if len(ys)<4:continue
        y0,y1,x0,x1=max(0,ys.min()*4-6),min(H,ys.max()*4+10),max(0,xs.min()*4-6),min(W,xs.max()*4+10);p=np.dstack([F[y0:y1,x0:x1],m[y0:y1,x0:x1].astype(f32)]);p[...,:3]*=p[...,3:];q=np.random.RandomState(i).rand(5);dx,dy=P[i,0]-cx,P[i,1]-cy;L=math.hypot(dx,dy)+60;v=1500*(.6+.8*q[0]);px=(P[i,0]+dx/L*v*e)*K;py=(P[i,1]+dy/L*v*e+500*e*e)*K;an=(q[1]-.5)*2.4*e;s=1+e*(.3+1.1*q[2]);sx=s*math.cos(e*2.2*(q[3]-.5)*2)
        c,sn=math.cos(an),math.sin(an);ax,ay=P[i,0]*K-x0,P[i,1]*K-y0;m_=np.array([[c*sx,-sn*s,px-c*sx*ax+sn*s*ay],[sn*sx,c*s,py-sn*sx*ax-c*s*ay]]);z=warp(p,m_,1)
        if z is None:continue
        w,b=z;a=w[...,3:];o[b]=o[b]*(1-a)+w[...,:3]*(1.0+.12*(q[4]-.5))
    return o
def rowmask(y):return cn(y*K-Y_+.5,0,1)[...,None]
def colmask(x):return cn(x*K-X_+.5,0,1)[...,None]
def seam(F,x,op=1.,w=7,y0=0,y1=1080):
    "*"
    a=int((x-w/2)*K);b=int((x+w/2)*K)
    if b>0 and a<W:
        a=max(0,a);b=min(W,b);r=np.random.RandomState(4);e=cv2.GaussianBlur(r.rand(H,1).astype(f32),(1,61),0);e=(e-e.mean())/(e.std()+1e-3);d=np.abs(X_[:,a:b]-x*K);m=cn((w/2+e*1.1)*K-d+.5,0,1)[...,None]*op*((Y_[:,a:b]>=y0*K)&(Y_[:,a:b]<=y1*K))[...,None];F[:,a:b]=F[:,a:b]*(1-m)+.02*m
def push(A_,B,u,dx,dy,blur=1.):
    "*"
    v=blur*4*u*(1-u);o=np.empty_like(A_);s=iqq(u);ox,oy=int(round(dx*s*W)),int(round(dy*s*H))
    A1=shiftimg(A_,ox,oy);B1=shiftimg(B,ox-dx*W,oy-dy*H);m=np.ones((H,W),bool)
    if dx:m=(X_>=ox) if dx<0 and 0 else ((X_<W+ox) if dx<0 else (X_>=ox))
    if dy:m=(Y_<H+oy) if dy<0 else (Y_>=oy)
    o=np.where(m[...,None],A1,B1);return mblur(o,dx*190*v,dy*140*v)
iqq=lambda u:(8*u**4 if u<.5 else 1-8*(1-u)**4)
def shiftimg(F,x,y):
    x,y=int(x),int(y);o=np.zeros_like(F);a,b=max(0,x),min(W,W+x);c,d=max(0,y),min(H,H+y)
    if a<b and c<d:o[c:d,a:b]=F[c-y:d-y,a-x:b-x]
    return o
#
def s_spin(t):
    F=white();f=min(521+(t-45.6)*FPS,585.9);dx=lerpk(t,(45.6,760),(46.4,330),(47.05,200),(47.8,330));px=lerpk(t,(45.6,490),(46.3,700),(47.1,960),(47.8,840))+dx;r=lerpk(t,(45.55,330),(46.4,390),(47.6,430));sun(F,px+20,470,r*(1+.02*beat(t)))
    fig(F,'spin',f,960+dx,540,1.01);tx(F,t,((45.86,'*'),),310,330,200,INK,520);tx(F,t,((46.56,'*'),),310,550,200,R_,520);return F
def sky(t):
    z=lerpk(t,(47.6,1.42),(48.6,1.06),(49.4,1.02));return full(3,1664+cl((t-47.6)/1.8)*19,.02,1.45,.95,z,cx=960,cy=600,oy=560,mode='r')
def spread(F,t,t0,w,cx,cy,size,g0,g1,col):
    a=t-t0
    if a<-.02:return
    g=g0+(g1-g0)*(1-math.exp(-max(a,0)*5));n=len(w);k=min(1,(a+.02)/.05)
    for i,c in enumerate(w):put(F,c,(cx+(i-(n-1)/2)*g)*K,cy*K,size*K*(1+.25*math.exp(-max(a,0)*15)),col,'r',op=k)
def s_sky(t):
    F=sky(t);seam(F,960)
    if t<48.40:spread(F,t,47.70,'Expand',960,330,250,120,235,W_)
    else:
        u=1-math.exp(-(t-48.40)*9);fig(F,'point',872+(t-48.4)*6.2,0,1085+(1-u)*760,1.17,0,1080,sh=.5);tx(F,t,((48.50,'*'),),960,185,235,W_,1500)
    return F
def s_walk(t):
    F=white();x=lerpk(t,(49.0,1330),(50.2,1250),(52,1180));sun(F,x+20,520,400*(1+.02*beat(t)));fig(F,'walk',449+(t-49.0)*FPS*.95,x-0,1090,1.12,900,1040);
    if t<49.74:tx(F,t,((49.08,'*'),(49.50,'*',R_)),480-1400*max(0,(t-49.58)/.14)**2,520,300,INK,800)
    return F
def s_gar(t):
    F=full(1,66+cl((t-49.85)/2.45)*59,.0,.52,.8,1.03,mode='r')
    return F
def s_pray(t,hal=1.):
    F=white();u=1-(1-cl((t-52.15)/.8))**3;sun(F,920,590,385*(.55+.45*u)*(1+.02*beat(t)));fig(F,'pray',1573+cl((t-52.2)/1.55)*19,960,1160,1.06,960,1080);tx(F,t,((52.0,'*'),(52.54,'*',R_),(52.86,'*'),(53.24,'*')),960,108,150,INK,1500);return F
@lru_cache(2)
def _cctv(j):
    x=src(3,j);b,g,r=x[...,0],x[...,1],x[...,2];k=ss(.10,.24,b-r)*ss(.02,.10,b-g+.06);l=x@LUM;y=cn((l-.05)/.68,0,1)**.8;y=cn(y+.5*(y-G(y,1.6)),0,1);k=G(k,1.2);return y,1-k
def s_cam(t):
    j=855+cl((t-53.5)/1.4)*11;y,a=_cctv(int(j));P=np.dstack([y*a]*3+[a]).astype(f32);F=white();s=1.10+.10*cl((t-53.5)/1.5);m=np.array([[s*K,0,(960-s*900)*K],[0,s*K,(600-s*540)*K]]);q,z=warp(P,m,cv2.INTER_CUBIC);sun(F,1000*s+0,520,240);q=cn(q,0,1);F[z]=F[z]*(1-q[...,3:])+q[...,:3]*A(.97,.985,1.)
    tx(F,t,((53.64,'*'),(54.06,'*',R_)),370,300,200,INK,640);tx(F,t,((54.26,'*'),(54.76,'*',R_)),370,530,215,INK,640);return F
def s_mine(t):
    F=white();j=832+(t-54.95)*FPS*.17;x=lerpk(t,(54.9,1300),(56.6,1240));sun(F,x,470,430*(1+.02*beat(t)));fig(F,'cool',j,x,1085,1.0,800,1080);tx(F,t,((55.02,'*'),(55.50,'*',R_)),420,340,240,INK,720);tx(F,t,((55.82,'*'),(56.32,'*',R_)),420,590,200,INK,760);return F
def s_more(t):
    "*"
    F=red();j=786+(t-56.5)*FPS*.47
    for k in(3,2,1):
        t0={1:57.28,2:57.74,3:57.80}[k]
        if t<t0:continue
        u=1-math.exp(-(t-t0)*11);x=960+20-(330*k-38*k*k)*u;fig(F,'kit',max(785,j-5-1.2*k),x,1085,1.0-.10*k*u,960,1080,sh=.45)
    fig(F,'kit',j,960+20,1085,1.02,960,1080,sh=.5)
    tx(F,t,((56.58,'*'),(56.86,'*')),400,105,175,W_,680);tx(F,t,((57.30,'*'),(57.80,'*')),400,270,175,W_,680);return F
def s_hood(t):
    F=white()*A(.90,.90,.90);u=cl((t-57.75)/3.3);sun(F,1230,430,380);fig(F,'hood',905+44*u,960+lerpk(t,(57.7,70),(59.2,330),(61,300)),1085-540,1.0)
    F=drops(F,t,58.0);rain(F,t,cl((t-57.85)/.4));return F
def w_rain(F,t,a,b,c,d,e,f,g,h,col=INK,c2=None):
    c2=R_ if c2 is None else c2
    if t<e-.05:tx(F,t,((a,'IT'),(b,'*',c2)),390,400,215,col,680);tx(F,t,((c,'IT'),(d,'*',c2)),390,640,215,col,680)
    else:tx(F,t,((e,'IT'),(f,'*',c2)),390,400,215,col,680);tx(F,t,((g,'IT'),(h,'*',c2)),390,640,215,col,680)
def s_rain1(t):
    F=s_hood(t);y=lerpk(t,(59.2,1180),(59.7,900),(60.75,820),(61.12,-60));return floodtext(F,t,y,lambda Q,a,b:w_rain(Q,t,58.06,58.56,59.00,59.30,59.62,60.12,60.52,60.86,a,b))
def s_crew(t):
    F=full(3,1842+cl((t-60.95)/1.15)*20,.0,1.0,.85,1.03,mode='r');return F
def eye(j):
    x=lerpk(j,(1819,732),(1824,722),(1828,748),(1830,700));y=lerpk(j,(1819,472),(1824,480),(1828,456),(1830,452));return x,y
def s_eye(t,z=None):
    j=1819+cl((t-61.9)/1.5)*9.8;a=int(j);u=j-a;ex,ey=eye(j);k=cl((t-61.9)/.9);s=1.05+.12*k
    if z:s*=z
    cx,cy=lerpk(t,(61.9,ex*1.05),(62.7,820),(63.3,960)),lerpk(t,(61.9,ey*1.05+20),(62.7,520),(63.3,540));F=0
    for q,w in((a,1-u),(a+1,u)):
        if w>.02:x_,y_=eye(q);F=F+w*full(3,q,.0,.47,.8,s,x_,y_,cx,cy)
    return F
def s_tee(t):
    F=white();x=1290;sun(F,x,480,430*(1+.02*beat(t)));f=1528+(t-62.7)*FPS*.95;fig(F,'tee',f,x,1085,1.08,ctr('tee')(f),1080);tx(F,t,((62.54,'*'),(62.86,'*',R_)),440,350,245,INK,700);tx(F,t,((63.32,'*'),(63.74,'*',R_)),440,620,245,INK,700);return F
def s_face(t):return full(3,1955+cl((t-64)/2.1)*22,.0,.55,.9,1.02,oy=520)
def s_hoods(t):return full(3,1979+cl((t-65.9)/1.2)*20,.0,.50,.9,1.02,mode='r')
def s_hands(t):
    F=white();f=t*FPS+.0;f=min(max(f,2024+(t-66.9)*4),2072);s=lerpk(t,(66.8,1.005),(68.1,1.01),(68.9,1.08),(69.25,1.35));sun(F,1060,600,390*(1+.02*beat(t)));fig(F,'hands',f,960,1130,s,960,1080)
    if t<68.55:tx(F,t,((67.04,'*'),(67.52,'*',R_),(67.82,'*'),(68.32,'*',R_)),960,105,140,INK,1500)
    else:tx(F,t,((68.58,'*'),(69.12,'*',R_),(69.32,'*'),(69.80,'*',R_)),1500,110,165,INK,1450) if 0 else tx(F,t,((68.58,'*'),(69.12,'*',R_)),1500,110,175,INK,740)
    return F
def s_cash(t):
    F=full(1,1167+cl((t-69.05)/1.25)*37,.0,.50,.8,1.03,mode='r');F*=(1-.45*(1-ss(150,330,Y_/K)))[...,None];tx(F,t,((68.58,'*'),(69.12,'*'),(69.32,'*'),(69.80,'*')),960,120,175,W_,1500);return F
def s_tower(t):
    F=full(2,190+cl((t-70)/3.4)*10,.05,.82,.85,1.12,ox=1100,cx=1215,oy=600,cy=600);F=drops(F,t+3,72.9 if 0 else 73.2-0.0);rain(F,t,1.);return F
def s_rain2(t):
    F=s_tower(t);y=lerpk(t,(71.0,1180),(71.5,960),(72.3,880),(72.62,760),(73.2,-60));return floodtext(F,t,y,lambda Q,a,b:w_rain(Q,t,70.18,70.54,71.04,71.28,71.80,72.04,72.58,72.78,a,b))
def s_tall(t):
    F=red();u=1-(1-cl((t-73.10)/.55))**4;fig(F,'tall',685+cl((t-73.2)/1.2)*9,1300,1090+(1-u)*820,1.17,830,1080,sh=.45);tx(F,t,((73.34,'*'),),440,380,260,W_,640);return F
def s_money(t):F=full(2,138+cl((t-73.95)/1.1)*13.9,.0,.74,.85,1.04);F*=(1-.72*ss(640,1000,Y_/K))[...,None];return F
def t_sold(F,t):tx(F,t,((73.52,'*'),(74.28,'*',R_ if t>74.2 else W_)),440,640,250,W_,700)
def s_hall(t):
    F=white();sun(F,1290,500,420);fig(F,'hall',fr2(t),1290,1085,1.06,990,1080);tx(F,t,((74.62,'*'),(75.06,'*',R_)),450,520,270,INK,760);return F
def s_lane(t):
    F=red();fig(F,'lane',fr2(t),1290,1085,1.10,1000,1080);tx(F,t,((75.42,'*'),(75.78,'*',INK)),450,520,250,W_,780);return F
def s_f1(t):
    F=white();sun(F,1290,480,450);fig(F,'f1',min(fr2(t),283),1290,1085,1.015+.08*cl((t-76.4)/.8),960,1080);tx(F,t,((76.24,'*'),(76.50,'*',R_)),420,520,250,INK,690);return F
def s_f2(t):
    F=red();j=fr2(t) if t<77.93 else 314.9;fig(F,'f2',max(j,297-(77.34-t)*0),1270,1085,1.0,990,1080);tx(F,t,((77.00,'*'),),400,250,200,W_,600);tx(F,t,((77.20,'*'),(77.28,'*',INK),(77.62,'*')),410,500,205,W_,720);return F
def s_sign(t):return full(2,336+cl((t-77.9)/1.0)*15,.03,.80,.8,1.04)
def s_x(t):
    "*"
    A1=s_f2(min(t,77.96));B=s_sign(t);u=cl((t-78.0)/.42);e=1-(1-u)**3
    x,y=X_-W/2,Y_-H/2;L=math.hypot(W,H);n1=(x*H-y*W)/L;n2=(x*H+y*W)/L;w=(W*.60)*max(0,(t-78.14)/.42)**2.2+34*K*min(1,(t-77.99)/.05);d=np.minimum(np.abs(n1),np.abs(n2))
    B=B.copy();k=cn(1-(t-78.1)/.5,0,1);X=red()
    m=cn(w-d+.5,0,1)[...,None];o=A1*(1-m)+B*m
    #
    q=cn(48*K*(1-.0*k)-d+.5,0,1)[...,None]*(1-io(78.42,78.6,t));return o*(1-q)+X*q
def bars(F,t,g,off=0.,n=9):
    "*"
    p=1920/n;x=((X_/K+off)%p)/p;d=np.abs(x-.5);m=cn((d-g/2)*p*K+.5,0,1)[...,None];q=(np.cos((x+.0)*2*math.pi)*.5+.5)[...,None];return F*(1-m)+(.025+.05*q**6)*m
def s_f3(t):
    F=white();sun(F,1010,470,480);f=fr2(t) if t>79.18 else 352+(t-78.6)*FPS*.0;fig(F,'f3',min(max(f,352),374),980,1085,1.0,1010,1080);return F
def s_bars(t):
    g=lerpk(t,(78.60,0),(78.80,.62),(79.35,.66),(79.60,.50),(79.95,.56));F=bars(s_f3(t),t,g,off=(t-78.5)*60);
    x=(t>=79.10);tx(F,t,((78.52,'*'),(78.76,'*'),(79.16,'*'),(79.52,'*')),960,920,215,R_,1330);return F
#
@lru_cache(1)
def tvset():
    q=3;x=src(2,392)[150:620,770:1250];x=cv2.resize(x,None,fx=q,fy=q,interpolation=cv2.INTER_CUBIC);l=x@LUM;g=cn((l-.03)/.62,0,1)**.95;g=cn(g+.5*(g-G(g,3)),0,1);P=lambda L:np.int32([((a-770)*q*16,(b-150)*q*16) for a,b in L])
    B=np.zeros(g.shape,np.uint8);cv2.fillPoly(B,[P([(801,176),(910,173),(1040,179),(1227,195),(1226,310),(1205,470),(1190,590),(1000,586),(812,575),(800,470),(792,300),(794,200)])],255,cv2.LINE_AA,4)
    c=[(832,221),(860,217),(1005,215),(1150,223),(1177,231),(1181,260),(1181,355),(1173,450),(1166,473),(1140,480),(1005,487),(860,480),(834,470),(829,440),(827,355),(830,250)];S_=np.zeros(g.shape,np.uint8);cv2.fillPoly(S_,[P(c)],255,cv2.LINE_AA,4)
    B=G(cv2.GaussianBlur(B,(0,0),1.6).astype(f32)/255,.1);S_=cv2.GaussianBlur(S_,(0,0),2.2).astype(f32)/255;return g,ss(.35,.75,B),S_
def scr(j,q=None):
    "*"
    if q is None:q=((831,219),(1179,229),(1170,476),(831,473)) if j<440 else ((818,162),(1209,160),(1200,450),(818,444))
    M=cv2.getPerspectiveTransform(A(*[np.array(p,f32)+d for p,d in zip(q,((6,6),(-6,6),(-6,-6),(6,-6)))]),A((0,0),(1080,0),(1080,810),(0,810)));x=cv2.warpPerspective(src(2,int(j)),M,(1080,810),flags=cv2.INTER_CUBIC)@LUM;lo,hi=np.percentile(x,[1,99.3]);return cn((x-lo)/(hi-lo),0,1)**.85
@lru_cache(1)
def cat():
    x=cv2.imread('pl/cat/c.png');x=cv2.resize(x[10:290,30:403],(1080,810),interpolation=cv2.INTER_CUBIC).astype(f32)/255;l=x@LUM;lo,hi=np.percentile(l,[1,99.5]);return cn((l-lo)/(hi-lo),0,1)**1.1
CH=((80.12,'*'),(80.86,'*'),(81.60,'*'),(82.36,'*'))
def channel(t):
    k=[i for i,(a,_) in enumerate(CH) if t>=a]
    if not k:return None
    a,n=CH[k[-1]];v=t-a
    if n=='snake':g=scr(385+cl(v/.85)*14)
    elif n=='rat':g=scr(414+cl(v/.75)*13)
    elif n=='cat':z=1.12-.10*cl(v/.8);g=cv2.warpAffine(cat(),A((z,0,540*(1-z)-20),(0,z,405*(1-z))),(1080,810),flags=1,borderMode=1)
    else:g=scr(449+cl(v/.8)*18)
    s=max(0,1-v/.11) if v<.11 else max(0,1-(dict(zip(range(4),(80.86,81.60,82.36,99)))[k[-1]]-t)/.07)
    if s>0:
        r=np.random.RandomState(int(t*997)%9999);n_=cv2.resize(r.rand(270,360).astype(f32),(1080,810),interpolation=0);g=g*(1-s)+n_*s;g=np.roll(g,int(s*160),0)
    return g
def tvpage(t,z,content=None):
    "*"
    F=white();g,B,S_=tvset();s0=.72;cx,cy=1330,500;px,py=(1004-770)*3,(351-150)*3;k=cl((z-1)/.8248);ax=cx+(960-cx)*k;ay=cy+(540-cy)*k;s=s0*z*K;m=np.array([[s,0,ax*K-s*px],[0,s,ay*K-s*py]])
    P=np.dstack([g*B]*3+[B]).astype(f32);r=warp(P,m,1);w,b=r;sun(F,cx,560,500) if z<1.6 else None
    sh=cv2.warpAffine(B,m.astype(f32),(W,H));F*=1-.35*cv2.resize(G(cv2.resize(np.roll(sh,(26,-14),(0,1)),(W//8,H//8),interpolation=3),5),(W,H))[...,None];F[b]=F[b]*(1-w[...,3:])+w[...,:3]
    C=content if content is not None else channel(t)
    if C is None:C=np.zeros((810,1080),f32)
    if C.ndim==2:
        sc=1-.16*(np.arange(810)%4>=2)[:,None];C=(cn(C*sc*1.05,0,1)[...,None]*A(1.,.99,.965)).astype(f32);gl=np.linspace(-1,1,1080)[None]**2+np.linspace(-1,1,810)[:,None]**2;C=C*(1-.28*gl[...,None])
    ch,cw=C.shape[:2];x0,y0,x1,y1=(826-770)*3,(214-150)*3,(1182-770)*3,(488-150)*3
    if cw==W:  #
        e=min(s*(y1-y0)/ch,1.);mx=((x0+x1)/2)*s+m[0,2]-e*cw/2;my=((y0+y1)/2)*s+m[1,2]-e*ch/2;M=A((e,0,mx),(0,e,my))
    else:M=A((s*(x1-x0)/cw,0,x0*s+m[0,2]),(0,s*(y1-y0)/ch,y0*s+m[1,2]))
    I=cv2.warpAffine(C,M,(W,H),flags=1 if M[0,0]>.6 else 3,borderMode=0);a=cv2.warpAffine(S_,m.astype(f32),(W,H));a=a[...,None];return F*(1-a)+I*a
ZF=2.0
def s_tv(t):
    if t<80.12:c=s_bars(t)
    elif t>82.98:c=s_door(t)
    else:c=None
    z=lerpk(t,(79.80,2.50),(80.18,1.));z=z if t<82.9 else lerpk(t,(82.96,1.),(83.38,2.50));F=tvpage(t,z*(1+.03*math.sin((t-80)*1.2) if z<1.01 else z),c) if 0 else tvpage(t,z,c)
    if 80.0<t<83.05:
        for a,b,w,(c0,c1) in((80.22,80.74,'*',(79.98,'*')),(81.00,81.36,'*',(80.74,'*')),(81.74,82.2,'*',(81.50,'*')),(82.50,83.1,'*',(82.24,'*'))):
            hi=dict(SNAKES=80.72,RATS=81.48,CATS=82.22,DOGS=83.05)[w]
            if c0-.02<=t<hi:tx(F,t,((c0,c1),),350,350,170,INK,560);tx(F,t,((a,w,R_),),400,560,235,INK,680)
    return F
def s_door(t):
    F=white();x=1200;sun(F,x,500,430);f=min(max(fr2(t),469),490);fig(F,'door',f,x+30,1085,.98,ctr('door')(f),1080);tx(F,t,((83.02,'*'),(83.26,'*',R_)),370,520,215,INK,640);return F
def s_step(t):
    F=red();x=1300;f=min(max(fr2(t),491),515);fig(F,'step',f,x,1062,1.42,ctr('step')(f),905);tx(F,t,((83.66,'*'),(83.88,'*',INK)),470,520,250,W_,780);return F
def heart(t):
    "*"
    return max((math.exp(-(t-a)*9) if t>=a else 0) for a in(84.42,84.60,85.14,85.32,85.50,85.68))
def s_wall(t):
    F=white();x=1290;sun(F,x,520,330+110*heart(t)+20);f=min(max(fr2(t),516),546);fig(F,'wall',f,x,1085,1.04,ctr('wall')(f),1080);tx(F,t,((84.42,'*'),),400,330,205,INK,660);tx(F,t,((85.14,'*'),(85.50,'*',R_)),400,580,215,INK,690);return F
def s_side(t):
    F=red();x=1330;f=min(max(fr2(t),547),568);fig(F,'side',f,x,1085,1.06,ctr('side')(f),1080);tx(F,t,((85.96,'*'),),420,280,200,W_,600);tx(F,t,((86.18,'*'),(86.26,'*',INK)),440,520,220,W_,760);return F
def s_crowd(t):
    F=full(2,583+cl((t-86.45)/1.0)*15.9,.02,.84,.85,1.04);F*=(1-.65*ss(680,1040,Y_/K))[...,None];return F
def s_trio(t,bg=None):
    F=white() if bg is None else bg;x=1330;sun(F,x,540,430*(1+.02*beat(t)));f=min(max(fr2(t),599),656);xs=ctr('trio')(f);fig(F,'trio',f,x,1090,1.12,xs,1085);return F
#
def half(n,j,s,ox,oy,cx,cy,bg):
    F=red() if bg else white();fig(F,n,j,cx,cy,s,ox,oy,sh=.35);return F
def s_end(t):
    "*"
    u=1-(1-cl((t-88.92)/.62))**4;e=(1-u);hit=math.exp(-max(0,t-90.6)*7) if t>=90.6 else 0;z=1.0+.035*cl((t-89.3)/4.4)+.05*hit;op=io(91.35,92.05,t);gap=345*op
    a=half('grin',1200+cl((t-88.9)/4.7)*2.4,1.62*z,1098,340,960,410,0);b=half('ldn',218+cl((t-88.9)/4.7)*6,1.26*z,ctr('ldn')(218+cl((t-88.9)/4.7)*6),380,960,410,1)
    A1=shiftimg(a,-(e*W*.62)-gap*K,0);B1=shiftimg(b,(e*W*.62)+gap*K,0);return A1,B1,e,gap,op
def compose_end(bg,t):
    A1,B1,e,gap,op=s_end(t);F=bg;xl=960-e*1190-gap;xr=960+e*1190+gap
    if op>0:
        M=white();F=F*(1-1)+M;logo(F,960,540,138*(.9+.1*op),op)
    m=colmask(xl);F=F*(1-m)+A1*m;m=1-colmask(xr);F=F*(1-m)+B1*m;seam(F,xl);seam(F,xr);return F
#
def film(t):
    if t<48.02:
        F=s_spin(t)
        if t>=47.52:
            r=1300*iq(47.40,48.06,t);r=max(r,0);px=lerpk(t,(45.6,490),(46.3,700),(47.1,960),(47.8,840))+lerpk(t,(47.05,200),(47.8,330))+20;q=np.hypot(X_/K-px,Y_/K-470);m=cn((r-q)*K+.5,0,1)[...,None];F=F*(1-m)+s_sky(t)*m
        return F
    if t<49.24:
        F=s_sky(t)
        if t>48.98:F=push(F,s_walk(t),cl((t-48.98)/.27),-1,0)
        return F
    if t<52.42:
        if t<49.60:return s_walk(t)
        if t<51.0:
            u=1-math.exp(-(t-49.60)*9);u2=iq(50.26,50.62,t);xL=1920-960*u*(1) - 960*u2;F=shiftim(s_walk(t),-430*u*(1)-600*u2,0) if 1 else 0;m=colmask(xL);G_=s_gar(t);G2=shiftimg(G_,(480*(1-u2)*u+0)*K,0) if u2<.999 else G_;F=F*m+G2*(1-m);seam(F,xL)
        else:F=s_gar(t)
        if t<50.48:tx(F,t,((49.84,'*'),(50.24,'*')),1400,860,250,W_,640)
        elif t<51.30:tx(F,t,((50.52,'*'),(50.82,'*')),960,900,250,W_,1200)
        else:tx(F,t,((51.34,'*'),(51.74,'*')),960,900,250,W_,1200)
        if t>51.92:
            u=io(51.92,52.42,t);z=1+2.6*u*u;F=shiftim(zblur(F,960,60,.35*u),0,0,z,0,960,-20);a=ss(.35,1.,u);F=F*(1-a)+s_pray(t)*a
        return F
    if t<53.86:
        F=s_pray(t)
        if t>53.46:F=push(F,s_cam(t),cl((t-53.46)/.36),0,1,.6)
        return F
    if t<55.32:
        g=cl((t-54.06)/.22);F=s_cam(min(t,54.84))
        if t>54.06:F=crack(F,1000,520,.25*g+.75*cl((t-54.26)/.35))
        if t>54.84:return burst(s_mine(t),F,1000,520,(t-54.84)/.48)
        return F
    if t<56.62:
        F=s_mine(t)
        if t>56.40:
            u=cl((t-56.40)/.22);n=6;B=s_more(t);o=F.copy();p=W/n
            for i in range(n):
                e=iqq(cl(u*1.5-.5*i/(n-1)));h=int(e*H);x0,x1=int(i*p),int((i+1)*p)
                if i%2:o[H-h:,x0:x1]=B[H-h:,x0:x1]
                else:o[:h,x0:x1]=B[:h,x0:x1]
            return o
        return F
    if t<58.14:
        F=s_more(t)
        if t>57.86:
            u=cl((t-57.86)/.28);F=push(F,s_rain1(t),u,0,1,1.2)
        return F
    if t<61.12:return s_rain1(t)
    if t<62.22:
        F=s_crew(t);u=io(61.10,61.40,t)
        if u<1:
            x=X_[0]/K;y=1080-1240*u+30*np.sin(x*.006+t*6);m=cn((y[None]-Y_/K)*K+.5,0,1)[...,None];F=F*(1-m)+red()*m
        seam(F,960);v=iq(61.80,62.22,t)
        if t<61.80:tx(F,t,((61.14,'*'),(61.50,'*')),960,900,260,W_,1200)
        if v>0:
            E=s_eye(t);d=int(v*980*K);L=shiftimg(F,-d,0);R=shiftimg(F,d,0);o=E.copy();h=W//2;o[:,:max(0,h-d)]=L[:,:max(0,h-d)];o[:,min(W,h+d):]=R[:,min(W,h+d):];seam(o,960-v*980);seam(o,960+v*980);F=o
            tx(F,t,((61.88,'*'),),1330,880,250,W_,900)if 0 else None
        if t>61.86:tx(F,t,((61.88,'*'),(62.28,'*')),1330,900,250,W_,800)
        return F
    if t<63.24:
        u=io(62.48,63.24,t);z=1*(28**(u**1.35));F=s_eye(t,z);tx(F,t,((61.88,'*'),(62.28,'*')),1330+900*u*u*2,900+500*u*u,250*(1+u),W_,800*(1+2*u)) if u<.45 else None
        if u>.30:
            r=lerpk(u,(.30,0),(1.,1250));q=np.hypot(X_/K-960,Y_/K-540);m=cn((r-q)/(6+r*.10)+.5,0,1)[...,None];z2=.45+.55*ss(.3,1,u);B=s_tee(t);B=shiftim(B,0,0,z2,0,960,540) if z2<.995 else B;F=F*(1-m)+B*m
        return F
    if t<64.24:
        F=s_tee(t)
        if t>63.90:
            u=iqq(cl((t-63.90)/.34));B=s_face(t);h=int(u*H);L=shiftimg(B,0,h-H);R=shiftimg(B,0,H-h);F=F.copy();F[:h,:W//2]=L[:h,:W//2];F[H-h:,W//2:]=R[H-h:,W//2:];seam(F,960,cl((t-63.84)/.05))
        if t>64.0:tx(F,t,((64.02,'*'),),0,-500,10) if 0 else None
        return F
    if t<67.12:
        F=s_face(t);w1=((64.02,'*'),(64.56,'*'),(64.86,'*'),(65.30,'*'));w2=((65.62,'*'),(66.08,'*'),(66.30,'*'),(66.82,'*'))
        if t>=65.98:
            k=cl((t-65.98)/.10);v=iq(66.02,66.62,t);d=int((26*k*K)+v*H*1.05);B=s_hoods(t);o=B.copy();h=W//2;L=shiftimg(F,0,-d);R=shiftimg(F,0,d)
            if d<H:o[:H-d,:h]=L[:H-d,:h];o[d:,h:]=R[d:,h:]
            F=o
        if t<65.55:tx(F,t,w1,960,955,190,W_,1500)
        else:tx(F,t,w2,960,955,190,W_,1500)
        if t>66.80:
            v=iq(66.72,67.12,t);C=s_hands(t);d=int(v*H*.52);h=H//2;U=shiftimg(F,0,-d);D=shiftimg(F,0,d);o=C.copy();o[:max(0,h-d)]=U[:max(0,h-d)];o[min(H,h+d):]=D[min(H,h+d):];F=o
        return F
    if t<69.36:
        F=s_hands(t)
        if t>68.55 and t<69.1:tx(F,t,((68.58,'*'),(69.12,'*',R_)),420,980,170,INK,700) if 0 else None
        if t>68.96:
            u=io(68.96,69.36,t);F=shiftim(zblur(F,960,560,.5*u),0,0,1+1.8*u*u,0,960,560);a=ss(.45,.95,u);B=s_cash(t);B=shiftim(B,0,0,.70+.30*ss(.3,1,u),0,960,540);F=F*(1-a)+B*a
        return F
    if t<70.30:
        F=s_cash(t)
        if t>69.98:F=push(F,s_rain2(t),cl((t-69.98)/.32),0,1,1.2)
        return F
    if t<73.2:return s_rain2(t)
    if t<74.32:
        F=s_tall(t);t_sold(F,min(t,73.98)) if t<74.26 else None
        if t>73.96:
            B=s_money(t);v=iq(73.92,74.32,t);d=int(v*980*K);L=shiftimg(F,-d,0);R=shiftimg(F,d,0);h=W//2;o=B.copy();o[:,:max(0,h-d)]=L[:,:max(0,h-d)];o[:,min(W,h+d):]=R[:,min(W,h+d):];F=o
            if t>74.24:tx(F,t,((73.52,'*'),(74.28,'*',R_)),960,920,240,W_,1100)
        return F
    if t<75.02:
        F=s_money(t);tx(F,t,((73.52,'*'),(74.28,'*',R_)),960,920,240,W_,1100)
        if t>74.72:F=push(F,s_hall(t),cl((t-74.72)/.28),-1,0)
        return F
    if t<75.86:
        F=s_hall(t)
        if t>75.58:F=push(F,s_lane(t),cl((t-75.58)/.28),-1,0)
        return F
    if t<76.52:
        F=s_lane(t)
        if t>76.24:F=push(F,s_f1(t),cl((t-76.24)/.28),-1,0)
        return F
    if t<77.20:
        F=s_f1(t)
        if t>76.94:F=push(F,s_f2(t),cl((t-76.94)/.26),0,-1)
        return F
    if t<77.98:return s_f2(t)
    if t<78.62:
        F=s_x(t);tx(F,t,((78.00,'*'),),960,540,900*(1),W_) if 0 else None
        if t>78.40:
            n=9;p=W/n;o=F.copy();B=bars(F,t,0,off=(t-78.5)*60)
            for i in range(n+1):
                e=iqq(cl((t-78.40-.012*((i*4)%9))/.13));x0=int(max(0,(i-.5)*p-(t-78.5)*60*K+p/2*0));h=int(e*H);x1=int(min(W,(i+.5)*p-(t-78.5)*60*K))
                if x1>x0 and h>0:o[:h,x0:x1]=B[:h,x0:x1]
            F=o
        return F
    if t<79.80:return s_bars(t)
    if t<83.36:
        F=s_tv(t)
        return F
    if t<83.86:
        F=s_door(t)
        if t>83.58:F=push(F,s_step(t),cl((t-83.58)/.28),-1,0)
        return F
    if t<84.62:
        F=s_step(t)
        if t>84.34:F=push(F,s_wall(t),cl((t-84.34)/.28),-1,0)
        return F
    if t<85.94:
        F=s_wall(t)
        if t>85.50:
            r=1500*iq(85.50,86.06,t);q=np.hypot(X_/K-1290,Y_/K-520);m=cn((r-q)*K+.5,0,1)[...,None]*(1 if t>85.62 else 0);F=F*(1-m)+s_side(t)*m
        return F
    if t<86.68:
        F=s_side(t)
        if t<86.06:
            r=1500*iq(85.50,86.06,t);q=np.hypot(X_/K-1290,Y_/K-520);m=cn((r-q)*K+.5,0,1)[...,None];F=s_wall(t)*(1-m)+F*m
        if t>86.38:F=push(F,s_crowd(t),cl((t-86.38)/.30),-1,0)
        return F
    if t<87.72:
        F=s_crowd(t);tx(F,t,((86.62,'*'),(87.04,'*')),960,930,240,W_,1100)
        if t>87.30:
            u=cl((t-87.30)/.42);e=iqq(u);B=s_trio(t);tx(B,t,((87.46,'*',R_),),430,330,220,INK,720);a=e*math.pi;c=math.cos(a);P=F if c>0 else B;w=max(.004,abs(c));sh=.35*math.sin(a);y=X_[0];zz=1+.0
            M=cv2.getPerspectiveTransform(A((0,0),(W,0),(W,H),(0,H)),(lambda s,k:A((W/2-W/2*s,k*H*(1 if c>0 else -1)*.0+k*H),(W/2+W/2*s,-k*H),(W/2+W/2*s,H+k*H),(W/2-W/2*s,H-k*H)))(w,.16*math.sin(a)*(1 if c>0 else -1)));F=cv2.warpPerspective(P,M,(W,H),flags=1,borderMode=0,borderValue=(.70,.70,.70))*(1-sh)
        return F
    F=s_trio(t) if t<89.6 else white()
    if t<88.95 or True:
        if t<89.6:
            tx(F,t,((87.46,'*',R_),),430,330,220,INK,720);tx(F,t,((88.20,'*',INK),),430,590,215,INK,640)
    if t>=88.90:F=compose_end(F,t)
    if 88.90<=t<91.6:
        o=1-io(91.3,91.55,t);(tx(F,t,((88.92,'*'),(89.24,'*')),362,945,205,R_,610),tx(F,t,((89.54,'*'),),1410,945,215,W_,700)) if o>.99 else None
    if t>92.85:F=F*(1-io(92.85,93.62,t))
    return F
def frame(i):
    t=T0+i/FPS;F=film(t);F=F if F.flags.writeable else F.copy()
    if t<89.4:logo(F,1772,1040,36,.80*cl((t-45.7)/.3)*(1-io(88.9,89.3,t)))
    return post(F,i)
if __name__=='__main__':
    c=sys.argv[1]
    if c=='s':
        o=[]
        for s in sys.argv[3:]:
            t=float(s);x=frame(round((t-T0)*FPS));x=cv2.resize(x,(800,450),interpolation=3);cv2.putText(x,s,(6,20),0,.6,(0,150,0),2);o.append(x)
        cv2.imwrite(sys.argv[2],np.hstack(o))
    else:
        import subprocess;a,b=int(sys.argv[2]),min(int(sys.argv[3]),N);out=f'pl/r/p{a:04d}.mp4';p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30000/1001','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','11','-threads','1',out+'.t.mp4'],stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(frame(i).tobytes())
        p.stdin.close();p.wait();os.replace(out+'.t.mp4',out)
