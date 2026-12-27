# ================================================================ v10: one unbroken take at the start; four pictures for four "me"; less of the table at 29 s
_K.update(gar=((-10,44,.34,.50,.46,.66),lambda X,Y:X>-1),dok=((-10,27,.46,.62,.14,.28),lambda X,Y:X>-1),blk=(None,None),fr=((-10,40,.4,.6,.1,.3),lambda X,Y:X>-1),two=((8,44,.46,.62,.12,.24),lambda X,Y:X>-1))
CL=dict(gar=(4,99.7,.95),dok=(1,99.6,1.15),blk=(2,99.7,1.),fr=(1,99.6,1.15),two=(1,99.6,1.1))
cg9_=cg
@lru_cache(10)
def cg(i,n):
    if n not in CL:return cg9_(i,n)
    _ga['IDX']=0;x=cv2.resize(cv2.imread(f'td3/hi/{i:05d}.jpg'),(1920,800),interpolation=cv2.INTER_AREA);y=_ga['grade'](x,n,*CL[n])
    if n=='blk':l=y.mean(2,keepdims=True);y=l*A([.10,.05,1.10],f32)+np.clip(l-.55,0,1)*1.7
    return np.clip(y,0,1).astype(f32)
def tw_(g,i,k):
    "between two pictures: what moves is carried on, not faded"
    a=g(i)
    if k<=0:return a
    b=g(i+1);h,w=a.shape[:2];q=[cv2.cvtColor(np.uint8(cv2.resize(z,(w//2,h//2),interpolation=3)*255),cv2.COLOR_BGR2GRAY) for z in(a,b)];D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);f=cv2.resize(cv2.GaussianBlur(D.calc(q[0],q[1],None),(0,0),2.),(w,h))*2;r=cv2.resize(cv2.GaussianBlur(D.calc(q[1],q[0],None),(0,0),2.),(w,h))*2;Y,X=np.mgrid[0:h,0:w].astype(f32)
    A_=cv2.remap(a,X-k*f[...,0],Y-k*f[...,1],1,borderMode=cv2.BORDER_REPLICATE);B_=cv2.remap(b,X-(1-k)*r[...,0],Y-(1-k)*r[...,1],1,borderMode=cv2.BORDER_REPLICATE);return A_*(1-k)+B_*k
@lru_cache(6)
def gtw(i,q):return tw_(gifp,i,q/8)
@lru_cache(6)
def ctw_(i,n,q):return tw_(lambda j:cg(j,n),i,q/4)
def cl_(t,n,f,path,z=1.,cy=400,sh=.8):
    q=int(round(f*4));s=1.35*z;g=W/2/s;cx=float(np.interp(f,[p[0] for p in path],[p[1] for p in path]));return lay_full(ctw_(q//4,n,q%4),s,min(max(cx,g),1920-g),min(max(cy,H/2/s),800-H/2/s),hand(t,sh))
LN={int(k):v for k,v in json.load(open('td10/lens.json')).items()}
def gf(t):return min(30.,18+6.*max(0,t))
def gs(t):return W/1080*1.012*(1.+.045*max(0,t))
def lens(t):
    f=gf(t);k=sorted(LN);x=float(np.interp(f,k,[LN[i][0] for i in k]));y=float(np.interp(f,k,[LN[i][1] for i in k]));s=gs(t);o=hand(t,.5);return 960+o[0]+(x-540)*s,540+o[1]+(y-455)*s
def d0(t):
    q=int(round(gf(t)*8));F=lay_full(gtw(q//8,q%8),gs(t),540,455,hand(t,.5));title(F,t);shade_bot(F,.6,300);return F
def e1(t):F=sj('han',t,((28.2,1.03,.5,.40),(28.66,1.20,.5,.31)));shade_bot(F,.85,470);write(F,'********',560,900,720,t,28.30,99,col=WHT,side=RED,depth=13);write(F,'****',1300,900,470,t,28.66,99,col=RED,side=WHT*.95,depth=13);return F
def e2(t):
    F=cl_(t,'gar',rt(t,28.9,30.35,165,188.5),((165,760),(188,840)),1.0+.10*eo(29.52,29.64,t));shade_bot(F,.85,470);nline(F,[('**',29.10),('***',29.25),('*****',29.37),('**',29.57),('**',29.80)],960,930,980,t,99);return F
def e3(t):F=sj('hrx',t,((30.1,1.013,.5,.515),(30.67,1.42,.80,.445)),sh=.6);shade_bot(F,.85,470);return F
def f1(t):F=sj('cls',t,((3.6,1.03,.5,.40),(4.15,1.18,.62,.40)),sh=.5);shade_bot(F,.8,420);return F
def f2(t):F=sj('sof',t,((19.4,1.03,.5,.415),(20.05,1.14,.55,.425)),sh=.6);shade_bot(F,.85,430);return F
def d11(t):F=dq(t,rt(t,18.6,19.75,909,952),((908,960),(966,960)),((0,1.02,0,420),));shade_bot(F,.8,460);return F
def c20(t):
    "the doors of the lift slam on the line, and when they open there is somebody else, somewhere else"
    if t<39.1:F=sj('lift',t,((37.6,1.03,.5,.40),(38.27,1.14,.5,.36)),par=.004)
    else:F=sj('sit',t,((39.1,1.03,.5,.205),(40.12,1.16,.47,.195),(40.64,1.40,.45,.19)),sh=.5)
    shade_bot(F,.75,430);nline(F,[('***',37.74),('**',37.88),('***',37.96),('*****',38.10)],960,930,760,t,38.40);nline(F,[('*****',38.44),('***',38.64)],960,930,480,t,38.82);nline(F,[('*',39.52),('*****',39.80),('****',40.12),('**',40.30)],960,930,820,t,40.54);red(F,'*******',960,890,1080,t,40.62,99,side=WHT*.95,depth=17)
    e=cl((t-38.66)/.30)**2.6 if t<39.33 else 1-eo(39.33,39.80,t)
    if e<=.001:return F
    d=int(970*(1-e));q=t-38.96;d=d+(int(46*abs(math.sin(q*15))*math.exp(-q*11)) if 0<q<.36 else 0);B=steel().copy();write(B,'***** *** **',960,540,1500,t,38.70,99,col=RED,side=WHT*.9,depth=16)
    if d<960:F[:,:960-d]=B[:,d:960];F[:,960+d:]=B[:,960:W-d]
    for c in(960-d,960+d):F*=(1-.55*np.exp(-np.abs(gx_-c)/30)*(d>2))[...,None]
    return F
exec(_p.replace('def p2','def c17').replace('F=full(BLK)','F=e3(t)*(1-.45*ss(30.9,31.3,t))'))
def big(F,t,w,h,x,c):shade_bot(F,.7,430);write(F,w,x,880,900,t,h,99,col=RED if c else WHT,side=WHT*.95 if c else RED,depth=17)
def h1_(t):F=sj('kan',t,((35.8,1.02,.5,.45),(36.1,1.10,.5,.43)),par=.012,dr=.10);big(F,t,'**** **',35.95,960,1);return F
def h2_(t):F=sj('snk',t,((36.2,1.0,.5,.545),(36.62,1.06,.5,.552)),sh=.6);shade_bot(F,.5,300);write(F,'*** **',330,600,560,t,36.42,99,col=WHT,side=RED,depth=15);return F
def h3_(t):F=cl_(t,'blk',rt(t,36.75,37.5,5627,5640),((5627,960),(5641,960)),1.02,sh=1.2);big(F,t,'**** **',36.92,960,1);return F
def h4_(t):F=cl_(t,'two',rt(t,37.2,38.0,2147,2172),((2147,900),(2173,900)),1.02,sh=.8);big(F,t,'*** **',37.40,960,0);return F
S=[s for s in S if s[1].__name__ not in('c0','c19','c16','d11','c20') and abs(s[0]-T(30.90))>1e-6];S=[(s[0],s[1],into(lens,66,29,24,'',.0),.86,.02) if abs(s[0]-T(2.25))<1e-6 else ((0,d0)+s[2:] if s[0]==0 else s) for s in S]
S=[(T(4.42),c2,'zoom',.12,.05) if s[1] is c2 else s for s in S]+[(T(3.77),f1,'whip',.14,.06),(T(18.89),d11,into(hub,60,60,20),.40,.04),(T(19.59),f2,'whipv',.12,.06),(T(37.78),c20,lift_,.20,.05)]
S+=[(T(28.33),e1,'whip',.14,.06),(T(29.02),e2,'zoom',.12,.06),(T(30.21),e3,'whipv',.12,.06),(T(30.90),flat(c17),None,0,0),(T(35.90),h1_,band,.36,.03),(T(36.39),h2_,'zoom',.10,.05),(T(36.90),h3_,'whip',.10,.05),(T(37.38),h4_,'whip-',.10,.05)];S.sort(key=lambda s:s[0])
BL=[(n*BE-a,n*BE+b,(lambda q:8 if q==1 else q)(getattr(k,'port',5))) for n,f,k,a,b in S if callable(k)]+[(.0,.12,3),(5.54,6.0,5),(18.17,18.35,5),(26.45,27.0,2),(35.9,36.2,2),(38.6,39.8,10),(46.9,48.3,3),(54.0,55.3,3),(56.09,56.69,6),(57.57,59.1,7)]
