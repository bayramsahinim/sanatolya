"One minute. Every picture changes on the beat and every change is a movement of a car, of the camera or of the light"
import sys
_m=open('td/movie.py').read();_m=_m[:_m.index('def film(t):')].replace("((27.95,'evo',WHT,-1)","((27.95,'mus',WHT,-1)").replace("s,u,v=dict(evo=(.52,1164,705)","s,u,v=dict(mus=(.38,1200,700),evo=(.52,1164,705)").replace('rx=(.50,1188,760),z=(.46,1145,840)','rx=(.44,1188,760),z=(.41,1145,840)').replace('x0=1500 if d<0 else 420','x0=1470 if d<0 else 545')
_m=_m.replace('def whip(fa,fb,t,a,b,d=1,k=18)','def whip(fa,fb,t,a,b,d=1,k=40)')
_a=sys.argv;exec(_m)
N=1500;BE=.47244125;e11.BT=BE*np.arange(140);D3=20*4*BE;D2=48*BE;KN=lambda n:n*BE
_npy=npy
@lru_cache(None)
def npy(k):return np.load(f'td2/p/{k}.npy').astype(f32) if k in('tz','dr','mus') else _npy(k)
WH.update(mus=[(1200,899,139,171),(2037,746,57,132)],tz=[(1013,661,98,140),(1886,636,87,139)])
# ---------------------------------------------------------------- full pictures
def hand(t,a=1.):return a*(6*math.sin(t*13.1)+4*math.sin(t*23.7)),a*(5*math.sin(t*17.3)+4*math.sin(t*29.9))
def lay_full(x,s,u,v,sh=(0,0),dim=1.):
    "the picture point u,v is in the middle of the world"
    s*=C.z;M=f32([[s,0,960*C.z+C.x+sh[0]-u*s],[0,s,540*C.z+C.y+sh[1]-v*s]]);return cv2.warpAffine(x,M,(W,H),flags=cv2.INTER_LINEAR if s>.8 else cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT)*dim
@lru_cache(None)
def pic(k):return np.load(f'td2/p/{k}.npy').astype(f32)[...,:3].copy()
def pho(k,t,t0,z0=1.05,z1=.07,cx=.5,cy=.5,dx=0.,dy=0.,sh=.6,dim=1.):
    x=pic(k);h,w=x.shape[:2];q=t-t0;b=max(W/w,H/h);z=max(1.012,z0+z1*q+.022*bt(t,7.));s=b*z;u=min(max((cx+dx*q)*w,W/2/s),w-W/2/s);v=min(max((cy+dy*q)*h,H/2/s),h-H/2/s);return lay_full(x,s,u,v,hand(t,sh),dim),(s,u,v)
@lru_cache(5)
def nif(i):return cv2.imread(f'td2/ng/{i:05d}.jpg').astype(f32)/255
def ck(t,t0,f0,f1,path,z=1.04,sp=1.,cy=400,sh=1.,z1=0.):
    "a shot of the clip fills the screen; path = where the car is, so that it is always whole"
    f=min(f1,max(f0,f0+(t-t0)*29.97*sp));i=int(round(f));cx=float(np.interp(f,[p[0] for p in path],[p[1] for p in path]));z=z+z1*(t-t0)+.02*bt(t,7.);s=1080/800*z;g=W/2/s;v=min(max(cy,H/2/s),800-H/2/s);return lay_full(nif(i),s,min(max(cx,g),1920-g),v,hand(t,sh))
def strip(t,t0,f0,f1,sp=1.,h=800,dy=0,bg=WHT):
    "the whole width of the shot, torn out and laid on the white room"
    F=room() if bg is WHT else full(bg);f=min(f1,max(f0,f0+(t-t0)*29.97*sp));z=1.02+.02*bt(t,7.);I=lay_full(nif(int(round(f))),z,960,400-dy/z,hand(t,.7));n=once('tear',lambda:cv2.GaussianBlur(np.random.default_rng(5).normal(size=(1,W)).astype(f32),(0,0),9)[0]);n=n/np.abs(n).max()*9+once('tear2',lambda:cv2.GaussianBlur(np.random.default_rng(9).normal(size=(1,W)).astype(f32),(0,0),70)[0])*150+once('tear3',lambda:cv2.GaussianBlur(np.random.default_rng(7).normal(size=(1,W)).astype(f32),(0,0),1.6)[0])*6;y=wy()-540-dy+0*wx();m=np.clip((h/2-np.abs(y)+n[None]*np.sign(y))/2,0,1)[...,None];return F*(1-m)+I*m
def shade_top(F,k=.55,h=330):F*=(1-k*np.clip(1-wy()/h,0,1))[...,None];return F
def shade_bot(F,k=.55,h=330):F*=(1-k*np.clip(1-(1080-wy())/h,0,1))[...,None];return F
@lru_cache(None)
def kanh(txt,size=300):
    f=ImageFont.truetype(CJ,size);b=f.getbbox(txt,stroke_width=8);w,h=b[2]-b[0]+60,b[3]-b[1]+60;im=Image.new('L',(w,h));ImageDraw.Draw(im).text((30-b[0],30-b[1]),txt,font=f,fill=255,stroke_width=8,stroke_fill=255);m=A(im).astype(f32)/255;n=fbm(h,w,len(txt)+31,16);return m*np.clip((n-.20)*5,0,1)
