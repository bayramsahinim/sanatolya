from e3 import *
import e3
F.update(script='fonts/kaushan-script.ttf',dafoe='fonts/mr-dafoe.ttf',serif='fonts/gloock.ttf',fat='fonts/abril-fatface.ttf',rock='fonts/new-rocker.ttf',gren='fonts/grenze-gotisch.ttf',block='fonts/big-shoulders-display.ttf',anton='fonts/Anton-Regular.ttf')
el=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def ramp(l,st):
    x,c=zip(*st);return np.dstack([np.interp(l,x,[q[i] for q in c]) for i in range(3)]).astype(np.float32)
PAD=80
B=lambda *s:tuple((p,(b/255,g/255,r/255)) for p,(r,g,b) in s)     # (pos,(R,G,B))
MET=dict(   # hip-hop metals and paints: (vertical ramp, glow BGR, side BGR)
 gold=(B((0,(255,233,170)),(.32,(240,190,85)),(.60,(176,112,28)),(.78,(232,176,72)),(1,(255,226,150))),(70,150,225),(10,26,52)),
 silver=(B((0,(255,255,255)),(.5,(205,210,218)),(.68,(120,126,138)),(1,(240,243,248))),(230,215,200),(34,28,26)),
 steel=(B((0,(238,248,252)),(.5,(160,188,200)),(.68,(78,104,118)),(1,(200,222,230))),(210,170,110),(38,28,18)),
 blood=(B((0,(255,110,90)),(.4,(212,28,30)),(.7,(120,6,14)),(1,(205,30,34))),(40,30,220),(8,4,34)),
 brass=(B((0,(246,214,160)),(.45,(196,140,78)),(.7,(112,68,34)),(1,(214,162,98))),(50,100,170),(10,20,38)),
 amber=(B((0,(255,226,160)),(.4,(255,160,50)),(.7,(196,78,14)),(1,(255,176,70))),(20,110,250),(6,18,56)),
 money=(B((0,(244,255,226)),(.4,(168,240,140)),(.7,(74,176,84)),(1,(206,250,180))),(70,190,90),(12,36,12)))
def word5(txt,font='rock',size=380,tex='rust',seed=1):
    f=ImageFont.truetype(F[font],size);b=f.getbbox(txt);m=tmask(txt,font,size,PAD);h,w=m.shape
    y=np.repeat(np.clip((np.arange(h)-PAD)/(h-2*PAD),0,1)[:,None],w,1).astype(np.float32)
    # bevel light from a blurred height field: gives the letters body
    hf=G(m,size*.012)+.6*G(m,size*.03);gx=cv2.Sobel(hf,cv2.CV_32F,1,0,ksize=3);gy=cv2.Sobel(hf,cv2.CV_32F,0,1,ksize=3);bev=np.clip((gx*.6+gy)*size*.035,-1,1)
    halo=np.clip(G(cv2.dilate(m,el(9)),14)*1.15,0,1)*.78                        # soft dark bed: contrast without a cartoon outline
    drop=np.zeros_like(m)
    for k in range(0,int(size*.05),2):drop=np.maximum(drop,cv2.warpAffine(m,np.float32([[1,0,k*.75],[0,1,k]]),(w,h)))
    edge=np.clip(cv2.dilate(m,el(9))-cv2.erode(m,el(7)),0,1);edge=G(edge,1.1)
    ink=(4,5,9)
    if tex=='rust':
        n=noise(h,w,34,seed)*.55+noise(h,w,7,seed+1)*.3+noise(h,w,2,seed+2)*.15;n=np.clip((n-.25)*1.7,0,1)
        fill=ramp(n,((0,(.04,.05,.22)),(.45,(.07,.12,.52)),(.8,(.16,.28,.80)),(1,(.35,.55,.98)))) if seed>=0 else None
        fill=np.clip(fill*(1+.45*bev[...,None]),0,1);gl=np.clip(edge*1.25+G(edge,5)*1.2+G(edge,18)*1.1,0,1);gc=(255,250,244)
        body=over(over(rgba(ink,halo),rgba((10,12,26),drop)),rgba(fill,m));lit=over(body,rgba(gc,gl));dim=over(rgba(ink,halo),rgba(np.clip(fill*.35,0,1),m))
    elif tex=='bone':
        n=noise(h,w,3,seed);fill=np.array([.80,.92,.98],np.float32)*(1.02-.16*y[...,None])*(.965+.07*n[...,None]);fill=np.clip(fill*(1+.20*bev[...,None]),0,1)
        wide=np.clip(G(cv2.dilate(m,el(25)),26)*1.2,0,1)*.62
        body=over(over(over(rgba(ink,wide),rgba((40,150,235),np.clip(G(m,26)*.5,0,1)*.35)),rgba((8,16,30),drop)),rgba(ink,cv2.dilate(m,el(7))));lit=over(body,rgba(fill,m));dim=over(rgba(ink,wide),rgba(np.clip(fill*.30,0,1),m))
    elif tex=='goldn':
        fill=np.clip(np.array([.36,.80,1.],np.float32)*(1.06-.22*y[...,None])*(1+.10*bev[...,None]),0,1);wide=np.clip(G(cv2.dilate(m,el(21)),22)*1.2,0,1)*.62;gl=np.clip(G(m,16)*.8,0,1)
        lit=over(over(over(over(rgba(ink,wide),rgba((25,130,240),gl*.7)),rgba((4,12,26),drop)),rgba(ink,cv2.dilate(m,el(5))*.8)),rgba(fill,m));dim=over(rgba(ink,wide),rgba(np.clip(fill*.30,0,1),m))
    elif tex=='ivory':
        n=noise(h,w,30,seed)*.6+noise(h,w,4,seed+1)*.4;n=np.clip((n-.52)*5,0,1)*np.clip(y*1.6-.3,0,1)
        fill=np.array([.86,.95,1.],np.float32)*(1-.0*y[...,None]);fill=fill*(1-n[...,None]*.75)+n[...,None]*.75*np.array([.12,.20,.62],np.float32);fill=np.clip(fill*(1+.30*bev[...,None]),0,1)
        gl=np.clip(G(m,20)*.75,0,1);body=over(over(over(rgba(ink,halo),rgba((70,90,255),gl*.7)),rgba((14,14,70),drop)),rgba(ink,cv2.dilate(m,el(9))));lit=over(body,rgba(fill,m));dim=over(rgba(ink,halo*.6),rgba(np.clip(fill*.35,0,1),m))
    elif tex in MET:
        st,gc,dk=MET[tex];fill=np.clip(ramp(y+.05*(noise(h,w,20,seed)-.5),st)*(1+.38*bev[...,None]),0,1)
        gl=np.clip(G(m,22)*.65+edge*.25,0,1)
        lit=over(over(over(over(rgba(ink,halo),rgba(gc,gl*.5)),rgba(dk,drop)),rgba(ink,cv2.dilate(m,el(7))*.55)),rgba(np.clip(fill*1.04,0,1),m));dim=over(rgba(ink,halo*.6),rgba(np.clip(fill*.4,0,1),m))
    else:                                                                          # neon: 'neon' white / 'warm' yellow / 'hot' red / 'green'
        gc,core={'neon':((255,240,225),(255,255,255)),'warm':((60,205,255),(205,248,255)),'hot':((60,50,255),(225,225,255)),'green':((90,240,110),(225,255,230)),'ice':((235,190,120),(255,250,240)),'flame':((20,110,255),(170,225,255)),'tail':((40,30,235),(200,205,255)),'brass':((60,140,215),(190,225,245)),'caution':((20,215,250),(185,250,255))}[tex]
        gl=np.clip(G(cv2.dilate(m,el(5)),7)*1.0+G(m,24)*1.0,0,1)
        lit=over(over(over(rgba(ink,halo),rgba(ink,drop*.55)),rgba(gc,gl*.85)),rgba(core,m));dim=over(rgba(ink,halo*.6),rgba(tuple(v*.35 for v in gc),m))
    x0=b[0];ed=[PAD-x0+f.getlength(txt[:i]) for i in range(len(txt)+1)];ed[0]=0;ed[-1]=w
    return dim,lit,lit,ed
