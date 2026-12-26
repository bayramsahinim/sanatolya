"v3: the same film, nothing ever stands still, and every scene leaves through something that is in it"
import sys;sys.path[:0]=['ak3']
_b=open('ak/movie.py').read();exec(_b[:_b.rindex("if __name__")])
import src,json
L=json.load(open('ak/words.json'))
ZA,ZB,N=25.10,27.88,775;EC=[];_b=_b.replace('.012*(t-23)','.030*(t-23)');exec(_b[_b.index('def pan('):_b.index('def tri(')]);exec(_b[_b.index('def tri('):].split('\ndef ')[0].replace('min(t,26.8)','min(t,26.6)'))
FT=[0.]
@lru_cache(10)
def spq(x):
    if x%1==0:return spr(int(x))
    p=f'ak3/in/{x:.3f}'
    if not os.path.exists(p+'.png'):MISS.add(x);return spr(int(round(x)))
    g=cv2.imread(p+'.jpg').astype(f32)@f32([.18,.50,.32])/255;return np.dstack([g,cv2.imread(p+'.png',0).astype(f32)/255])
MISS=set()
_npy=npy
def npy(k):return npyh(k) if k=='h1' else _npy(k)
def act(F,k,i,s,u,v,x,y,fl=0,slow=0,**kw):
    q=spq(src.q8(src.pos(k,FT[0]))).copy();lo,hi,g=GRD[k];l=np.clip((q[...,0]-lo)/(hi-lo),0,1)**g;q[...,0]=l*.6+.4*l*l*(3-2*l)
    if fl:e=np.arange(1440)/2.;q[...,1]*=np.clip(np.minimum(e,720-e)/fl,0,1)[None]
    z=C.z*s/2;put(F,q,A([[z,0,C.z*(x-u*s)+C.x],[0,z,C.z*(y-v*s)+C.y]]),**kw)
# ---------------------------------------------------------------- small living things
def poly(F,P,col,op=1.,wid=None):
    "anti-aliased shapes in world coordinates"
    m=np.zeros((H,W),np.uint8)
    for p in P:
        q=np.int32(np.round((A(p,dtype=float)*C.z+[C.x,C.y])*16))
        if wid is None:cv2.fillPoly(m,[q],255,cv2.LINE_AA,4)
        else:cv2.polylines(m,[q],False,255,max(1,int(round(wid*C.z))),cv2.LINE_AA,4)
    lay(F,col,m.astype(f32)/255*op)
def birds(F,t,t0,x0,y0,vx,vy,n,seed,col=BLK,sz=1.):
    "a flock goes up"
    q=t-t0
    if q<=0 or q>4:return
    r=np.random.default_rng(seed);P=[]
    for i in range(n):
        a,b,s,ph,k=r.uniform(-260,260),r.uniform(-90,90),r.uniform(12,27)*sz,r.uniform(0,6),r.uniform(.8,1.25)
        x=x0+a*(.45+.35*q)+vx*k*q;y=y0+b*(.5+.3*q)+vy*k*q-30*math.sin(q*2+ph);f=math.sin(q*15*k+ph);w=s*(.9+.25*abs(f));u=-s*.75*f;o=s*.16
        L_=[(x-w*1.5,y+u),(x-w*.7,y+u*.55-s*.22),(x,y-o),(x+w*.7,y+u*.55-s*.22),(x+w*1.5,y+u),(x+w*.7,y+u*.45+o*.5-s*.08),(x+s*.10,y+o*1.5),(x-w*.7,y+u*.45+o*.5-s*.08)];P.append(L_)
    poly(F,P,col,cl(q/.10))
def puff(F,k,x,y,s,g=1.,op=1.,fx=1,fy=1,tone=(.96,.98,1.),lift=0.):
    q=npy3(k);h,w=q.shape[:2];z=C.z*s;M=A([[z*fx,0,(x-fx*w/2*s)*C.z+C.x],[0,z*fy,(y-fy*h/2*s)*C.z+C.y]]);r=warp(q,M)
    if r is None:return
    r,S=r;a=(np.clip(r[...,1],0,1)*op)[...,None];F[S]=F[S]*(1-a)+a*np.clip(r[...,0]*g+lift,0,1.05)[...,None]*A(tone,f32)
@lru_cache(None)
def npyh(k):return np.load('ak3/h1n.npy').astype(f32)
@lru_cache(None)
def npy3(k):return np.load(f'ak3/{k}.npy').astype(f32)
def spark(F,x,y,r,k):
    if k<=0:return
    X,Y=np.abs(wx()-x),np.abs(wy()-y);d=np.hypot(X,Y);f=np.exp(-d/(r*.22))+.9*np.exp(-Y/(r*.035))*np.exp(-X/r)+.6*np.exp(-X/(r*.035))*np.exp(-Y/(r*.62));F+=(f*k*1.25)[...,None]
