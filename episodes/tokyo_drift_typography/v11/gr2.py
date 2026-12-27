import cv2,json,glob,numpy as np,os
f32=np.float32
G=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
rp=lambda v,a,b:np.clip((v-a)/(b-a),0,1)
LW=np.array([.09,.60,.31],f32)
# real film frames of every shot, near-doubles left out
UN={}
for q in '123':
    for k,L in json.load(open(f'n/u{q}.json')).items():
        o=[]
        for j,n in enumerate(L):
            if o and n-L[o[-1]]<2:continue
            o.append(j)
        UN[k]=o
# hue from..to, how colourful paint must be, gamma, where the car is: (frame,x0,y0,x1,y1)
P=dict(json.load(open('td11/par.json')))
TN={}
def tone(n):
    if n not in TN:
        fn=f'td11/tn_{n}.json'
        if os.path.exists(fn):TN[n]=json.load(open(fn))
        else:
            L=UN[n];X=np.concatenate([cv2.resize(cv2.imread(f'n/f/{n}{L[i]:03d}.png'),(320,180),interpolation=3).reshape(-1,3) for i in np.linspace(0,len(L)-1,7).astype(int)]).astype(f32)/255
            TN[n]=[float(np.percentile(X@LW,1.5)),float(np.percentile(X@LW,99.6)),float(np.percentile(X.max(1),99.5))];json.dump(TN[n],open(fn,'w'))
    return TN[n]
def guided(I,p,r,e):
    b=lambda z:cv2.boxFilter(z,-1,(2*r+1,2*r+1));mi,mp=b(I),b(p);a=(b(I*p)-mi*mp)/(b(I*I)-mi*mi+e);return b(a)*I+b(mp-a*mi)
def grade(n,i):
    p=P[n];x=cv2.imread(f'n/f/{n}{UN[n][i]:03d}.png');x=cv2.bilateralFilter(x,5,11,2.2).astype(f32)/255;x=np.clip(x+.55*(x-G(x,1.5)),0,1)
    lo,hi,hv=tone(n);l=x@LW;g=rp(l,lo,hi)**p.get('gm',.80);g=.45*g+.55*g*g*(3-2*g)
    h,w=l.shape;s=G(cv2.resize(x,(w//2,h//2),interpolation=3),1.1);mx=s.max(2);hh=(cv2.cvtColor(s,cv2.COLOR_BGR2HSV)[...,0]+180)%360-180;sat=(mx-s.min(2))/(mx+.03)
    a,b=p['h'];k=rp(hh,a-7,a)*rp(hh,b+7,b)*rp(sat,*p.get('s',(.38,.58)))*rp(mx,*p.get('v',(.05,.11)))
    if 'ro' in p:k=np.maximum(k,rp((s[...,2]-.72*s[...,1]-.28*s[...,0])/(mx+.03),*p['ro'])**.9*rp(mx,.04,.09))
    if 'hy' in p:
        "loose paint counts only where it hangs together with sure paint; small spots low on the road go"
        c,L,st,ce=cv2.connectedComponentsWithStats(np.uint8(cv2.morphologyEx(np.uint8(k>.3),cv2.MORPH_CLOSE,np.ones((5,5)))),connectivity=8);sure=np.bincount(L.ravel(),weights=(k*rp(sat,*p['hy'])>.6).ravel(),minlength=c);ok=(sure>40)&~((st[:,4]<1500)&(ce[:,1]>.55*k.shape[0]));ok[0]=True;k=k*ok[L]
    k=cv2.morphologyEx(k.astype(f32),cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(7,7)));k=cv2.resize(k,(w,h),interpolation=1);k=np.clip(guided(l,k,6,2e-3),0,1);k=G(k,2.5) if 'ro' in p else rp(k,.12,.80)
    if 'box' in p:
        B=p['box'];f=[q[0] for q in B];c=[float(np.interp(i,f,[q[j] for q in B])) for j in range(1,5)];m=np.zeros((h//8,w//8),f32);cv2.rectangle(m,(int(c[0]/8),int(c[1]/8)),(int(c[2]/8),int(c[3]/8)),1.,-1);k=k*cv2.resize(G(m,3.),(w,h))
    for q in p.get('cut',()):
        if q[0]<=i<=q[1]:k[q[3]:q[5],q[2]:q[4]]=0
    v=rp(x.max(2),lo*.8,hv)**p.get('pg',.72);sp=rp(g,.70,1.)**1.6*rp(x.min(2),.35,.75)
    red=np.stack([.055*v+.9*sp,.02*v+.9*sp,np.clip(.99*v+.1*sp,0,1)],2);k=k[...,None]
    if p.get('fire'):return np.clip(g[...,None]*np.array([.12,.05,1.12],f32)+(np.clip(g-.60,0,1)**1.2*2.2)[...,None],0,1).astype(f32),k
    return np.clip(g[...,None]*(1-k)+red*k,0,1).astype(f32),k
if __name__=='__main__' and __import__('sys').argv[1]=='all':
    import sys
    j=int(sys.argv[2]);cv2.setNumThreads(1);os.makedirs('td11/g',exist_ok=True)
    W_=[(n,i) for n in P for i in range(len(UN[n])) if not(n=='maz' and i>70 or n=='evo' and i>55)]
    W_=[w for w in W_ if not os.path.exists(f'td11/g/{w[0]}{w[1]:03d}.png')]
    for n,i in W_[j::4]:cv2.imwrite(f'td11/g/{n}{i:03d}.png',np.uint8(grade(n,i)[0]*255+.5),[16,1])
    print(j,len(W_))
elif __name__=='__main__':
    import sys
    names=sys.argv[2:] or list(P);R=[]
    for n in names:
        for u in(0.05,.5,.95):
            i=int(u*(len(UN[n])-1));y,_=grade(n,i);y=np.uint8(cv2.resize(y,(640,360),interpolation=3)*255);cv2.putText(y,f'{n} {i}/{len(UN[n])}',(8,24),0,.7,(0,255,0),2);R.append(y)
    while len(R)%4:R.append(np.zeros_like(R[0]))
    cv2.imwrite(f'td11/f/{sys.argv[1]}.jpg',np.vstack([np.hstack(R[k:k+4]) for k in range(0,len(R),4)]),[1,90]);print({k:len(v) for k,v in UN.items()})