e3.word=word5
class Stretch(Letters):pass
STY=dict(hit=('rock','bone'),scr=('script','goldn'),iv=('rock','ivory'),rock=('rock','rust'),gold=('serif','gold'),fat=('fat','gold'),silver=('serif','silver'),script=('script','neon'),warm=('script','warm'),block=('anton','warm'))
def T4(txt,xl,xr,yc,z=0,rz=-3,sty='rock',hmax=430,D0=1330,t0=0.,step=.018,tex=None,**k):
    font,tx=STY[sty];tx=tex or tx;size=430;f=ImageFont.truetype(F[font],size);b=f.getbbox(txt);D=z+D0;px=min((xr-xl)/(b[2]-b[0]),hmax/(b[3]-b[1]));sc=px*D/FOC
    k.setdefault('fly',600);return Letters(txt,font,size,((xl+xr)/2-960)*D/FOC,(yc-540)*D/FOC,z,sc,rz,t0=t0,step=step,tex=tx,**k)
if __name__=='__main__':
    bg=cv2.resize(cv2.imread('v3/p/west_35.jpg'),(1500,1030)).astype(np.float32)/255;bg2=cv2.resize(cv2.imread('v3/p/funky_35.jpg'),(1500,1030)).astype(np.float32)/255
    O=[bg.copy(),bg2.copy()]
    for o in O:
        for t,fo,tx,s,x,yy in(('Gangsta','rock','rust',230,20,0),('West Side','serif','gold',210,20,260),("let's take",'script','neon',150,20,500),('LIFE','anton','warm',230,900,10),('Strapped','fat','gold',170,20,700),("it's on",'script','warm',170,850,650),('Clean','serif','silver',200,850,330)):
            _,l,_,_=word5(t,fo,s,tx);h,w=l.shape[:2];h=min(h,o.shape[0]-yy);w=min(w,1500-x);l=l[:h,:w];o[yy:yy+h,x:x+w]=o[yy:yy+h,x:x+w]*(1-l[...,3:])+l[...,:3]*l[...,3:]
    cv2.imwrite('v3/tx.jpg',np.uint8(np.clip(np.hstack(O),0,1)*255))