def night(F,t,mx,my,mr,op=1.):
    "real sky: stars that twinkle, a real moon with its light around it"
    y=(gy_/H);S=np.dstack([.105-.055*(1-y),.082-.050*(1-y),.082-.052*(1-y)]).astype(f32)
    r=np.random.default_rng(4);N_=230;X,Y,B_,P_=r.uniform(-300,2300,N_),r.uniform(-500,1000,N_),r.uniform(.25,1,N_)**2,r.uniform(0,6.3,N_);z=.55+.45*C.z
    for a,b,c,p in zip(X,Y,B_,P_):
        sx,sy=(a-960)*z+960+C.x*.22,(b-540)*z+540+C.y*.22
        if not(4<sx<W-5 and 4<sy<H-5):continue
        o=c*(.62+.38*math.sin(t*5.5+p));R=1.0+1.5*c;i,j=int(sx),int(sy);yy,xx=np.mgrid[j-4:j+5,i-4:i+5];S[j-4:j+5,i-4:i+5]+=(o*1.05*np.exp(-((xx-sx)**2+(yy-sy)**2)/(R*R)))[...,None].astype(f32)
    q=(t-10.95)/.42                                                                # one star falls
    if 0<q<1:
        x0,y0=1905-560*q,60+250*q;d=np.abs((wx()-x0)*.408+(wy()-y0)*.913);l=((wx()-x0)*.913-(wy()-y0)*.408);S+=(np.exp(-d/2.0)*np.exp(-np.clip(l,0,None)/120)*(l>-3)*math.sin(math.pi*q)*1.1)[...,None]
    d=np.hypot(wx()-mx,wy()-my);S+=((np.exp(-np.clip(d-mr,0,None)/(mr*.16))*.30+np.exp(-np.clip(d-mr,0,None)/(mr*.62))*.17))[...,None]*A([1.,.97,.93],f32)
    s=2*mr/1000;g=warp(npy3('moon'),mat(mx,my,s,s,-.25,1000,1000))
    if g:
        g,Q=g;a=np.clip(g[...,1],0,1)[...,None];v=np.clip((g[...,0]-.20)/.62,0,1.15);dd=np.clip(d[Q]/mr,0,1);v=(.20+.86*v**1.25)*(1-.30*dd**5);S[Q]=S[Q]*(1-a)+a*v[...,None]*A([.96,.985,1.],f32)
    F[:]=F*(1-op)+S*op
def zzz(F,t,t0,x,y,s=1.):
    for i in range(9):
        q=t-t0-i*.44
        if not 0<q<1.9:continue
        w=word('z',True,520);k=(26+48*q)*s/(w['w']-2*w['P']);stamp(F,w['c'],mat(x+(70*q+16*math.sin(q*4+i))*s,y-150*q*s,k,k,.18*math.sin(q*3+i),w['w'],w['h']),WHT,cl(q/.2)*cl((1.9-q)/.6)*.95)
# ---------------------------------------------------------------- 3. the street, which stands on a plate
def street3(t):
    F=s3base(t);birds(F,t,6.10,1130,330,330,-150,11,5);return F
def s3base(t):
    F=room();sr=300*eo(6.02,6.5,t)
    if sr>0:sun(F,960,mix(900,400,eo(6.02,6.7,t)),sr*(1+.04*bt(t)))
    if t>6.02:
        r=spring(t-6.08,1.6,8.);w=word(L[14],False,900);s=1380./(w['w']-60);y=mix(900,232,min(1.05,r))
        for i in range(16,0,-2):stamp(F,w['m'],mat(960+.6*i,y+i,s,s,0,w['w'],w['h']),RED*.55)
        stamp(F,w['c'],mat(960,y,s,s,0,w['w'],w['h']),BLK)
    street(F,t,CAM(min(t,7.2))+40*max(0,t-7.2),rowrise(5.89,.03,.3)(t))
    if t>5.9:act(F,'C',0,1.10,265,540,mix(-100,1050,(t-5.9)/1.25),GY+26)
    return F
PL_=(1236.,540.,402.);RI=.80;Z0=3.5
BT=((7.36,.55,-.10,.40),(7.68,-.42,.42,.40),(8.02,.30,.62,.42),(8.28,-.55,-.30,.44),(8.50,.02,-.05,.62))
def eaten(t):
    "bites out of the picture on the plate; radius 1 is the edge of the picture"
    m=np.ones((H,W),f32);x,y=(wx()-PL_[0])/(PL_[2]*RI),(wy()-PL_[1])/(PL_[2]*RI)
    for t0,a,b,r in BT:
        if t<t0:continue
        k=eo(t0,t0+.09,t)*r*1.25
        for an in np.linspace(0,2*math.pi,10)[:-1]:m=np.minimum(m,np.clip((np.hypot(x-a-math.cos(an)*k*.72,y-b-math.sin(an)*k*.72)-k*.44)*PL_[2]*RI*C.z+.5,0,1))
        m=np.minimum(m,np.clip((np.hypot(x-a,y-b)-k*.80)*PL_[2]*RI*C.z+.5,0,1))
    return m
