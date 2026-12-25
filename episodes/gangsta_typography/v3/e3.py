"v2 engine: true 3-D camera, layers are quads in space, velocity never drops to zero"
from text3 import *
import math
FOC=1500.
def premul(a):
    a=a.astype(np.float32).copy();a[...,:3]*=a[...,3:];return a
class Q:
    "quad at (x,y,z) world px; z>0 is further away. rot=(rx,ry,rz) deg"
    def __init__(s,img,x,y,z=0,sc=1.,rot=(0,0,0),op=1.,add=False,anim=None,t0=-9,t1=99,dof=0):
        s.im=premul(img);s.mip=[s.im]
        while min(s.mip[-1].shape[:2])>48:s.mip.append(cv2.resize(s.mip[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
        s.p=(x,y,z);s.sc=sc;s.rot=rot;s.op=op;s.add=add;s.anim=anim;s.t0=t0;s.t1=t1
        if dof:s.mip=[cv2.GaussianBlur(m,(0,0),max(.6,dof/2**i)) for i,m in enumerate(s.mip)]
    def tex(s,t,i):return s.mip[i]
    def draw(s,F,t,C):
        if not s.t0<=t<s.t1:return
        x,y,z=s.p;k=s.sc;rx,ry,rz=s.rot;o=s.op
        if s.anim:
            a=s.anim(t);x+=a.get('x',0);y+=a.get('y',0);z+=a.get('z',0);k*=a.get('k',1);rx+=a.get('rx',0);ry+=a.get('ry',0);rz+=a.get('rz',0);o*=a.get('o',1)
        if o<.004:return
        h,w=s.im.shape[:2];q=np.array([[-w/2,-h/2,0],[w/2,-h/2,0],[w/2,h/2,0],[-w/2,h/2,0]])*k
        q=q@R3(rx,ry,rz).T+np.array([x,y,z])
        q=(q-C[0])@C[1]
        if q[:,2].min()<140:
            return
        o*=cl((q[:,2].min()-140)/260)
        p=(q[:,:2]/q[:,2:]*FOC*C[2]+np.array([W/2,H/2])).astype(np.float32)
        x0,y0=np.floor(p.min(0)).astype(int)-1;x1,y1=np.ceil(p.max(0)).astype(int)+1
        x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,W),min(y1,H)
        if x1-x0<2 or y1-y0<2:return
        m=np.linalg.norm(p[1]-p[0])/w;m=max(m,np.linalg.norm(p[3]-p[0])/h,1e-3);i=int(np.clip(math.floor(math.log2(1/m)+.35),0,len(s.mip)-1)) if m<1 else 0
        T=s.tex(t,i);th,tw=T.shape[:2]
        M=cv2.getPerspectiveTransform(np.float32([[0,0],[tw,0],[tw,th],[0,th]]),p-np.float32([x0,y0]))
        g=cv2.warpPerspective(T,M,(int(x1-x0),int(y1-y0)),flags=cv2.INTER_LINEAR)
        if o<1:g=g*o
        v=F[y0:y1,x0:x1]
        if not s.add:v*=1-g[...,3:]
        v+=g[...,:3]
def R3(rx,ry,rz):
    a,b,c=np.deg2rad([rx,ry,rz]);X=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]);Y=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]]);Z=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]]);return Z@Y@X
