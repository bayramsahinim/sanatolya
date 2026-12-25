import sys;sys.path.insert(0,'b');sys.path.insert(0,'.')
from tex import *
from PIL import Image,ImageDraw,ImageFont
import os
BB='fonts/bebas-neue.ttf';AN='fonts/Anton-Regular.ttf'
def mask(t,f,size,pad=60):
    F=ImageFont.truetype(f,size);b=F.getbbox(t);im=Image.new('L',(b[2]-b[0]+2*pad,b[3]-b[1]+2*pad));ImageDraw.Draw(im).text((pad-b[0],pad-b[1]),t,font=F,fill=255);return np.array(im).astype(np.float32)/255
def strip(n,t,bg,fg,sd,size=300):
    m=mask(t,BB,size,70);h,w=m.shape;P=np.empty((h,w,3),np.float32);P[:]=bg;P*=(.93+.14*fbm(h,w,sd,80))[...,None];P=P*(1-m[...,None])+fg*m[...,None];save(n,P,sd,16,.35)
def letter(n,ch,sd,fill=IV,size=760):
    m=mask(ch,AN,size,50);h,w=m.shape;dx=(fbm(h,w,sd,60)-.5)*15;dy=(fbm(h,w,sd+9,60)-.5)*15;y,x=np.mgrid[:h,:w].astype(np.float32);m=cv2.remap(m,x+dx.astype(np.float32),y+dy.astype(np.float32),1)
    g=cv2.dilate(m,np.ones((9,9)));P=np.empty((h,w,3),np.float32);P[:]=fill;P*=(.90+.2*fbm(h,w,sd,70))[...,None];sc=np.clip((nz(h,w,3,sd)*.5+fbm(h,w,sd+4,90)*.8-.88)*9,0,1)*.6;P=P*(1-sc[...,None])+BK*2*sc[...,None]
    rim=np.clip(g-m,0,1);P=P*(1-rim[...,None])+np.float32([235,242,245])/255*rim[...,None];cv2.imwrite(f'b/p/{n}.png',np.dstack([np.clip(P,0,1)*255,g*255]).astype(np.uint8));c=crease(h,w,sd,4);cv2.imwrite(f'b/p/{n}_h.png',np.uint16((c-c.min())/np.ptp(c)*65535))
def word(p,w,sd,fill=IV):
    for k,c in enumerate(w):letter(f'{p}{k}',c,sd+k,fill)
def brush(n,t,col,sd,size=520):
    m=mask(t,'fonts/protest-revolution.ttf',size,80);h,w=m.shape;m=m*np.clip((nz(h,w,4,sd)*.4+fbm(h,w,sd,60)-.30)*8,0,1);cv2.imwrite(f'b/p/{n}.png',np.dstack([np.broadcast_to(col,(h,w,3))*255*(.85+.3*fbm(h,w,sd+2,50))[...,None],m*255]).clip(0,255).astype(np.uint8))
def swath(n,w,h,sd,c=BK):
    st=cv2.resize(np.random.RandomState(sd).rand(h//7,3).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);x=np.linspace(0,1,w)[None];y=np.linspace(0,1,h)[:,None];a=np.clip((np.minimum(x,1-x)/.07+(st-.75)*1.8)*4,0,1)*np.clip((np.minimum(y,1-y)/.05+(nz(h,w,60,sd)-.7))*4,0,1)*np.clip((nz(h,w,5,sd+1)*.35+st*.5-.02)*9,0,1);cv2.imwrite(f'b/p/{n}.png',np.dstack([np.broadcast_to(c,(h,w,3))*255,a*255]).astype(np.uint8))
def cut(n,src,crop,H,gam=1.,line=IV,o=23,sat=0.,m=None,dot=6.,mix=.45,flip=0):
    "free-standing paper cut-out with a scissor border"
    l,mm=bw(src,crop,H,gam);m=mm if m is None else m(l.shape);
    if flip:l,m=l[:,::-1].copy(),m[:,::-1].copy()
    p=30;l=cv2.copyMakeBorder(l,p,p,p,p,0);m=cv2.copyMakeBorder(np.float32(m),p,p,p,p,0);out=G(cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*o+1,2*o+1))),2);out=np.clip((out-.5)*3+.5,0,1);pr=halft(l,dot,.6,mix)[...,None]
    P=line*(1-m[...,None])+(BK*(1-pr)+np.float32([222,234,240])/255*pr)*m[...,None];cv2.imwrite(f'b/p/{n}.png',np.dstack([np.clip(P,0,1)*255,out*255]).astype(np.uint8));print(n,l.shape)