def jab(t):return max([math.exp(-((t-b[0])/.055)**2) for b in BT]+[0.])
def dine(t):
    "the camera comes back: the whole street lies on his plate"
    u=eo(6.88,7.42,t);u=ss(6.86,7.40,t)*.5+.5*u;u=1. if t>7.42 else u;Z=math.exp(math.log(Z0)*(1-u));px,py,r=PL_;sx,sy=mix(960,px,u),540.;look(Z,px,py,sx,sy);F=room();out=ei(9.22,9.60,t);j=jab(t)
    sh=disc(px+10,py+26,r*1.03,44);F*=(1-.34*sh)[...,None];sun(F,px,py,r*(1+.03*bt(t)*(t>8.6)))
    for q,w,c in((.955,5,1.),(.86,2.2,.8)):m=ring(px,py,r*q,w)*c;F[:]=F*(1-m[...,None])+m[...,None]*WHT
    ri=r*RI;inn=np.clip((np.hypot(wx()-px,wy()-py)-ri)*-C.z+.5,0,1)
    if t<8.7:
        sv=(C.z,C.x,C.y);look(Z/Z0,960,540,sx,sy);I=street3(t);C.z,C.x,C.y=sv;m=inn*(eaten(t) if t>7.3 else 1.);sd=inn-m
        if t>7.3:F*=(1-.22*np.clip(cv2.GaussianBlur(m,(0,0),9)-m,0,1)*inn)[...,None]
        F=F*(1-m[...,None])+I*m[...,None]
    k=ring(px,py,ri,3.2);F=F*(1-k[...,None])+k[...,None]*WHT
    b=[q for q in BT if t>=q[0]-.12];tx,ty=(b[-1][1]*ri*.35,b[-1][2]*ri*.5) if b else (0,0)
    cutl(F,once('fork',forkim),735+j*(95+tx*.5)-1100*out,570+j*ty,-.05+.16*j);cutl(F,once('knife',knifeim),1742-j*46+800*out,570+26*math.sin(t*20)*j,.05-.08*j)
    g=np.random.default_rng(8)
    for t0,a,b_,rr in BT:                                                            # splinters of the houses
        for i in range(12):
            an,v,s,w_=g.uniform(-3,-.1),g.uniform(260,820),g.uniform(7,20),g.uniform(-9,9);q=t-t0
            if not 0<q<1.0:continue
            x,y=px+a*ri+math.cos(an)*v*q,py+b_*ri+math.sin(an)*v*q+1500*q*q;c,n=math.cos(w_*q+i),math.sin(w_*q+i);poly(F,[[(x+(c*X-n*Y)*s,y+(n*X+c*Y)*s) for X,Y in((-1,-.35),(.8,-.5),(1,.3),(-.7,.45))]],BLK if i%3 else RED)
    look();return F
def dinew(F,t):
    if t>6.98:write(F,L[15],345,395,520,t,7.10,9.12,col=BLK,script=True,mode='write',depth=0)
    line(F,[(L[12],8.02),(L[8],8.28)],345,600,330,t,9.12)
    if t>=8.64:write(F,L[14],PL_[0],545,700,t,8.64,9.36,col=WHT,side=BLK,depth=15)
# ---------------------------------------------------------------- 4. the plate is the moon, and he sleeps on a cloud in front of it
MO=(1060.,372.,318.);ZM=1.36
def cam4(t):u=ss(10.52,11.22,t);z=mix(ZM,1,u);return z,mix(1060-ZM*1060,0,u),mix(520-ZM*372,0,u)
HD=168.
def bed(F,t,x,y,back):
    b=6*math.sin((t-9)*1.9);d=-9*(t-10)
    if back:puff(F,'cl2',x-330+d*.6,y+18+b,.92,.86,.95);puff(F,'cl2',x+330+d*.6,y+30+b,.86,.80,.95,fx=-1)
    else:puff(F,'cl0',x-20+d,y+104+b,.62,1.0,1.);puff(F,'cl2',x-290+d*1.3,y+66+b,.80,1.02,1.);puff(F,'cl2',x+300+d*1.3,y+74+b,.84,.98,1.,fx=-1)
def s4x(t):
    n=ss(9.40,9.84,t);mx,my,mr=MO;c4=cam4(t);look(*c4[:1],0,0,c4[1],c4[2]);C.z,C.x,C.y=c4
    F=full(NITE);night(F,t,mx,my,mr)
    e=1-(1-cl((t-9.36)/.86))**3;X=mix(mx+1250,mx,e)                                # he floats in on his cloud, fast asleep
    puff(F,'cl1',330-26*(t-9.4),250,.80,.52,.75);puff(F,'cl2',1810-34*(t-9.4),560,.95,.48,.8)
    if t>9.36:
        bed(F,t,X,560,True);P=npy('P5');s=.50*(1+.006*math.sin((t-9.4)*2.6));bo=6*math.sin((t-9)*1.9);z=C.z*s;q=warp(P,A([[z,0,(X-600*s)*C.z+C.x],[0,z,(606+bo-1064*s)*C.z+C.y]]))
        if q:
            q,S=q;a=np.clip(q[...,1],0,1)[...,None];c=np.clip(q[...,2],0,1)[...,None];v=q[...,0][...,None];F[S]=F[S]*(1-a)+a*(v*(1-c)*A([.97,.985,1.],f32)+c*np.clip(v*1.9+.10,0,1.1)*RED)
        bed(F,t,X,560,False);zzz(F,t,10.0,X+135,190)
    puff(F,'cl1',1560-70*(t-9.4),770,1.05,.60,.85*(1-ss(10.6,11,t)),fx=-1)
    look()
    if n<1:                                                                        # the plate itself turns into it
        global PL_
        o_=PL_;px,py=mix(PL_[0],C0(c4,mx,1),n),mix(PL_[1],C0(c4,my,2),n);r=mix(PL_[2],mr*ZM,n);PL_=(px,py,r);P=dine(t);PL_=o_;look();d=np.hypot(gx_-px,gy_-py);m=np.clip(r-d+.5,0,1)
        # colour of the plate cools down over the surface of the moon
        B=full(NITE);sv=(C.z,C.x,C.y);C.z=ZM*r/(mr*ZM);C.x=px-C.z*mx;C.y=py-C.z*my;night(B,t,mx,my,mr);C.z,C.x,C.y=sv;k=ss(9.42,9.70,t);dk=ss(9.40,9.74,t)
        lum_=B.mean(2)[...,None];red_=np.clip(.55+.75*lum_,0,1.2)*RED;I=P*(1-k)+(red_*(1-ss(9.56,9.84,t))+B*ss(9.56,9.84,t))*k;O=P*(1-dk)+B*dk;Q=O*(1-m[...,None])+I*m[...,None];w=ss(9.60,9.84,t);F=Q*(1-w)+F*w
        if t>9.36 and w<1:pass
    return F