def jp(F,txt,x,y,wid,t,t0,t1,col=RED,side=BLK,ang=0.):
    "Japanese, stamped like a seal, with an edge under it"
    if t<t0 or t>t1+.12:return
    m=kanh(txt);q=t-t0;s=wid/m.shape[1]*(1+.45*math.exp(-q*16)*math.cos(q*15));o=cl(q/.05+.3)*(1-ss(t1,t1+.12,t))
    for i in range(6,0,-1):stamp(F,m,mat(x+1.3*i,y+2.3*i,s,s,ang,m.shape[1],m.shape[0]),side,o)
    stamp(F,m,mat(x,y,s,s,ang,m.shape[1],m.shape[0]),col,o)
# ---------------------------------------------------------------- how one picture becomes the next
def mid(A_,B,k):return A_*(1-k)+B*k
def spin_(fa,fb,t,a,b,d=1,k=22):
    "the camera slides round with the car"
    A_,B=fa(t),fb(t);o=0;n=0
    for j in range(k):
        u=cl((t+j/k/FPS*.75-a)/(b-a));e=u*u*(3-2*u);e=e*e*(3-2*e)*.5+e*.5;I,an=(A_,-d*e*1.35) if e<.5 else (B,d*(1-e)*1.35);z=1+1.15*math.sin(math.pi*e);c,s=math.cos(an)*z,math.sin(an)*z;x=d*420*math.sin(2*math.pi*e)*.5;M=f32([[c,-s,0],[s,c,0]]);M[:,2]=A([960-x,540])-M[:,:2]@A([960,540]);o=o+cv2.warpAffine(I,M,(W,H),borderMode=cv2.BORDER_REFLECT)
    return o/k