def paint(n,src,crop,S,sd,ph=(.62,.75),dot=11.):
    "large halftone portrait brushed on the wall"
    i=cv2.imread(src);h,w=i.shape[:2];x0,y0,x1,y1=crop;i=i[int(y0*h):int(y1*h),int(x0*w):int(x1*w)];s=S/i.shape[0];i=cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC);l=(i@np.float32([.12,.55,.33])/255).astype(np.float32);a,b=np.percentile(l,[3,97]);l=np.clip((l-a)/(b-a),0,1);q=cv2.createCLAHE(2.,(6,6)).apply(np.uint8(l*255)).astype(np.float32)/255;l=np.clip(.5*l+.5*q,0,1);return l,np.clip((isnet(np.uint8(i))-.4)*4+.5,0,1)
if __name__=='__main__':
    poster('t1','v3/p/pac_16.jpg',(0,0,1,1),1100,1500,1400,0,130,bg=OR,seed=121,gam=.95)
    poster('t2','v2/pac_n.png',(0,0,1,.62),1100,1500,1380,10,140,bg=IV,line=IV,seed=122,sh=(30,16))
    poster('t3','v3/p/pac_16.jpg',(0,0,1,.8),1100,1500,1500,-130,30,bg=BK*1.2,ink=OR,seed=123)
    # big reveal: portrait on an orange sheet, wide
    l,m=paint('x','v3/p/pac_16.jpg',(0,0,1,.93),2200,1);H,W=2200,2300;P=np.empty((H,W,3),np.float32);P[:]=OR;P*=(.93+.14*fbm(H,W,9,120))[...,None];x0=(W-l.shape[1])//2;A=np.zeros((H,W),np.float32);L=A.copy();A[:,x0:x0+l.shape[1]]=m;L[:,x0:x0+l.shape[1]]=l
    y,x=np.mgrid[:H,:W];an=np.arctan2(y-950,x-W/2);ray=(np.sin(an*18)>0).astype(np.float32);P=P*(1-.16*G(ray,2)[...,None]);s=cv2.warpAffine(cv2.dilate(A,cv2.getStructuringElement(2,(61,61))),np.float32([[1,0,-44],[0,1,14]]),(W,H))[...,None];P=P*(1-s)+BK*s;o=cv2.dilate(A,cv2.getStructuringElement(2,(35,35)))[...,None];P=P*(1-o)+IV*o;pr=halft(L,9.,.6,.55)[...,None];P=P*(1-A[...,None])+(BK*(1-pr)+np.float32([222,234,240])/255*pr)*A[...,None];save('tbig',P,131,12,.35)
    # Eazy-E (kneeling figure of the group photo)
    a=lambda shp:cv2.resize(cv2.imread('ph/ezb_a.png',0).astype(np.float32)/255,(shp[1],shp[0]))
    cut('ezcut','v2/ezb_n.png',(0,0,1,1),1900,1.,m=a)
    l,_=bw('v2/ezb_n.png',(0,0,1,1),2600);A0=a(l.shape)
    def ezp(n,W,H,s,ox,oy,bg,sd,line=IV,ink=BK,sh=(-34,10)):
        ll=cv2.resize(l,None,fx=s,fy=s,interpolation=3);mm=cv2.resize(A0,None,fx=s,fy=s);A=np.zeros((H,W),np.float32);L=A.copy();h,w=ll.shape;ya,xa=max(0,-oy),max(0,-ox);yb,xb=min(h,H-oy),min(w,W-ox);A[oy+ya:oy+yb,ox+xa:ox+xb]=mm[ya:yb,xa:xb];L[oy+ya:oy+yb,ox+xa:ox+xb]=ll[ya:yb,xa:xb]
        P=np.empty((H,W,3),np.float32);P[:]=bg;P*=(.93+.14*fbm(H,W,sd,90))[...,None];q=cv2.warpAffine(cv2.dilate(A,cv2.getStructuringElement(2,(45,45))),np.float32([[1,0,sh[0]],[0,1,sh[1]]]),(W,H))[...,None];P=P*(1-q)+ink*q;o=cv2.dilate(A,cv2.getStructuringElement(2,(27,27)))[...,None];P=P*(1-o)+line*o;pr=halft(L)[...,None];P=P*(1-A[...,None])+(BK*(1-pr)+np.float32([222,234,240])/255*pr)*A[...,None];return P
    print('ez',l.shape)
    save('e1',ezp('e1',1100,1500,1.0,-180,60,OR,141),141);save('e2',ezp('e2',1100,1500,.62,40,60,IV,142,sh=(30,14)),142)
    save('ebill',ezp('ebill',2600,1300,1.25,900,-20,OR,143),143,10,.4)
    lab=ezp('elab',1000,1000,.80,-20,60,OR,144);cv2.imwrite('b/p/elab.png',np.dstack([lab*255,np.full((1000,1000),255.)]).clip(0,255).astype(np.uint8))
    cut('low','v3/p/low_32.jpg',(0.02,.12,.99,.95),1200,1.)
    cut('lac','v3/p/lac_c.jpg',(.10,.28,.92,.98),1300,.95)
    strip('s_let',"LET 'EM",IV,BK,151);strip('s_know','KNOW',BK*1.2,IV,152);strip('s_for','FOR',IV,BK,153);strip('s_its',"IT'S",BK*1.2,IV,154);strip('s_ride','RIDE',IV,BK,155);strip('s_ohyeah','OH YEAH',BK*1.2,IV,156);strip('s_lta',"LET'S TAKE A",IV,BK,157);strip('s_just','JUST',IV,BK,158);strip('s_dont',"DON'T",IV,BK,159);strip('s_track','TRACK',IV,BK,160);strip('s_back','BACK',IV,BK,161);strip('s_sack','SACK',IV,BK,162);strip('s_clean','CLEAN',IV,BK,163);strip('s_gang','GANGSTA',BK*1.2,IV,164);strip('s_igot','I GOT',IV,BK,165);strip('s_strap','STRAPPED',BK*1.2,IV,166)
    word('on','ON',400,OR);word('w','WEST',410);word('sd','SIDE',420,OR);word('tr','TRIP',430,OR);word('sl','SLIP',440);word('dp','DOPE',450,OR);word('jm','JUMP',460);word('st','STRAPPED',470);word('ln','LEAN',480,OR);word('sb','SIT',490);word('bk','BACK',500);word('n78',"'78",510,OR);word('bb','BACK',520,OR);word('cl','CLEAN',530)
    brush('b_tonight','TONIGHT',IV,601);brush('b_ohyeah','OH YEAH',IV,602);brush('b_green','GREEN',np.float32([70,190,70])/255,603)
    swath('sw4',1900,520,604);swath('sw5',2300,620,605)
    # setting sun and sky as a print
    H,W=1400,2800;y,x=np.mgrid[:H,:W].astype(np.float32);g=np.clip((y/H-.05)*1.1,0,1)**1.4;q=halft(g,13.,.6,.35);S=BK*(1-q[...,None])*1.3+OR*q[...,None];d=np.hypot(x-W/2,y-H*.80);s=np.clip((430-d)/2,0,1);bar=((y-(H*.80-430))%62>14+(y-(H*.8-430))/860*0).astype(np.float32);S=S*(1-s[...,None])+np.float32([190,226,250])/255*s[...,None];S*=(.94+.1*fbm(H,W,3,60))[...,None];cv2.imwrite('b/p/sky.png',np.dstack([S*255,np.full((H,W),255.)]).clip(0,255).astype(np.uint8))
    # bill
    i=cv2.imread('v3/p/usd_19.jpg');print(i.shape)
    R=lambda n:(lambda q:cv2.resize(np.uint8(q[...,:3]*(q[...,3:]/255.)+90*(1-q[...,3:]/255.)),(int(q.shape[1]*330/q.shape[0]),330)))(cv2.imread(f'b/p/{n}.png',-1))
    r=[np.hstack([R(n) for n in g]) for g in (('t1','t2','t3','tbig','e1','e2','elab'),('ebill','ezcut','sky'),('low','lac','w0','w1','sd2','dp0','b_tonight'))];W=max(q.shape[1] for q in r);cv2.imwrite('b/b.jpg',np.vstack([cv2.copyMakeBorder(q,0,0,0,W-q.shape[1],0) for q in r]))