def C0(c,v,i):return c[0]*v+c[i]
KEEP=(2,1)
def s4n3(t):
    F=s4x(t);up_=eo(10.62,11.26,t);cam=300+26*(t-10.7)
    if up_>0:
        o=(1-up_)*640+HD;C.y+=o;street_n(F,t,cam);C.y-=o
        birds(F,t,11.28,1500,470,-260,-120,6,9,col=A([.02,.02,.02],f32),sz=.8)
    line(F,[(L[16],9.52)],250,240,140,t,12.96,col=WHT)
    if t>=9.88:
        f=ImageFont.truetype(KAU,520);T=L[17];L_=f.getlength(T);W_=440.;x0=95.
        for i,c in enumerate(T):
            q=t-9.90-.075*i
            if q<=0:continue
            w=word(c,True);s=W_/L_;yy=f.getbbox(c);x=x0+(f.getlength(T[:i])*1.10+(yy[0]+yy[2])/2)*s;sl=ss(.35,1.3,q);bx=(yy[1]+yy[3])/2*s
            stamp(F,w['m'],mat(x,300+bx+16*sl*math.sin(t*1.7+i*.8),s,s,.16*sl*math.sin(t*1.1+i*1.3),w['w'],w['h']),WHT,cl(q/.08)*(1-ss(12.96,13.08,t)))
    line(F,[(L[12],10.80),(L[8],11.02)],1640,330,290,t,12.96,col=WHT)
    if t<13.2:red(F,L[14],900,908,900,t,11.25,12.98,depth=15)
    return F
def street_n(F,t,cam):
    street(F,t,cam,dark=.70,win=11.55)
    x,y=winp(t,cam);s=HS;hw,hh=34*3*s/2,62*3*s/2;lw=1.-ss(13.3,13.5,t)             # the last light stays on: that is where we go
    q=np.clip(np.minimum(hw-np.abs(wx()-x),hh-np.abs(wy()-y))/2+.5,0,1)*(np.abs(wx()-x)>2.5)*(np.abs(wy()-y-hh*.1)>2.5);F[:]=F*(1-q[...,None])+q[...,None]*A([.86,.95,1.],f32);F+=(np.exp(-(((wx()-x)/120)**2+((wy()-y)/130)**2))*.20)[...,None]*A([.85,.93,1.],f32)
def winp(t,cam):s=HS;return ROW[2][1]-cam+(258+17)*3*s,GY-1080*s+34+(58+31)*3*s
def through_window(t):
    a,b=12.94,13.44;u=cl((t-a)/(b-a));u=u*u*(3-2*u);u=u**1.2;Zm=19.;z=math.exp(math.log(Zm)*u);cam=300+26*(t-10.7);px,py=winp(t,cam);py+=HD;cx,cy=mix(px,960,u),mix(py,540,u);hw,hh=34*3*HS/2,62*3*HS/2
    F=s4n3z(t,z,px,py,cx,cy);look(z/Zm,960,540,cx,cy);I=s5(t);look();gw=1+1.3*u**3
    m=np.clip((hw*z*gw-np.abs(gx_-cx))/(1.5+z*.4)+.5,0,1)*np.clip((hh*z-np.abs(gy_-cy))/(1.5+z*.4)+.5,0,1)*ss(.03,.30,u);bars=np.clip(2.5*z-np.abs(gx_-cx),0,1)+np.clip(2.5*z-np.abs(gy_-cy-hh*.1*z),0,1);m=m*(1-np.clip(bars,0,1)*(1-ss(.35,.8,u)))
    return F*(1-m[...,None])+I*m[...,None]