class Letters:
    "every letter is its own 3-D object: hangs unlit, then kicks forward + ignites on its syllable, with spring overshoot"
    def __init__(s,txt,font,size,x,y,z,sc=1.,rz=0.,t0=0.,step=.03,tex='chrome',fly=700,pre=.0,seed=1,t1=99,wave=1.,front=True):
        dim,lit,ln,ed=word(txt,font,size,tex,seed);W0=dim.shape[1];s.L=[];n=len(txt);r=np.random.default_rng(seed+len(txt))
        for i,ch in enumerate(txt):
            if ch==' ':continue
            mg=130 if font in('script','dafoe') else 34;a,b=int(max(0,ed[i]-(0 if i==0 else mg))),int(min(W0,ed[i+1]+(0 if i==n-1 else mg)))
            f=ImageFont.truetype(F[font],size);m=tmask_letter(txt,i,font,size,dim.shape)
            D=dim[:,a:b].copy();U=lit[:,a:b].copy();k=m[:,a:b];D[...,3]*=k;U[...,3]*=k
            cx=((a+b)/2-W0/2)*sc;c,sn=math.cos(math.radians(rz)),math.sin(math.radians(rz));T=t0+i*step
            q=Q(U,x+cx*c,y+cx*sn,z,sc,(0,0,rz));q.dm=Q(D,0,0).mip
            q.tex=(lambda q,T:lambda t,i:q.mip[i] if t>T+.13 else (q.dm[i] if (t<T or int((t-T)*45)%2) else q.mip[i]))(q,T)
            d=[r.uniform(-1,1) for _ in range(4)]
            def an(t,T=T,d=d,i=i):
                u=(t-T+.14)/.42
                e=1-math.exp(-5.2*max(u,0))*math.cos(7.5*max(u,0))
                o=cl((t-T+.17)/.08) if pre==0 else (pre+(1-pre)*cl((t-T+.1)/.08))
                if pre and t<T-.12:e=1.
                w_=math.sin(t*3.1+i*.7)
                return dict(z=(e-1)*fly+16*w_*wave,ry=(1-e)*70*d[0]+5*w_*wave,rx=(1-e)*60*d[1],rz=(1-e)*28*d[2],y=(1-e)*160*d[3]+5*math.cos(t*2.7+i*.6)*wave,o=o,k=1+.10*math.exp(-max(0,t-T)*9)*(t>=T))
            q.anim=an;q.t1=t1;s.L.append(q)
    def draw(s,F,t,C):
        for q in s.L:q.draw(F,t,C)
def tmask_letter(txt,i,font,size,shape):
    "mask of a single glyph (grown to keep extrusion + glow) inside the word canvas"
    f=ImageFont.truetype(F[font],size);b=f.getbbox(txt);im=Image.new('L',(shape[1],shape[0]));ImageDraw.Draw(im).text((80-b[0]+f.getlength(txt[:i]),80-b[1]),txt[i],255,font=f)
    m=np.asarray(im).astype(np.float32)/255
    own=cv2.GaussianBlur(cv2.dilate(m,np.ones((9,9))),(0,0),16)
    oth=Image.new('L',(shape[1],shape[0]));d=ImageDraw.Draw(oth)
    for j,c in enumerate(txt):
        if j!=i:d.text((80-b[0]+f.getlength(txt[:j]),80-b[1]),c,255,font=f)
    o2=cv2.GaussianBlur(cv2.dilate(np.asarray(oth).astype(np.float32)/255,np.ones((9,9))),(0,0),16)
    return np.clip((own-o2)*12+.5,0,1)*np.clip(own*30,0,1)
class Shot:
    """camera = drift that never stops + fast decelerating entry + accelerating exit.
    ent / ext : (dx,dy,dz,yaw,pitch,roll) offsets; matching exit->entry directions give one continuous move across the cut"""
    def __init__(s,a,b,layers,p0=(0,0,-1500),p1=(0,0,-1300),r0=(0,0,0),r1=(0,0,0),ent=(0,)*6,ext=(0,)*6,ke=9.,kx=11.,grade=None,zoom=1.):
        s.a,s.b,s.ls=a,b,layers;s.p0,s.p1,s.r0,s.r1=map(np.array,(p0,p1,r0,r1));s.ent,s.ext=np.array(ent,float),np.array(ext,float);s.ke,s.kx=ke,kx;s.g=grade;s.zoom=zoom
    def cam(s,t,kick=0.):
        u=(t-s.a)/(s.b-s.a);e=math.exp(-s.ke*(t-s.a));x=math.exp(s.kx*(t-s.b))
        o=s.ent*e+s.ext*x;p=s.p0+(s.p1-s.p0)*u+o[:3];r=s.r0+(s.r1-s.r0)*u+o[3:]
        p=p+np.array([14*math.sin(t*2.1),10*math.sin(t*2.9+1),0]);r=r+np.array([.5*math.sin(t*1.7),.4*math.sin(t*2.3+2),.6*math.sin(t*1.3)])
        p[2]+=70*kick
        return p,R3(r[1],r[0],r[2]),s.zoom
def rim(im,m,col,s=9,k=1.2):
    "scene-coloured light wrap on the cut-out edge"
    i=cv2.GaussianBlur(1-m,(0,0),s)*m;return np.clip(im+(i[...,None]*np.array(col,np.float32)*k),0,1)