def zoom_(fa,fb,t,a,b,px=960,py=540,k=20):
    "full throttle: through the middle of the picture into the next"
    A_,B=fa(t),fb(t);o=0
    for j in range(k):
        u=cl((t+j/k/FPS*.8-a)/(b-a));I,z=(A_,math.exp(1.5*(2*u)**2.4*.9)) if u<.5 else (B,1+1.3*(2-2*u)**2.6);x,y=(px,py) if u<.5 else (960,540);o=o+cv2.warpAffine(I,f32([[z,0,x*(1-z)],[0,z,y*(1-z)]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    g=math.exp(-((t-(a+b)/2)/.035)**2)*.30;return o/k+g
def whipv(fa,fb,t,a,b,d=1,k=36):
    A_,B=fa(t),fb(t);X=np.concatenate([A_,B] if d>0 else [B,A_],0);o=0
    for j in range(k):u=ss(a,b,t+j/k/FPS*.7);i=int((u if d>0 else 1-u)*H);o=o+X[i:i+H]
    return o/k
CW=dict(evo=(.80,1164,705,-1),mus=(.80,1240,740,-1),tz=(.86,1040,600,-1),dr=(.86,1230,560,1),rx=(.80,1188,760,1))
def carw(fa,fb,t,a,b,k='evo',y=640):
    "a car crosses the screen and pulls the next picture in behind it"
    s,u0,v0,d=CW[k];p=lambda e:(960-d*2000)+d*4000*cl((e-a)/(b-a)) if e<b else 960+d*2000.;x=p(t);A_,B=fa(t),fb(t);look();e=x-d*380;n=once('cwe',lambda:(fbm(H,8,71,128)[:,:1]-.5)*420);m=np.clip(d*(e+n-gx_)/150+.5,0,1)[...,None];F=A_*(1-m)+B*m
    q=lambda e_:(p(e_)-d*620,y+190);smoke(F,q,t,a,b,vx=-d*300,vy=-150,rate=70,size=760,life=.42,op=.95);o=0
    for j in range(15):
        G_=F.copy();xx=p(t+j/15/FPS*.6);shad(G_,xx,y+215,800,40,.6);foto(G_,k,s,u0,v0,xx,y,d*.035,phi=None);o=o+G_
    F=o/15;smoke(F,lambda e_:(p(e_)-d*420,y+215),t,a,b,vx=-d*200,vy=-60,rate=46,size=420,life=.35,op=.8,seed=5);return F
def sunw(fa,fb,t,a,b,x=960,y=540):
    "the sun rises and the next picture is behind it"
    A_=fa(t);u=cl((t-a)/(b-a));r=360*eo(0,.5,u);R=2300*ei(.42,1,u)
    if R<=r*.98:look();sun(A_,x,y,r);return A_
    B=fb(t);look();m=disc(x,y,R,10)[...,None];sun(A_,x,y,max(r,R*1.0+90*(1-u)));return A_*(1-m)+B*m
def lnest(fa,fb,t,a,b,x,y,rx=46,ry=40,Zm=26.,red_=False):
    "into the light of a lamp"
    F,I,d,u,z,cx,cy=nest(fa,fb,t,a,b,x,y,rx,ry,Zm);m=np.clip((1-d)*5,0,1)*ss(.08,.45,u);F=F*(1-m[...,None])+I*m[...,None]
    if red_:k=np.exp(-((d-1)/.10)**2)*(1-ss(.85,1,u))*.9;return F*(1-k[...,None])+k[...,None]*RED*1.15
    g=np.exp(-np.clip(d-.25,0,None)**2*1.1)*(1-ss(.35,.95,u))+np.exp(-((d-1)/.16)**2)*.8*(1-ss(.8,1,u));return F+g[...,None]*1.1
def fl(fa,fb,t,a,b,dark=False,seed=3):return flood(fa(t),fb(t),t,a,b,dark,seed)
# ---------------------------------------------------------------- first chorus
def a2(t):
    F=ck(t,1.80,279,311,[(279,825),(290,800),(300,960),(311,1120)],1.04,1.,cy=400);nline(F,[('*',2.30),('*',2.55),('*',2.85)],960,930,620,t,3.25);return F
def a3(t):
    F=ck(t,7.95,1385,1410,[(1385,935),(1392,900),(1410,880)],1.03,.85);shade_top(F,.5);nline(F,[('*',7.80),('*',8.08),('*',8.32)],400,170,560,t,8.95);write(F,'*',1480,300,560,t,8.54,9.3,col=RED,side=WHT*.95,depth=15);return F
def ff1(F,t,w=BLK):blk(F,'*',430,215,640,t,8.92,10.75,depth=14);line(F,[('*',9.22)],815,250,95,t,10.75);red(F,'*',1370,235,960,t,9.52,10.75,depth=17)
def a4(t):
    F=ck(t,9.86,2258,2282,[(2258,711),(2282,711)],1.02,.82,cy=440);write(F,'*',430,190,560,t,8.92,10.7,col=WHT,side=BLK,depth=13);nline(F,[('*',9.22)],850,220,95,t,10.7);red(F,'*',1390,190,840,t,9.52,10.7,depth=15);return F
def a5(t):
    F=ck(t,10.80,2984,3007,[(2984,1140),(3007,1140)],1.02,.60);smoke(F,(1500,800),t,10.6,12.2,vx=330,vy=-130,rate=26,size=460,life=.9,op=.6);drift(F,500,190,620,t,11.38,99,-.06,fr=-700);return F
def b7(t):
    F=ck(t,11.92,2487,2511,[(2487,1150),(2494,711)],1.0,.92)
    for t0,x,y,a in((12.02,1430,235,-.05),(12.50,1500,500,.04)):drift(F,x,y,640,t,t0,99,a,fr=700)
    return F
def b8(t):
    F=ck(t,12.62,2636,2666,[(2636,1040),(2651,1020),(2664,1110)],1.0,.85);shade_top(F,.6);write(F,'*',430,190,560,t,12.86,15.,col=WHT,side=BLK,depth=13);nline(F,[('*',13.08)],850,220,95,t,15.);red(F,'*',1390,190,840,t,13.30,15.,side=WHT*.9,depth=14);return F
def b9(t):
    F=ck(t,14.96,1942,1984,[(1942,740),(1951,790),(1967,770),(1983,960)],1.0,1.25);shade_top(F,.5);drift(F,1430,190,620,t,15.10,99,-.05,side=WHT*.9,fr=600);return F
def a6(t):
    F=ck(t,13.62,5455,5486,[(5455,900),(5470,960),(5486,1000)],1.04,1.);return F
def a7(t):
    F=strip(t,14.10,2142,2187,1.15);return F
def a8(t,w=True,close=False):
    t0=15.66 if not close else 48.36
    F,(s,u,v)=pho('dr',t,t0,1.0 if not close else 1.5,.03,.547+(0 if not close else .12),.47 if not close else .46,sh=1.6);p=((300-u)*s+960,(690-v)*s+540)
    smoke(F,p,t,t0-.5,99,vx=-420,vy=-150,rate=30,size=560,life=1.0,op=.62);smoke(F,(p[0]+90,p[1]+70),t,t0-.5,99,vx=-260,vy=-40,rate=22,size=330,life=.8,op=.6,seed=8)
    if w:
        for tt,x,a in((15.78,440,-.05),(16.26,1270,.04)):drift(F,x,925,680,t,tt,99,a,fr=600)
    return F
# ---------------------------------------------------------------- the verse
def v1(t):
    F=s10(t);jp(F,'*',640,120,900,t,17.31,18.72,WHT,BLK);return F
def v2(t):
    i=int(min(969,908+max(0,t-18.7)*27));F=city(i,mix(1.30,1.08,ss(18.9,20.2,t)),960,392);F=F*(.62+.38*np.clip((wy()-420)/360,0,1))[...,None];jp(F,'*',960,235,760,t,19.35,20.3,RED,BLK);return F
def v3(t):return ck(t,20.24,410,426,[(410,1050),(416,1125),(422,1110),(426,1000)],1.0,.56)
def v4(t):return ck(t,21.20,5668,5694,[(5668,960),(5694,1000)],1.05,1.)
def v5(t):
    F=ck(t,21.86,1240,1262,[(1240,960)],1.05,.9,sh=2.2);k=.25+.75*bt(t,5.);F+=(np.exp(-(np.hypot(gx_-960,gy_-540)/700)**2)*.10*k)[...,None]*A([.1,.05,1.],f32);return F
def v6(t):
    i=int(min(6013,5975+max(0,t-22.6)*30));F=city(i,mix(1.30,1.10,ss(22.6,23.2,t)));F=F*.62;jp(F,'*',960,540,1180,t,22.71,23.3,RED,WHT*.95);return F
def v7(t):
    F,_=pho('mia',t,23.1,1.04,.05,.5,.24,dy=.02,sh=.3);jp(F,'*',1560,800,470,t,23.20,24.2,WHT,BLK);return F
def v8(t):
    F,_=pho('neo',t,24.0,1.03,.12,.47,.62,sh=.5);g=bt(t,6.);F+=(np.exp(-(np.hypot((gx_-960)/900,(gy_-820)/300))**2)*.28*g)[...,None]*A([.1,.05,1.],f32);shade_top(F,.92,520);jp(F,'*',1540,190,470,t,24.12,24.8,WHT,BLK);return F
def v9(t):
    F=room();q=t-KN(52);sun(F,960,500,455*(1+.05*bt(t)));x=960+1500*(1-eo(24.40,24.86,t))-40*cl(q);shad(F,x+20,935,760,36,.7);red(F,'*',960,285,1000,t,24.62,25.6,depth=18);smoke(F,(x+680,900),t,24.3,26,vx=600,vy=-70,rate=26,size=330,life=.9,op=.7);foto(F,'tz',.60,1054,560,x,740+3*math.sin(t*37),phi=PH(t,24.));return F
def v10(t):
    F=full(RED*1.04);r=np.hypot(wx()-960,wy()-540);a=np.arctan2(wy()-540,wx()-960);k=np.clip(np.sin(a*15+t*1.4)*6+.5,0,1)*np.clip((r-200)/200,0,1);F*=(1-.16*k)[...,None];jp(F,'*',960,415,1080*(1+.03*bt(t)),t,25.60,26.4,WHT,BLK);write(F,'*',960,870,900,t,25.72,26.4,col=BLK,side=WHT,depth=11);return F
def hop(t):
    q=(t-KN(56))/BE;return 0. if q<0 else 215*math.sin(math.pi*(q%1.))*(.80 if q<3 else 0)
def v11(t):
    F=room();h=hop(t);sun(F,960,620,380*(1+.04*bt(t)));q=(t-KN(56))/BE;an=.055*math.sin(2*math.pi*(q%1.)) if q>0 else 0.;red(F,'*',430,205,620,t,26.27,27.5,depth=16);blk(F,'*',1400,215,860,t,26.66,27.5,depth=14);shad(F,960,960,760-h*1.2,36,.75-h*.0015)
    for n in(57,58):smoke(F,(960+(-520 if n%2 else 520),940),t,KN(n),KN(n)+.10,vx=(-500 if n%2 else 500),vy=-70,rate=60,size=300,life=.6,op=.7,seed=n)
    foto(F,'evo',.80,1164,705,960,708-h,an,phi=PH(t,20.));return F
def v12(t):
    F,_=pho('pea',t,27.3,1.02,.05,.5,.40,dy=-.035,sh=.3);jp(F,'*',330,250,440,t,27.56,28.5,WHT,BLK);return F
def v13(t):return ck(t,28.28,6521,6544,[(6521,900),(6530,760),(6544,711)],1.03,1.)
def v14(t):
    F,_=pho('crew',t,29.0,1.03,.05,.5,.52,sh=.3);shade_bot(F,.75,400);nline(F,[('*',29.10),('*',29.25),('*',29.37),('*',29.57),('*',29.80)],960,930,980,t,30.3);return F
def v15(t):
    F,_=pho('pnk',t,30.8,1.05,.05,.5,.36,dy=.012,sh=.3)
    for i,(c,x) in enumerate((('*',330),('*',1580),('P',1700))):pass
    write(F,'*',1560,240,560,t,31.05,31.8,col=RED,side=BLK,depth=16);return F
def v14b(t):return ck(t,30.14,1604,1633,[(1604,980),(1633,960)],1.18,1.1,cy=440,z1=.35)
def gem(L,Mk,x,y,s,a,ph):
    "one cut stone, seen from the side; its facets catch the light as it swings"
    P=dict(a=(-.52,-.40),b=(-.18,-.40),c=(.18,-.40),d=(.52,-.40),e=(-1,0),f=(-.42,0),g=(0,0),h=(.42,0),i=(1,0),j=(0,1.12));c,n=math.cos(a),math.sin(a);Q={k:(x+s*(u*c-v*n),y+s*(u*n+v*c)) for k,(u,v) in P.items()}
    for j,w in enumerate(('eaf','abf','bgf','bcg','cgh','cdh','dih','efj','fgj','ghj','hij')):
        l=.16+.84*abs(math.sin(j*2.1+ph+a*9))**1.6;col=(l,l*.99,l) if (j*5)%7!=3 else (.10*l+.02,.06*l+.02,.35+.6*l);p=np.int32([[Q[k][0]*16,Q[k][1]*16] for k in w]);cv2.fillPoly(L,[p],[float(v) for v in col],cv2.LINE_AA,4);cv2.polylines(L,[p],True,[.98,.98,.98],1,cv2.LINE_AA,4);cv2.fillPoly(Mk,[p],1.,cv2.LINE_AA,4)
def v16(t):
    F=full(NITE);r=np.hypot(gx_-960,gy_-420);F+=(np.exp(-(r/620)**2)*(.20+.16*bt(t)))[...,None]*A([.1,.05,1.],f32);L=F.copy();Mk=np.zeros((H,W),f32);S_=[]
    for j,(x,ln,s) in enumerate(((180,430,92),(470,250,66),(760,560,120),(1130,300,78),(1420,520,112),(1740,330,84))):
        e=eo(31.50+.05*j,32.05+.05*j,t);a=.30*math.sin((t-31.4)*3.3+j*1.3)*math.exp(-.12*(t-31.5));y0=-60-700*(1-e);n=int(ln/17)
        for i in range(n):u=i/n;cv2.ellipse(L,(int((x+ln*u*math.sin(a))*16),int((y0+ln*u*math.cos(a)+60)*16)),(int((7 if i%2 else 3.5)*16),int(9*16)),-math.degrees(a),0,360,(.82,.83,.84),3,cv2.LINE_AA,4)
        gx,gy=x+ln*math.sin(a),y0+60+ln*math.cos(a);cv2.ellipse(L,(int(gx*16),int(gy*16)),(int(13*16),int(13*16)),0,0,360,(.9,.9,.9),4,cv2.LINE_AA,4);gem(L,Mk,gx+s*.52*math.sin(a),gy+s*.52*math.cos(a)+8,s,-a,t*5+j);S_.append((gx,gy+s*.5,s))
    F=L
    for j,(x,y,s) in enumerate(S_):k=max(0,math.sin(t*6.5+j*2.4))**6;flare(F,x+s*.3,y-s*.1,k*.8,8,150)
    write(F,'*',480,850,560,t,32.05,33.5,col=WHT,side=RED,depth=12);write(F,'*',1440,850,560,t,32.38,32.60,col=WHT,side=RED,depth=12);red(F,'*',1335,860,940,t,32.72,33.5,side=WHT*.9,depth=13);nline(F,[('*',33.02)],1330,1012,420,t,33.5);return F
def bill():
    "a bank note that never existed"
    h,w=260,560;x=np.ones((h,w,3),f32)*A([.90,.93,.94],f32);y,z=np.mgrid[0:h,0:w].astype(f32);g=np.clip(np.sin(np.hypot((z-280)*.6,y-130)*.35+3*np.sin(z*.03))*2,0,1)*.16;x-=g[...,None]
    for p,c,k in((10,RED,5),(22,BLK,2)):cv2.rectangle(x,(p,p),(w-p,h-p),[float(v) for v in c],k,cv2.LINE_AA)
    cv2.circle(x,(280,130),86,[float(v) for v in RED],-1,cv2.LINE_AA);m=kanh('万',150);m=cv2.resize(m,(120,120));q=m[...,None];x[70:190,220:340]=x[70:190,220:340]*(1-q)+q*WHT
    for t_,X in(('*',34),('10000',400)):im=Image.new('L',(140,60));ImageDraw.Draw(im).text((2,2),t_,font=ImageFont.truetype(ROCK,46),fill=255);q=(A(im).astype(f32)/255)[...,None];x[190:250,X:X+130]=x[190:250,X:X+130]*(1-q[:,:130])+q[:,:130]*BLK
    return np.dstack([np.clip(x,0,1),np.ones((h,w),f32)])
def notes(F,t,t0,n0,n1,back):
    B=once('bill',bill)
    for j in range(n0,n1):
        g=np.random.default_rng(j+90);q=t-t0-g.uniform(0,.9)
        if q<0:continue
        s=g.uniform(.42,.75)*(1. if back else 1.35);x=1500+g.uniform(-200,500)-(900+900*g.random())*q if not back else 960+g.uniform(-1,1)*1500*(1-math.exp(-1.6*q));y=(820-g.uniform(500,1250)*q+560*q*q+g.uniform(-60,60));c=math.cos(q*g.uniform(4,9)+j);a=g.uniform(-.6,.6)+q*g.uniform(-2,2);sy=s*(.18+.82*abs(c));M=mat(x,y,s,sy,a,560,260);put(F,B,M,gain=.72+.28*abs(c))
def v17(t):
    F=room();b=bt(t);sun(F,960,520,400*(1+.05*b));notes(F,t,33.35,0,15,True);z=1+.05*ss(34.4,34.62,t);shad(F,960,935,780*z,38,.7);foto(F,'mus',.62*z,1200,740,960,735+3*math.sin(t*33),phi=PH(t,24.));smoke(F,(1560,905),t,33.3,36,vx=500,vy=-90,rate=22,size=330,life=.9,op=.65);notes(F,t,33.9,40,46,False)
    line(F,[('*',33.85),('*',34.23),('*',34.41)],420,170,600,t,35.5);red(F,'*',1290,225,900,t,34.55,35.5,depth=18);nline(F,[('*',34.74),('*',35.02)],960,1000,760,t,35.5);return F
def v18(t):return ck(t,35.36,2895,2912,[(2895,780),(2912,900)],1.03,.95)
QW=[0]
def me(F,w,t,t0,x=960,y=900,wid=900,col=WHT,side=RED):
    if QW[0]:return
    write(F,w,x,y,wid,t,t0,99,col=col,side=side,depth=14)
def v19(t):
    F=full(RED*1.02);q=npy('face');F*=(1-.35*np.clip((wy()-700)/380,0,1))[...,None];put(F,q,pmat(.98*(1+.10*(t-35.9)),1170,1320,960,1130));me(F,'*',t,35.92,960,930,1080,WHT,BLK);return F
def v20(t):
    F=ck(t,36.32,282,300,[(282,825),(300,900)],1.18,1.2,cy=440,sh=2.);l=F.mean(2,keepdims=True);F=l*A([.16,.10,1.15],f32)+np.clip(l-.55,0,1)*1.2;me(F,'*',t,36.40,960,880,1000,WHT,BLK);return F
def v21(t):
    F=full(BLK*2);r=1.;look_=(C.z,C.x,C.y);X=wx()+4*np.sin(wy()*.02+t*24);Y=wy();d=np.hypot(X-960,Y-430);F+=(np.exp(-np.clip(d-400,0,None)/210)*.55)[...,None]*A([.05,.04,1.],f32);m=np.clip((410*(1+.06*bt(t))-d)/3+.5,0,1)[...,None];F=F*(1-m)+m*(RED*1.1+np.clip(1-d/400,0,1)[...,None]*A([.25,.45,.35],f32)*0+np.clip(1-d/380,0,1)[...,None]*.55);shad(F,960,960,900,40,.8);foto(F,'evo',.72,1164,705,960,770,phi=PH(t));smoke(F,(960,960),t,36.5,38,vx=0,vy=-300,rate=20,size=520,life=.9,op=.35,tint=A([.3,.28,1.],f32));me(F,'*',t,36.86,960,205,1080,WHT,BLK);return F
def v22(t):
    F,_=pho('mia',t,37.25,1.55,.10,.42,.17,sh=.4);shade_bot(F,.6,420);me(F,'*',t,37.36,1290,910,900,WHT,BLK);return F
def quiet(f,t):QW[0]=1;I=f(t);QW[0]=0;return I
def v23(t):
    "all of them at once"
    F=full(BLK);T_=(37.80,37.92,38.04,38.16);P=((v19,36.2),(v20,36.6),(v21,37.1),(v22,37.6))
    for j,(f,tt) in enumerate(P):
        e=1-eo(T_[j]-.10,T_[j]+.12,t)
        if e>=1:continue
        I=cv2.resize(once(('q',j),lambda:quiet(f,tt)),(W//2-6,H//2-6),interpolation=3);x=(j%2)*(W//2)+3;y=(j//2)*(H//2)+3;x2=int(x+(1 if j%2 else -1)*e*980);a,b=max(0,x2),min(W,x2+W//2-6)
        if b>a:F[y:y+H//2-6,a:b]=I[:,a-x2:b-x2]
    b=1+.03*bt(t);F=cv2.warpAffine(F,f32([[b,0,960*(1-b)],[0,b,540*(1-b)]]),(W,H));kk=np.clip((135-np.abs(gy_-540))/2+.5,0,1)[...,None]*ss(37.76,37.86,t);F=F*(1-kk)+kk*BLK;B=np.zeros((H,W,3),f32);line(B,[('*',37.84),('*',38.00),('*',38.10),('*',38.24)],960,540,1150,t,99,col=A([1,1,1.],f32));k=B[...,0];s=np.clip(cv2.resize(G(cv2.resize(k,(W//4,H//4)),5)*3,(W,H)),0,1)[...,None]*.9;F=F*(1-s)+BLK*s;return F*(1-k[...,None])+k[...,None]*WHT
def shut(F,t):
    "the garage door: down, and up again when the chorus starts"
    y=1100*(eo(38.42,38.66,t)-.0) if t<39.22 else 1100*(1-ss(39.20,39.62,t))
    if y<=0:return F
    if t<39.22:y-=26*abs(math.sin((t-38.62)*16))*math.exp(-(t-38.62)*9)*(t>38.62)
    v=(gy_-y)%64;l=.055+.10*np.clip(1-np.abs(v-16)/16,0,1)+.03*np.clip(1-np.abs(v-46)/12,0,1);n=once('sh',lambda:fbm(H,W,55,128));D=(l*(.75+.5*n))[...,None]*A([1.,1.,1.02],f32)*np.ones((1,1,3),f32);e=np.exp(-np.clip(y-gy_,0,None)/7);D=D+e[...,None]*.18;look();B=D
    sv=(C.x,C.y);C.y=y-1100;write(B,'*',960,540,1500,t,38.80,99,col=RED,side=WHT*.9,depth=16);C.x,C.y=sv;m=np.clip((y-gy_)/2+.5,0,1)[...,None];F=F*(1-m)+B*m;g=np.exp(-np.abs(gy_-y)/60)*(t>=39.2)*.9*cl(y/300);return F+g[...,None]
def v24(t):return shut(v23(t) if t<39.2 else c1(t),t)
# ---------------------------------------------------------------- second chorus
RL=(690,352)                                                                        # headlight of the near car, in the picture / 1024 wide
def c1(t):
    F,(s,u,v)=pho('r34',t,39.2,1.0,.03,.5,.52,sh=.5);w=pic('r34').shape[1]/1156*1.53;b=bt(t,5.)
    for (px,py),k in(((795,248),1.),((822,243),.8),((760,252),.6)):
        X=((px-404)*2024/752-u)*s+960;Y=(py*1504/560-v)*s+540;flare(F,X,Y,(.35+1.0*b)*k,24,420)
    F+=(np.exp(-(np.hypot((wx()-1080)/700,(wy()-880)/170))**2)*(.22+.45*b))[...,None]*A([.1,.05,1.],f32);shade_top(F,.4);nline(F,[(a,q+D3) for a,q in(('*',1.52),('*',1.72),('*',2.30),('*',2.55),('*',2.85))],620,130,980,t,40.95);return F
def hl():x=pic('r34');h,w=x.shape[:2];s=max(W/w,H/h)*(1.0+.03*1.1);u=.5*w;v=min(max(.52*h,H/2/s),h-H/2/s);return ((795-404)*2024/752-u)*s+960,(248*1504/560-v)*s+540
def c1b(t):
    F=ck(t,40.12,1946,1982,[(1942,740),(1951,790),(1967,770),(1983,960)],1.0,1.05);shade_top(F,.6);nline(F,[(a,q+D3) for a,q in(('*',1.52),('*',1.72),('*',2.30),('*',2.55),('*',2.85))],620,130,980,t,41.2);return F
def c4b(t):
    F=ck(t,44.90,5286,5303,[(5286,1100),(5292,1045),(5301,1135)],1.0,.80);shade_top(F,.5);nline(F,[(a,q+D3) for a,q in(('*',7.12),('*',7.38),('*',7.55))],480,150,700,t,46.);return F
def c2(t):
    F=ck(t,41.0,5542,5580,[(5542,960),(5580,1080)],1.02,.72);F*=.85;nline(F,[(a,q+D3) for a,q in(('*',3.24),('*',3.60),('*',3.86),('*',4.10))],960,860,820,t,42.6);red(F,'*',960,520,1250,t,42.18,42.7,side=WHT*.95,depth=17);jp(F,'*',1690,190,330,t,42.24,42.7,WHT,BLK);return F
def c3(t):return s12(t-D2)
def c4(t):
    F,_=pho('cpl',t,43.8,1.04,.05,.5,.55,sh=.3);shade_bot(F,.7,420);nline(F,[(a,q+D3) for a,q in(('*',6.17),('*',6.45))],360,920,430,t,45.1);red(F,'*',960,900,620,t,44.50,45.1,side=WHT*.95,depth=15);nline(F,[('*',44.72)],1420,920,150,t,45.1);return F
def c5(t):
    x=t-D2;return s13(x) if x<23.86 else s1314(x) if x<24.50 else s14(x)
def c6(t):return ck(t,47.86,4945,4970,[(4945,880),(4951,800),(4957,711),(4963,745),(4970,1045)],1.0,1.05)
def c7(t):return ck(t,48.34,5406,5427,[(5406,1330),(5412,1330),(5427,1040)],1.22,.95,cy=300)
def c8(t):return s15(t-D2)
def c9(t):return lanes(t-D2)
def c10(t):
    "one more car that nobody expected"
    q=t-KN(110);F=room();sun(F,960,500,430*(1+.05*bt(t)));x=960+1700*(1-eo(KN(110)-.16,KN(110)+.42,t));j=4*math.sin(t*41)+3*math.sin(t*57);z=.70*(1+.05*q);rush(F,t,2500,60,860,22,14);shad(F,x,968,900,42,.75);smoke(F,(x+760,930),t,KN(110)-.2,54,vx=700,vy=-130,rate=34,size=520,life=1.,op=.85);foto(F,'mus',z,1240,740,x,665+j,.012*math.sin(t*23),phi=PH(t,34.),arc=1.);smoke(F,(x-20,965),t,KN(110)-.2,54,vx=620,vy=-60,rate=26,size=300,life=.8,op=.7,seed=6)
    for h_,k in(((210,700),1.),((925,720),1.)):flare(F,x+(h_[0]-1240)*z,665+j+(h_[1]-740)*z,.25+.9*bt(t,6.),20,300)
    return F
def c11(t):return last(t-D2)
# ---------------------------------------------------------------- the running order: beat, picture, how it arrives, how long before / after the beat
def a1(t):
    F=ck(t,.80,1240,1262,[(1240,960)],1.05,1.25,sh=2.6);k=.3+.8*bt(t,5.);F+=(np.exp(-(np.hypot(gx_-960,gy_-540)/700)**2)*.12*k)[...,None]*A([.1,.05,1.],f32);return F
S=[(0,s1,None,0,0),(2,a1,'spin',.14,.18),(3,s1,'spin-',.15,.18),(4.9,a2,'nest1',.32,.30),(7,s2,'zoom',.17,.20),(9.8,lambda t:s2x(t) if t<5.16 else s3(t),None,0,0),(14.8,lambda t:s3(t) if t<7.0 else s5(t),None,0,0),(17,a3,'spin',.16,.22),(19,s6,'whip-',.17,.22),
 (21,a4,'spin-',.17,.22),(23,a5,'carw:evo',.26,.24),(25.4,b7,'spin',.16,.2),(27,b8,'whip',.17,.22),(29,a6,'zoom',.15,.18),(30,a7,'whipv',.16,.18),(32,b9,'spin',.16,.22),(33.4,a8,'whip',.15,.2),(35.75,v1,'fld',.25,.35),
 (40,v2,'nest2',.36,.34),(43,v3,'spin-',.16,.22),(45,v4,'whipv',.15,.2),(46.4,v5,'zoom',.13,.17),(48,v6,'zoom',.13,.17),(49,v7,'whip',.15,.2),(51,v8,'spin',.15,.2),(52,v9,'whip-',.16,.2),(54,v10,'sun',.22,.10),(55.6,v11,'whipv-',.15,.18),
 (58,v12,'spin',.15,.22),(60,v13,'carw:tz',.26,.24),(61.5,v14,'zoom',.13,.18),(64,v14b,'whip',.16,.2),(65.5,v15,'zoom',.13,.17),(67,v16,'fld2',.24,.24),(71,v17,'whipv',.16,.22),(75,v18,'spin',.15,.2),(76,v19,'whip-',.14,.16),(77,v20,'zoom',.12,.15),(78,v21,'spin-',.13,.16),(79,v22,'zoom',.12,.15),(80,v23,'whip',.12,.12),(81.2,v24,None,0,0),(84,c1,None,0,0),
 (85.55,c1b,'nest3',.32,.30),(87.1,c2,'zoom',.15,.18),(90.2,c3,'sun',.13,.22),(92.9,c4,'whip',.17,.2),(95.4,c4b,'spin',.14,.2),(96.8,c5,'whip',.15,.2),(101.5,c6,'zoom',.14,.18),(102.6,c7,'whip',.14,.18),(103.8,c8,'whip',.17,.2),(107,c9,None,0,0),(110,c10,'spin-',.15,.2),(111.75,c9,'whipv',.13,.16),(114.8,c11,None,0,0)]
def film(t):
    look();i=max(j for j,s in enumerate(S) if s[0]*BE<=t+1e-9)
    for j in(i,i+1):
        if not 0<j<len(S):continue
        n,f,k,a,b=S[j];T0=n*BE
        if k is None or not T0-a<=t<T0+b:continue
        g=S[j-1][1];p=(g,f,t,T0-a,T0+b);d=-1 if k.endswith('-') else 1;q=k.rstrip('-')
        if q=='whip':return whip(*p,d)
        if q=='whipv':return whipv(*p,d)
        if q=='spin':return spin_(*p,d)
        if q=='zoom':return zoom_(*p)
        if q=='sun':return sunw(*p)
        if q=='fl':return fl(*p)
        if q=='fld':return fl(*p,True,5)
        if q=='fld2':return fl(*p,True,7)
        if q[:4]=='carw':return carw(*p,q[5:])
        if q=='nest1':return lnest(*p,P1[0],P1[1])
        if q=='nest2':return lnest(*p,TL[0]*SK[0]+SK[1],TL[1]*SK[0]+SK[2],50,58,22.,True)
        if q=='nest3':return lnest(*p,*once('hl',hl),26,24,40.)
    return S[i][1](t)
_s10w=w10
def w10(F,t):pass
def frame(n):
    t=n/FPS;m=1
    for a,b,k in((1.98,2.64,8),(4.84,5.18,4),(6.08,6.5,4),(7.08,7.54,4),(18.5,19.3,8),(38.4,38.7,5),(39.2,39.64,3),(40.08,40.74,8),(46.54,47.16,6),(48.98,50.45,2),(50.45,51.42,7),(26.2,27.5,3),(54.20,54.80,6),(55.68,57.2,7)):
        if a<=t<b:m=k
    F=sum(film(t+j/m/FPS*.55) for j in range(m))/m;b=1+.008*bt(t,9.);F=cv2.warpAffine(F.astype(f32),f32([[b,0,960*(1-b)],[0,b,540*(1-b)]]),(W,H),borderMode=cv2.BORDER_REPLICATE);look();mark(F,min(t,31.) if t<54.2 else t-D2);return post(F,n)
if __name__=='__main__':
    if _a[1]=='s':
        for a in map(float,_a[2:]):cv2.imwrite(f'td2/st/{a:05.2f}.jpg',frame(int(round(a*FPS))),[1,92])
    else:
        a,b=int(_a[2]),min(N,int(_a[3]));p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -crf 13 -pix_fmt yuv420p td2/r/x{a:04d}.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(a,b):p.stdin.write(frame(n).tobytes())
        p.stdin.close();p.wait();os.rename(f'td2/r/x{a:04d}.mp4',f'td2/r/r{a:04d}.mp4')
