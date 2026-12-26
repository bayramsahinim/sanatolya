"upright covers 1080x1920, drawn at double size; everything that matters lies inside the 3:4 grid crop"
import cv2,numpy as np
f32=np.float32;W,H=2160,3840;RED=f32([.09,.045,.90]);WHT=f32([.955,.965,.975]);y,x=np.mgrid[:H,:W].astype(f32);G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def soft(a,s):return cv2.resize(G(cv2.resize(a,(W//8,H//8),interpolation=3),s/8),(W,H),interpolation=cv2.INTER_CUBIC)
def photo(k,gm):
    p=cv2.imread(f'g7/{k}.png').astype(f32)/255;a=np.clip((np.load(f'g7/{k}_m.npy')-.18)/.74,0,1).astype(f32);g=p@f32([.18,.50,.32]);r=np.zeros_like(a)
    if k=='eP':c=np.load('g7/eP_c.npy').copy();v,u=np.mgrid[:a.shape[0],:a.shape[1]].astype(f32);e=1118-(v-1400)*.128;c[...,0]*=np.where((u>930)&(v>1400),np.clip((e-u)/3+.5,0,1),1);a=a*(1-np.clip((np.arange(a.shape[0])-1640)/8,0,1))[:,None];a=np.maximum(a,c[...,0]);r=c[...,1]
    lo,hi=np.percentile(g[a>.8],[1.,99.3]);g=np.clip((g-lo)/(hi-lo),0,1)**gm;g=.5*g+.5*g*g*(3-2*g);g=np.clip(g+.45*(g-G(g,2.2))+.25*(g-G(g,14)),0,1);return np.dstack([g,a,r]).astype(f32)
def room():
    d=np.hypot((x-W/2)/1.0,(y-H*.42)/1.5);return WHT*(1.02-.20*np.clip(d/1900,0,1)**2)[...,None]
def sun(F,cx,cy,r):
    e=np.hypot(x-cx,y-cy);m=np.clip(r-e+.5,0,1)[...,None];h=(np.exp(-np.clip(e-r,0,None)/110)*.12)[...,None];F=F*(1-h)+h*RED;return F*(1-m)+m*RED*(1.12-.24*np.clip((y-cy+r)/(2*r),0,1))[...,None]
def place(P,s,X,Y):return cv2.warpAffine(P,f32([[s,0,X],[0,s,Y]]),(W,H),flags=cv2.INTER_CUBIC)
def finish(F,name):
    g=np.random.default_rng(4).normal(size=(H//2,W//2)).astype(f32);g=G(g,.7);F=cv2.resize(np.clip(F,0,1.2),(W//2,H//2),interpolation=cv2.INTER_AREA)+(.016*g/g.std())[...,None];F=np.uint8(np.clip(F,0,1)*255+.5);cv2.imwrite(name,F,[cv2.IMWRITE_PNG_COMPRESSION,9]);return F
O='/home/user/sanatolya/output/'
def table():
    P=photo('eP',.80);s=1.50;X=1080-697*s;Y=3290-1928*s;yt=Y+1628*s;F=sun(room(),1130,1200,860)
    Q=place(P,s,X,Y);a=np.clip(Q[...,1],0,1);sh=soft(a,70);sh=cv2.warpAffine(sh,f32([[1,0,-44],[0,1,46]]),(W,H),borderMode=cv2.BORDER_REPLICATE);F=F*(1-.36*sh*(y<yt))[...,None]
    d=np.clip((y-yt)/(H-yt),0,1);T=(WHT*.90)*(1-.40*d)[...,None]
    for cu,cv_,rx in((246,1888,134),(938,1880,134)):
        cx,cy=X+cu*s,Y+cv_*s;T=T*(1-.60*np.exp(-(((x-cx+40)/(rx*s*1.3))**2+((y-cy-4)/62)**2)**1.1))[...,None];k=np.clip(1-np.abs(x-cx)/(rx*s),0,1)**.6*np.clip((y-cy)/20,0,1)*np.clip(1-(y-cy)/330,0,1)**1.3*.42;T=T*(1-k[...,None])+k[...,None]*RED
    T=T*(1-.40*np.exp(-np.clip(y-yt,0,None)/70)*np.exp(-((x-1100)/980)**4))[...,None];m=np.clip(y-yt+.5,0,1)[...,None];F=F*(1-m)+T*m
    g=np.where(Q[...,1]>.02,Q[...,0],0)[...,None];r=np.clip(Q[...,2:],0,1);c=g*WHT;c=c*(1-r)+r*(RED*(.40+1.25*g)+np.clip(g-.60,0,1)*.8);a=a[...,None];return finish(F*(1-a)+c*a,O+'Gangsta_kapak_Eazy_9x16.png')
def close():
    P=photo('eM',1.0);s=1.70;X=W+150-1600*s;Y=-10;F=sun(room(),760,1290,900);Q=place(P,s,X,Y);a=np.clip(Q[...,1],0,1);sh=cv2.warpAffine(soft(a,80),f32([[1,0,-56],[0,1,50]]),(W,H));F=F*(1-.38*sh)[...,None]
    g=np.where(Q[...,1]>.02,Q[...,0],0)*.95;a=a[...,None];F=F*(1-a)+g[...,None]*WHT*a;cx,cy=X+705*s,Y+582*s;d=np.hypot(x-cx,y-cy)
    l=np.exp(-(d/70)**1.2)*.8+np.exp(-np.abs(y-cy)/5-np.abs(x-cx)/420)*.75+np.exp(-np.abs(x-cx)/5-np.abs(y-cy)/230)*.6;F=F+l[...,None]*f32([1.,.98,.96]);F=F*(1-.22*np.clip((y-3000)/840,0,1))[...,None]
    return finish(F,O+'Gangsta_kapak_Eazy_gozluk_9x16.png')
def compton():
    P=photo('eC',.74);s=1.42;X=1080-763*s;Y=3300-1600*s;F=sun(room(),1080,1440,840);Q=place(P,s,X,Y);a=np.clip(Q[...,1],0,1);sh=cv2.warpAffine(soft(a,80),f32([[1,0,-40],[0,1,44]]),(W,H),borderMode=cv2.BORDER_REPLICATE);F=F*(1-.42*sh)[...,None]
    g=np.where(Q[...,1]>.02,Q[...,0],0);e=np.clip(a-cv2.warpAffine(G(a,26),f32([[1,0,0],[0,1,26]]),(W,H),borderMode=cv2.BORDER_REPLICATE),0,1);a=a[...,None];c=g[...,None]*WHT+(e*.35)[...,None]*RED;F=F*(1-a)+c*a;k=np.clip((y-2960)/330,0,1);F=F*(1-k*k*(3-2*k))[...,None]
    cx,cy=X+650*s,Y+392*s;d=np.hypot(x-cx,y-cy);l=np.exp(-(d/46)**1.2)*.9+np.exp(-np.abs(y-cy)/4-np.abs(x-cx)/300)*.7+np.exp(-np.abs(x-cx)/4-np.abs(y-cy)/170)*.55
    return finish(F+l[...,None]*f32([1.,.98,.96]),O+'Gangsta_kapak_Eazy_Compton_9x16.png')
def pac():
    "white bandana, and only the chain keeps its gold"
    p=cv2.imread('g5/pacB.png')[...,:3].astype(f32)/255;a=np.load('g5/pacB_a.npy').astype(f32);h,w=a.shape;q=h/1200;l=p@f32([.18,.50,.32]);v,u=np.mgrid[:h,:w].astype(f32)/q
    b=((u>592)&(u<690)&(v>520)&(v<640))|((u>150)&(u<247)&(v>585)&(v<775)&(u<330-.24*(v-590)));b=G(b.astype(f32),3.);dark=1-np.clip((G(l,1.2)-.10)/.14,0,1);a=np.clip(a*(1-b*dark),0,1);r=((u>560)&(u<690)&(v>425)&(v<585)).astype(f32);a=np.maximum(a,G(r,3.)*np.clip((G(l,1.)-.16)/.22,0,1))
    lo,hi=np.percentile(l[a>.8],[1.,99.4]);g=np.clip((l-lo)/(hi-lo),0,1)**.60;g=.55*g+.45*g*g*(3-2*g);g=np.clip(g+.45*(g-G(g,2.2))+.22*(g-G(g,14)),0,1)
    m=np.zeros((h,w),np.uint8)
    for c in ([(266,776),(262,830),(275,890),(300,960),(330,1040),(365,1110),(398,1155),(406,1199)],[(544,790),(530,870),(505,945),(480,1010),(455,1080),(425,1140),(408,1165)]):cv2.polylines(m,[np.int32(np.array(c)*q)],False,255,int(26*q),cv2.LINE_AA)
    m=G(m.astype(f32)/255,3.)*np.clip((G(l,1.)-np.where((u<330)&(v<915),.46,.26))/.14,0,1);e=np.clip((l-G(l,5.))*2.2+l*.95,0,1);gold=np.clip(e[...,None]*f32([.24,.62,.92])*1.12+np.clip(e-.80,0,1)[...,None]*f32([1.6,.9,.3]),0,1);P=g[...,None]*WHT;P=P*(1-m[...,None])+gold*m[...,None]
    s=1.525;X=1080-748*s;Y=950-570*s;F=sun(room(),1080,1430,840);Q=place(np.dstack([P,a]).astype(f32),s,X,Y);al=np.clip(Q[...,3],0,1);sh=cv2.warpAffine(soft(al,80),f32([[1,0,-40],[0,1,44]]),(W,H),borderMode=cv2.BORDER_REPLICATE);F=F*(1-.42*sh)[...,None]
    F=F*(1-al[...,None])+Q[...,:3]*al[...,None];k=np.clip((y-3040)/215,0,1);F=F*(1-k*k*(3-2*k))[...,None]
    cx,cy=X+458*q*s,Y+745*q*s;d=np.hypot(x-cx,y-cy);t=np.exp(-(d/20)**1.2)*.9+np.exp(-np.abs(y-cy)/3-np.abs(x-cx)/110)*.8+np.exp(-np.abs(x-cx)/3-np.abs(y-cy)/80)*.6
    return finish(F+t[...,None]*f32([1.,.98,.96]),O+'Gangsta_kapak_2Pac_BUNU_YUKLE.png')
import sys
A=dict(table=table,compton=compton,pac=pac)[(sys.argv+['compton'])[1]]();g=A[240:1680];q=A[285:1635]
v=np.full((1920,2100,3),40,np.uint8);v[:,:1080]=A;t=cv2.resize(g,(465,620),interpolation=3);v[40:660,1105:1570]=t;t=cv2.resize(q,(465,581),interpolation=3);v[40:621,1600:2065]=t;v[700:1500,1105:1555]=cv2.resize(A,(450,800),interpolation=3);v[700:1165,1600:2065]=cv2.resize(A[420:1500],(465,465),interpolation=3);cv2.imwrite('g10/cov.jpg',v)
