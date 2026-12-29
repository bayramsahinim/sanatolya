import cv2,numpy as np,sys,math
f32=np.float32;W,H=2688,1512
S='pl/'
G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def ss(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def tex(n):
    d=cv2.imread(S+f'ph/{n}_diff_4k.jpg',0).astype(f32)/255;d=d/(.35*d.mean()+.65*G(d,260));nn=cv2.imread(S+f'ph/{n}_nor_gl_4k.jpg').astype(f32)/255*2-1;return d,nn[...,::-1]
def samp(T,u,v,px):
    ''
    lv=np.clip(np.log2(np.maximum(px,1e-3)),0,4);P=[T]
    for _ in range(4):P.append(cv2.pyrDown(P[-1]))
    o=0
    for k in range(5):
        w=np.clip(1-np.abs(lv-k),0,1)
        if w.max()<=0:continue
        n=P[k].shape[0];a=np.dstack([P[k]]) if P[k].ndim==2 else P[k];q=cv2.remap(np.tile(a,(1,1,1)) if a.shape[2]>1 else a,((u%1)*n).astype(f32),((v%1)*n).astype(f32),1,borderMode=cv2.BORDER_WRAP);o=o+q*(w if q.ndim==2 else w[...,None])
    return o
def room(name,tx,yaw=0.,pitch=0.,f=.95,box=(-5,4.5,-1.5,2.6,6.,-2.),tile=4.6,sun=(-.75,.62,-.42),win=(),lamp=(-3.2,1.9,2.2),lp=1.,amb=.55,lo=.40,hi=1.,relief=1.4,roll=0.):
    ''
    y,x=np.mgrid[0:H,0:W].astype(f32);dx=(x-W/2)/(W/2)/f;dy=-(y-H/2)/(W/2)/f;dz=np.ones_like(dx)
    c,s=math.cos(roll),math.sin(roll);dx,dy=dx*c-dy*s,dx*s+dy*c;c,s=math.cos(pitch),math.sin(pitch);dy,dz=dy*c+dz*s,-dy*s+dz*c;c,s=math.cos(yaw),math.sin(yaw);dx,dz=dx*c+dz*s,-dx*s+dz*c
    l,r,b,t,k,fr=box;INF=1e9;T=[np.where(dx<-1e-6,l/np.minimum(dx,-1e-6),INF),np.where(dx>1e-6,r/np.maximum(dx,1e-6),INF),np.where(dy<-1e-6,b/np.minimum(dy,-1e-6),INF),np.where(dy>1e-6,t/np.maximum(dy,1e-6),INF),np.where(dz>1e-6,k/np.maximum(dz,1e-6),INF),np.where(dz<-1e-6,fr/np.minimum(dz,-1e-6),INF)]
    T=np.stack(T);i=T.argmin(0);d=T.min(0);X,Y,Z=dx*d,dy*d,dz*d
    u=np.choose(i,[Z,-Z,X,X,X,X])/tile;v=np.choose(i,[-Y,-Y,-Z,Z,-Y,-Y])/tile+.13
    N=np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,-1),(0,0,1)],f32)[i];U=np.array([(0,0,1),(0,0,-1),(1,0,0),(1,0,0),(1,0,0),(1,0,0)],f32)[i];V=np.array([(0,1,0),(0,1,0),(0,0,1),(0,0,-1),(0,1,0),(0,1,0)],f32)[i]
    n=np.sqrt(dx*dx+dy*dy+dz*dz);cosv=np.abs((np.dstack([dx,dy,dz])*N).sum(2))/n;px=d*n/(W/2*f)/np.maximum(cosv,.2)*4096/tile*.8
    D,NN=tex(tx);D=samp(D,u,v,px);NN=samp(NN,u,v,px);NN[...,:2]*=relief;NN/=np.linalg.norm(NN,axis=2,keepdims=True);Nw=U*NN[...,:1]+V*NN[...,1:2]+N*NN[...,2:]
    P=np.dstack([X,Y,Z]);L=np.zeros((H,W),f32)
    q=np.array(lamp,f32)-P;r2=(q*q).sum(2);L+=lp*np.clip((q*Nw).sum(2)/np.sqrt(r2),0,1)*7/(r2+3)
    sv=np.array(sun,f32);sv/=np.linalg.norm(sv);cs=np.clip((Nw*sv).sum(2),0,1)
    M=np.zeros((H,W),f32)
    for (pl,a0,a1,b0,b1,sk,so,am) in win:
        a=(X if pl in(2,3,4) else Z);bb=(Y if pl not in(2,3) else Z);a=a-sk*(bb-b0);m=ss(a0-so,a0+so,a)*(1-ss(a1-so,a1+so,a))*ss(b0-so,b0+so,bb)*(1-ss(b1-so,b1+so,bb))*(i==pl);M=np.maximum(M,m*am)
    L+=M*(.35+cs*1.2)
    e=np.stack([X-l,r-X,Y-b,t-Y,k-Z]);e=np.sort(e,0)[1];ao=1-.30*np.exp(-np.clip(e,0,None)/.16)-.30*np.exp(-np.clip(e,0,None)/1.1)
    sky=amb*(.72+.28*Nw[...,1])*ao;A=(sky+L*(.35+.65*ao))*np.clip(D,.3,1.6)**1.7;A=np.where(i==2,A*.86,A)
    A+=.05*G(M,60)
    A=1-np.exp(-A*1.55);p0,p1=np.percentile(A[::6,::6],[1.5,97]);A=np.clip((A-p0)/(p1-p0),0,1.04);A=lo+(hi-lo)*A**.80
    np.save(S+f'ph/R_{name}.npy',A.astype(np.float16));cv2.imwrite(S+f'q/R_{name}.jpg',np.uint8(np.clip(cv2.resize(A,(896,504),interpolation=3),0,1)*255));return A
