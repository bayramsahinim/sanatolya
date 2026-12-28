"a bullet hole in a white wall: height field with light from the upper left"
import numpy as np,cv2
f=np.float32;ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
def fbm(n,r,o=6,s0=5,p=.55):
    z=np.zeros((n,n),f);a=1.
    for k in range(o):m=s0*2**k+1;z+=a*cv2.resize(r.standard_normal((m,m)).astype(f),(n,n),interpolation=cv2.INTER_CUBIC);a*=p
    return z/2
def hole(seed,n=900):
    r=np.random.default_rng(seed);y,x=np.mgrid[0:n,0:n].astype(f)-n/2;d=np.hypot(x,y);a=np.arctan2(y,x)
    def ring(R,amp,m):
        k=np.arange(1,m);c=r.standard_normal((2,m-1))/k**.55;return R*(1+amp*sum(c[0,i]*np.cos((i+1)*a)+c[1,i]*np.sin((i+1)*a) for i in range(m-1)))
    q=fbm(n,r);q2=fbm(n,r,5,40,.7);C=ring(118,.085,16)+q*7;I=ring(44,.06,14)+q*3
    L=[];z=np.zeros((n,n),f)
    for ang in np.linspace(0,2*np.pi,9,endpoint=False)+r.uniform(-.3,.3,9):   # cracks in the paint
        if r.random()<.2:continue
        l=r.uniform(170,400);p=np.array([np.cos(ang),np.sin(ang)])*95;t=ang;P=[p.copy()]
        while np.hypot(*p)<l:t+=r.normal(0,.30)+(ang-t)*.35;p=p+np.array([np.cos(t),np.sin(t)])*r.uniform(12,30);P.append(p.copy())
        for i in range(len(P)-1):
            w=max(1.,5.5*(1-i/len(P)));m=np.zeros((n,n),np.uint8);cv2.line(m,tuple(np.int32((P[i]+n/2)*16)),tuple(np.int32((P[i+1]+n/2)*16)),255,int(round(w)),cv2.LINE_AA,4);z=np.maximum(z,m.astype(f)/255*(.45+.55*w/5.5))
    e=ss(C+5,C-7,d);h=-e*(16+30*np.clip((C-d)/(C-I+1),0,1)**.8)+e*(q*11+q2*3.2)+(1-e)*(ss(C+75,C,d)*6)
    h=h.astype(f);h=cv2.GaussianBlur(h,(0,0),1.1);gx=cv2.Sobel(h,5,1,0)/8;gy=cv2.Sobel(h,5,0,1)/8;s=(-(-.55*gx-.62*gy)*-1+.56)/np.sqrt(gx*gx+gy*gy+1)/.56
    lit=np.clip(s,.12,1.35);col=(.80+.05*q)*lit;core=ss(I+4,I-5,d);deep=ss(I+46,I-4,d);col=col*(1-.55*deep)*(1-core)+core*.035
    al=np.maximum(e,0);halo=ss(C+95,C-10,d);sh=1-np.clip(lit,.3,1.);dark=np.clip((1-e)*halo*sh*1.5+.10*halo*(1-e),0,.6)
    A_=al+(1-al)*np.maximum(dark,z*.80);rgb=np.where(A_>1e-4,(col*al+(1-al)*z*.80*.10+(1-al)*np.maximum(dark-z*.8,0)*.10),0)
    c=np.clip(rgb,0,1)[...,None]*np.array([1.,1.,1.],f);edge=ss(n/2,n/2-40,d);return (np.dstack([c,np.clip(A_,0,1)])*edge[...,None]).astype(f)
if __name__=='__main__':
    R=[]
    for s in range(6):
        q=hole(60+s);np.save(f'h7/cop/hole{s}.npy',q.astype(np.float16));R.append(q[...,:3]+.965*(1-q[...,3:]))
    cv2.imwrite('h7/q/x.jpg',np.uint8(np.vstack([np.hstack(R[:3]),np.hstack(R[3:])]).clip(0,1)*255)[::2,::2])