def s4n3z(t,z,px,py,cx,cy):
    "the night picture, enlarged about the window"
    if z<1.001:return s4n3(t)
    F=s4n3(t);r=cv2.warpAffine(F.astype(f32),f32([[z,0,cx-z*px],[0,z,cy-z*py]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);return r
# ---------------------------------------------------------------- 5. the road goes by
def poles(F,t,v=1.):
    hy=430.;P=[];Q=[];n0=t*2.0*v
    for i in range(1,16):
        z=i*1.25-(n0%1.25)+.30;d=1/z
        if d>2.6:continue
        x=1180-150*d+60+1180*d;y=hy+650*d;h=860*d;w=13*d;P.append((z,x,y,h,w))
    for z,x,y,h,w in reversed(P):
        o=cl((9.5-z)/3)
        if o<=0:continue
        poly(F,[[(x-w,y),(x+w,y),(x+w*.7,y-h),(x-w*.7,y-h)],[(x-h*.17,y-h*.93),(x+h*.17,y-h*.93),(x+h*.17,y-h*.90),(x-h*.17,y-h*.90)]]+[[(x+k*h-w*.35,y-h*.97),(x+k*h+w*.35,y-h*.97),(x+k*h+w*.35,y-h*.92),(x+k*h-w*.35,y-h*.92)] for k in(-.15,-.06,.06,.15)],BLK,o)
    for k in(-.15,.15):
        L_=[]
        for (z,x,y,h,w),(z2,x2,y2,h2,w2) in zip(P[:-1],P[1:]):
            for u in np.linspace(0,1,9)[:-1]:zz=z+(z2-z)*u;d=1/zz;L_.append((1180-150*d+60+1180*d+k*860*d,hy+650*d-860*d*.97+860*d*.10*4*u*(1-u)))
        if len(L_)>2:poly(F,[L_],BLK,.8,2.2)
def man5(t):u=cl((t-13.2)/2.0);return mix(1.55,2.3,u**1.5),1180-60*u,mix(790,985,u**1.5)
def s5(t):
    F=room();sun(F,1180,430,250*(1+.05*bt(t)));m=wy()>430;F[m]=room()[m];puff(F,'cl1',330-20*(t-13),150,.55,.35,.35,lift=.66,tone=(1,1,1));road(F,t);poles(F,t);birds(F,t,13.30,1420,300,-300,-60,7,12)
    s,x,y=man5(t);act(F,'G',0,s,342,452,x,y)
    if C.z==1. and t<14.80:words5(F,t)
    return F
def walk_into(t):
    "he walks right into the camera: his black hoodie fills the frame, and we come out on the other side"
    if t<15.02:
        u=cl((t-14.78)/.24);u=u*u;z=math.exp(math.log(15.)*u);s,x,y=man5(t);px,py=x+(354-342)*s,y+(292-452)*s;look(z,px,py,mix(px,960,u),mix(py,540,u));F=s5(t);look();k=ss(.60,1.,u);F=F*(1-k)+BLK*k
        if t<14.98:words5w(F,t)
        return F
    u=1-(1-cl((t-15.02)/.26))**2.6;z=mix(3.4,1.,u);look(z,1500,900,mix(960,1500,u),mix(540,900,u));F=s6(t);look();k=1-ss(15.02,15.09,t);return F*(1-k)+BLK*k
def words5w(F,t):
    k=ss(14.86,14.96,t);words5(F,t) if k<=0 else line(F,[(L[10],14.46),(L[11],14.72)],340,715,500,t,15.10,col=BLK*(1-k)+WHT*k)
# ---------------------------------------------------------------- 6. through the diamond in his ear
EAR={}
def ear(t):
    "where the stone on the left of the picture is"
    x=src.pos('D2',t);i=int(x);f=x-i;P=json_ear();p=lambda j:P[str(min(3471,max(3443,j)))];a,b=p(i),p(i+1);u,v=a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f;return 1926+(u-720)*2.10,1082+(v-540)*2.10
def json_ear():
    def f():
        import json;return json.load(open('ak3/ear.json'))
    return once('ear',f)
def s6x(t):
    F=s6(t)
    if t>15.95:x,y=ear(t);spark(F,x,y,90+260*cl((t-15.95)/.3),cl((t-15.95)/.22))
    return F
def diamond(t):
    a,b=16.16,16.62;u=cl((t-a)/(b-a));u=u*u*(3-2*u);Zm=14.;z=math.exp(math.log(Zm)*u**1.25);px,py=ear(t);cx,cy=mix(px,960,u),mix(py,540,u);look(z,px,py,cx,cy);F=s6(t);spark(F,px,py,(350)/max(1,z**.5),1.);zi=mix(2.3,1,u**.7);look(zi,mix(1330,960,u),mix(500,540,u),cx,cy);I=s7(t);look()
    R=2600*u**2.1+6;X,Y=np.abs(gx_-cx)/1.25,np.abs(gy_-cy);p=.50+.45*u;g=(X+1e-3)**p+(Y+1e-3)**p;q=(R**p-g)/(p*np.maximum(X+Y,1)**(p-1));m=np.clip(q/2+.5,0,1);e=np.exp(-(q/ (7+16*u))**2)*(1-ss(.75,1,u));F=F*(1-m[...,None])+I*m[...,None];e2=np.exp(-((q+14*u)/(3+9*u))**2)*(1-ss(.70,.95,u))*ss(.02,.12,u);F=F*(1-e2[...,None])+e2[...,None]*RED*1.05;return F+e[...,None]*.5
CHN=[(700,770),(708,900),(745,1010),(800,1034),(880,980),(945,850),(1000,690)]
def s7(t):
    F=room();s=mix(.655,.755,cl((t-16.2)/3.6));sun(F,1370-8*(t-16.4),520,370*(1+.05*bt(t)));c=bites(t) if t>17.3 else None;puff(F,'cl1',300+22*(t-16.4),150,.50,.35,.30,lift=.66,tone=(1,1,1));birds(F,t,18.86,560,360,260,-190,9,31)
    if t<18.86:red(F,L[14],545,440,980,t,16.42,18.80,depth=18,cut=c)
    if 17.3<t<18.9:
        g=np.random.default_rng(8)
        for t0,x,y in((17.35,150,370),(17.62,950,350),(17.98,480,570),(18.30,735,360)):
            for j in range(16):
                a,v,r=g.uniform(-2.8,-.3),g.uniform(250,800),g.uniform(5,16);q=t-t0
                if 0<q<1.1:lay(F,RED if j%3 else BLK,disc(x+math.cos(a)*v*q,y+math.sin(a)*v*q+1500*q*q,r))
    X,Y=1450-10*(t-16.4),1096;P=npy('P1');q=np.zeros((H,W),f32);h=warp(P[...,1],A([[s*C.z,0,(X+34-850*s)*C.z+C.x],[0,s*C.z,(Y+20-1500*s)*C.z+C.y]]))
    if h:q[h[1]]=h[0]
    q=cv2.resize(G(cv2.resize(q,(W//4,H//4)),7),(W,H));F*=(1-.34*np.clip(q,0,1))[...,None]
    foto(F,'P1',s,850,1500,X,Y)
    for i,b in enumerate(np.arange(16.67,19.7,.3203)):
        u,v=CHN[(i*3)%7];spark(F,X+(u-850)*s,Y+(v-1500)*s,62,math.exp(-max(0,t-b)*7)*cl((t-b+.05)/.05)*.85)
    if C.z==1. or t>16.62:
        line(F,[(L[15],17.35)],400,800,430,t,18.80);line(F,[(L[12],18.36),(L[8],18.58)],830,810,280,t,18.80)
    if t>18.86:blk(F,L[14],545,500,980,t,18.90,19.62,depth=16)
    return F
def s8(t):
    F=full(NITE);night(F,t+3,1400,420,345);puff(F,'cl1',420-24*(t-19.6),200,.72,.50,.7);puff(F,'cl0',980-46*(t-19.6),930,.95,.62,.9);puff(F,'cl2',1790-30*(t-19.6),640,.9,.6,.85)
    act(F,'E1',0,2.0,372,540,1360,1082,fl=30);puff(F,'cl2',250-70*(t-19.6)+300,1010,1.25,.72,.8,fx=-1);q=t-20.12
    line(F,[(L[16],19.80)],330,300,150,t,21.44,col=WHT)
    if q>0:write(F,L[17],480,520+10*math.sin(t*2),700,t,20.15,21.44,col=WHT,script=True,mode='write',depth=0,ang=-.10*ss(0,1.2,q))
    zzz(F,t,20.45,800,330,.9);line(F,[(L[12],20.92),(L[8],21.18)],470,780,330,t,21.44,col=WHT);return F
def s9(t):
    F=room();sun(F,960,470,390*eo(21.5,21.95,t)*(1+.05*bt(t)));puff(F,'cl1',330-22*(t-21.4),170,.62,.35,.32,lift=.66,tone=(1,1,1));puff(F,'cl2',1640-26*(t-21.4),230,.62,.35,.32,lift=.66,tone=(1,1,1));birds(F,t,21.56,480,330,330,-70,12,21);birds(F,t,22.5,1500,360,-330,-90,9,17)
    street(F,t,560+70*(t-21.5),rowrise(21.42,.03)(t));act(F,'F',0,1.80*(1+.025*(t-21.5)),366,540,960,1084)
    if t<23.5:red(F,L[14],960,790,1500,t,21.52,23.34,depth=18)
    return F
def s2(t):
    F=room();u=ss(4.20,4.60,t);z=math.exp(math.log(5.0)*u);s=1.86*z;hx,hy=mix(1290,1330,u),mix(150,430,u);w=ss(.80,.90,u)
    if w<1:act(F,'A',0,s,336,78,hx,hy)
    if w>0:Q=F.copy() if w<1 else F;Q=room();act(Q,'B',0,2.12*mix(.80,1,ss(.78,1,u)),390,540,1330,1082,fl=30);F=F*(1-w)+Q*w
    line(F,[(L[7],3.30),(L[8],3.72)],420,300,560,t,4.36);red(F,L[9],450,600,760,t,4.00,4.52,depth=16)
    line(F,[(L[10],4.50),(L[11],4.62)],420,270,600,t,6.0);blk(F,L[13],480,540,860,t,4.88,5.95,depth=13);line(F,[(L[12],5.40),(L[8],5.72)],290,800,330,t,6.0)
    return F
# ---------------------------------------------------------------- 7. it was all in his glasses
LL=np.array([(1032,527),(1075,526),(1120,534),(1172,546),(1196,558),(1205,585),(1200,622),(1186,668),(1172,704),(1155,722),(1120,730),(1075,729),(1044,718),(1033,690),(1027,620),(1027,550)],float)
LR=np.array([(1275,567),(1318,577),(1375,594),(1399,610),(1401,635),(1390,680),(1372,735),(1359,752),(1325,754),(1306,742),(1285,706),(1266,670),(1257,622),(1262,588)],float)
W1=(PX+1115*PS,PY+628*PS);SET=1.22;SC=(1420.,430.)
CUTS=((25.96,20.50),(26.28,13.90),(26.60,10.40),(26.92,7.98))                    # the film runs back, one scene to every half beat
@lru_cache(12)
def old(n):
    c=cv2.VideoCapture('/home/user/sanatolya/output/Akon_Ghetto_v3_16x9.mp4');c.set(cv2.CAP_PROP_POS_FRAMES,n);q,x=c.read();return x[:940].astype(f32)/255
def glass(F,P,I,sc,cx,cy,dim=1.,shine=0.):
    "a picture on a lens: sc = size of the picture, centred on the lens"
    m=np.zeros((H,W),np.uint8);q=np.stack([(PX+P[:,0]*PS)*C.z+C.x,(PY+P[:,1]*PS)*C.z+C.y],1);cv2.fillPoly(m,[np.int32(np.round(np.clip(q,-9000,9000)*16))],255,cv2.LINE_AA,4);m=m.astype(f32)/255
    h,w=I.shape[:2];J=I if sc>.5 else cv2.resize(I,(int(w*min(1,sc*1.6)),int(h*min(1,sc*1.6))),interpolation=cv2.INTER_AREA);k=J.shape[1]/w
    J=cv2.warpAffine(J,f32([[sc/k,0,cx-sc*w/2],[0,sc/k,cy-sc*h/2]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    r=max(2.,min(40.,7*C.z));e=cv2.resize(G(cv2.resize(m,(W//2,H//2),interpolation=3),r/2),(W,H));e=mix(1.,np.clip((e-.45)/.5,0,1),.60*dim)[...,None]        # darker towards the rim
    J=J*e*(1-.06*dim)
    if shine:
        d=((gx_-cx)*.80+(gy_-cy)*.60)/(C.z*100);J=J+(np.exp(-((d-shine)/.16)**2)*.55+np.exp(-((d-shine+.42)/.07)**2)*.35)[...,None]
    F[:]=F*(1-m[...,None])+J*m[...,None]
def sunset(t):
    F=full(RED);d=np.hypot(gx_-960,gy_-540);F*=(1.06-.22*np.clip(d/1150,0,1)**2)[...,None];return F
def his(t):
    F=room();P=npy('P4');M=A([[PS*C.z,0,PX*C.z+C.x],[0,PS*C.z,PY*C.z+C.y]]);q=warp(P,M)
    if q:c,S=q;w=warp(once('one4',lambda:np.pad(np.ones((1896,1896),f32),2)),M)[0][...,None];F[S]*=(c*w+1-w)
    return F
def glasses(t):
    e=1-(1-cl((t-ZA)/.80))**3;u=cl((t-27.36)/.50);u=u**2.3;L0=math.log(27.)
    z=math.exp(L0*(1-e))*SET**e*(1+.045*max(0,t-ZA-.6))*math.exp(math.log(17.)*u);sx,sy=mix(mix(960,SC[0],e*e),960,u),mix(mix(540,SC[1],e*e),540,u);look(z,*W1,sx,sy);F=his(t)
    if t<CUTS[0][0]:look();I=tri(t);sc=min(1.,.160*z);a=None
    else:
        a=[c for c in CUTS if t>=c[0]][-1];sc=.176*z
        I=old(int(round((a[1]+t-a[0])*FPS))) if t<27.24 else None
    if I is not None:look(z,*W1,sx,sy)
    r=ss(27.20,27.30,t)
    if I is None:I=sunset(t);sc=max(1.,sc)
    elif r>0:I=I*(1-r)+sunset(t)[:I.shape[0]]*r
    sh=mix(-1.6,1.9,cl((t-25.62)/.55)) if t<26.3 else mix(-1.6,1.9,cl((t-27.20)/.34)) if t>27.2 else 0.
    rx,ry=(PX+1332*PS)*z+C.x,(PY+660*PS)*z+C.y;glass(F,LR,I,sc*(.92 if t<27.2 else 1),rx,ry,cl(e*1.2-.2),sh);glass(F,LL,I,sc,*((PX+1115*PS)*z+C.x,(PY+628*PS)*z+C.y),cl(e*1.2-.2)*(1-u),sh)
    if t>27.2:                                                                    # red light on the white wall
        x,y=(PX+1115*PS)*z+C.x,(PY+628*PS)*z+C.y;F+=(np.exp(-np.hypot(gx_-x,gy_-y)/(150*z**.7))*.22*ss(27.2,27.34,t))[...,None]*RED
    k=ss(.80,1.,u)
    if k>0:F=F*(1-k)+sunset(t)*k
    zz,cx,cy=C.z,C.x,C.y;look();V=[(25.69,250,RED,BLK),(26.33,525,BLK,RED),(26.97,800,RED,BLK)]
    if t>25.6:
        if u<=0:
            for a_,y,c,d in V:write(F,L[14],430,y,680,t,a_,40.,col=c,side=d,depth=13)
        elif u<.75:                                                                 # they stay on the wall as we leave
            Q=once('w3',lambda:words3(V));b=z/(SET*(1+.045*(27.36-ZA-.6)));f=lambda X,p,q:cv2.warpAffine(X,f32([[b,0,sx-b*SC[0]],[0,b,sy-b*SC[1]]]),(W,H));m=f(Q[1],0,0)[...,None];F=F*(1-m)+f(Q[0],0,0)
    return F
def words3(V):
    "the three words as a layer of their own"
    a,b=full(A([0,0,0.])),full(A([1,1,1.]))
    for F in(a,b):
        for a_,y,c,d in V:write(F,L[14],430,y,680,30.,a_,40.,col=c,side=d,depth=13)
    m=np.clip(1-(b-a).mean(2),0,1);return a.astype(f32),m.astype(f32)
def last(t):
    "the red is the last thing left, and the name falls on it with the last stroke"
    h=t-ZB;look();F=sunset(t);m,px,py,r,w,hh=once('name',name);s=1240./w*(1+.017*h)*(1+.55*math.exp(-h*30)+.02*math.exp(-h*5)*math.sin(h*46));q=math.exp(-h*7);x0,y0=960+9*q*math.sin(h*71),540+13*q*math.sin(h*83+1)
    d=np.hypot(gx_-x0,gy_-y0);F+=(np.exp(-(d/(560+300*h))**2)*(.05+.40*math.exp(-h*5)))[...,None]*A([.55,.62,1.],f32)
    for v,wd,g in((2100,46,.75),(1350,18,.35)):R=80+v*h**.8;k=np.exp(-((d-R)/(wd*(1+h)))**2)*math.exp(-h*2.6)*g;F=F*(1-k[...,None])+k[...,None]*WHT
    look(1.+.05*h,960,540);birds(F,t,ZB-.02,820,690,250,-200,15,44,sz=1.35);birds(F,t,ZB+.05,1160,620,-250,-215,12,9,sz=1.1);look()
    g=np.random.default_rng(12)                                                   # dust thrown up by the stroke
    for i in range(70):
        an,v,z_,ph=g.uniform(0,6.28),g.uniform(150,1250),g.uniform(1.6,6.5),g.uniform(0,6);a=(1-math.exp(-h*3.2))/3.2;x=x0+math.cos(an)*(430+v*a*2.1);y=y0+math.sin(an)*(110+v*a*1.3)+26*h*h+5*math.sin(h*3+ph);o=cl(h/.05)*(1-ss(1.2,2.9,h+.1*ph))*.8
        if o>0 and -9<x<W+9 and -9<y<H+9:lay(F,WHT if i%3 else BLK,disc(x,y,z_)*o)
    M=mat(x0,y0,s,s,0,w,hh);sh=np.zeros((H,W),f32);c=warp(m,M)
    if c:sh[c[1]]=c[0]
    b=cv2.resize(G(cv2.resize(sh,(W//4,H//4),interpolation=3),6),(W,H));b=np.roll(b,(26,16),(0,1));F*=(1-.42*np.clip(b*1.4,0,1))[...,None]
    for n in range(11,0,-1):M2=M.copy();M2[:,2]+=[1.0*n,1.75*n];stamp(F,m,M2,BLK)
    stamp(F,m,M,WHT)
    k=sum(np.exp(-(((gx_-x0)+(gy_-y0)*.45-mix(-900,900,cl((h-a)/.62)))/60)**2)*g_ for a,g_ in((.62,1.),) if a<h<a+.62)      # one light runs over the letters
    if isinstance(k,np.ndarray):F=F+(sh*k)[...,None]*.0;F=F*(1-(sh*k*.75)[...,None])+(sh*k*.75)[...,None]*A([.25,.30,1.],f32)
    x,y=x0+(px-w/2)*s,y0+(py-hh/2)*s;u=[h-a for a in(.6406,1.2813,1.9219) if h>=a];p=math.exp(-u[-1]*7)*.8**(len(u)-1) if u else 0;fall=cl((h-.02)/.16)
    if h>.02:
        yy=mix(-60,y,fall**2)-46*abs(math.sin(max(0,h-.18)*11))*math.exp(-max(0,h-.18)*6)*(h>.18)
        for n in range(9,0,-1):lay(F,A([.02,.02,.02],f32),disc(x+n,yy+1.75*n,r*s*1.06*(1+.35*p)))
        lay(F,BLK,disc(x,yy,r*s*1.06*(1+.35*p)))
        for a in u:rr=np.hypot(gx_-x,gy_-y);k=np.exp(-((rr-r*s-330*a**.7)/7)**2)*math.exp(-a*3.4)*.6;F=F*(1-k[...,None])+k[...,None]*WHT
    return F
def film(t):
    look()
    if t<2.86:return s1(t)
    if t<3.36:
        F,I,d,u,z,cx,cy=nest(s1,s2,t,2.86,3.36,LENS[0],LENS[1],62,52,16.);m=np.clip((1-d)*8,0,1)*ss(.08,.45,u);F=F*(1-m[...,None])+I*m[...,None];words1(F,t) if t<3.05 else 0;return F
    if t<5.88:return s2(t)
    if t<6.14:
        k=ss(6.0,6.12,t);F=s2(t);street(F,t,CAM(t),rowrise(5.89,.03,.3)(t))
        return F if k<=0 else F*(1-k)+street3(t)*k
    if t<6.86:return street3(t)
    if t<9.40:F=dine(t);dinew(F,t);return F
    if t<12.94:
        F=s4n3(t)
        if t<9.5:dinew(F,t)
        return F
    if t<13.44:return through_window(t)
    if t<14.78:return s5(t)
    if t<15.28:F=walk_into(t);return F
    if t<16.16:return s6x(t)
    if t<16.62:return diamond(t)
    if t<19.62:return s7(t)
    if t<20.02:return blind(s7(t),s8(t),1-(1-cl((t-19.62)/.38))**3)
    if t<21.44:return s8(t)
    if t<21.74:return blind(s9(t),s8(t),1-ss(21.44,21.72,t))
    if t<23.2:return s9(t)
    if t<ZA:return tri(t)
    if t<ZB:return glasses(t)
    return last(t)
def frame(n):
    t=n/FPS;m=1;FT[0]=t
    for a,b,k in((0,.5,3),(2.9,3.38,12),(4.20,4.62,9),(5.88,6.0,8),(6.0,6.4,4),(6.86,7.42,8),(7.42,8.75,3),(9.2,9.6,3),(9.6,10.2,4),(10.5,11.24,4),(12.94,13.46,12),(13.46,14.78,3),(14.78,15.3,10),(16.16,16.64,10),(17.34,17.45,3),(19.62,20.02,6),(21.44,21.76,6),(23.24,23.48,8),(ZA,ZA+.8,10),(25.9,27.36,3),(27.36,ZB,12),(ZB,ZB+.4,5),(ZB+.4,31,2)):
        if a<=t<b:m=k
    F=sum(film(t+j/m/FPS*.55) for j in range(m))/m;b=1+.010*bt(t,9.);F=cv2.warpAffine(F.astype(f32),f32([[b,0,960*(1-b)],[0,b,540*(1-b)]]),(W,H),borderMode=cv2.BORDER_REPLICATE);mark(F,t);return post(F,n)
if __name__=='__main__':
    if sys.argv[1]=='s':
        for a in map(float,sys.argv[2:]):cv2.imwrite(f'ak3/st/{a:05.2f}.jpg',frame(int(round(a*FPS))),[1,92])
    else:
        a,b=int(sys.argv[2]),min(N,int(sys.argv[3]));p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -crf 13 -pix_fmt yuv420p ak3/r{a:04d}.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(a,b):p.stdin.write(frame(n).tobytes())
        p.stdin.close();p.wait()
    if MISS:print('missing',len(MISS),sorted(MISS)[:6])