R=dict(
 a=dict(tx='concrete_wall_008',box=(-6.2,4.6,-1.6,2.9,6.6,-2),f=.92,pitch=.03,yaw=.10,win=[(4,-3.9,-1.4,-1.6,3.2,.45,.11,1.),(4,-1.0,.95,-1.6,3.2,.45,.11,.9)],lamp=(-3.4,2.0,2.4)),
 b=dict(tx='concrete_wall_008',box=(-5,3.4,-1.6,2.9,5.6,-2),f=.95,yaw=.52,pitch=.02,win=[(4,-3.6,-1.0,-1.6,3.2,.35,.11,1.)],lamp=(-2.4,1.8,1.8)),
 c=dict(tx='concrete_wall_008',box=(-3.2,3.2,-1.5,2.5,16,-2),f=.80,pitch=.02,win=[(0,z,z+1.0,-1.4,2.3,.25,.11,1.) for z in(3.,5.2,7.4,9.6,11.8)]+[(1,z,z+1.0,-1.4,1.2,.3,.10,.6) for z in(3.,5.2,7.4,9.6,11.8)],lamp=(0,.6,11.),lp=1.3),
 d=dict(tx='concrete_wall_008',box=(-9,9,-3.4,4.4,4.2,-2),f=.95,yaw=-.16,tile=3.8,win=[(4,-3.7+.62*q,-3.35+.62*q,-1.9,2.6,.5,.07,.95) for q in range(9)],lamp=(-3.6,1.6,1.2),relief=1.5),
 e=dict(tx='concrete_slab_wall',box=(-7,5.4,-1.7,3.3,5.2,-2),f=.95,yaw=.22,tile=3.2,win=[(4,-3.6,.1,-1.7,3.5,.4,.13,.9)],lamp=(-3.,2.2,1.6)))
if __name__=='__main__':
    for n in sys.argv[1:]:room(n,**R[n])
