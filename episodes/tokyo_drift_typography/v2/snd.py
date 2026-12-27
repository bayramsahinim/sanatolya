"one minute: bell bar, chorus, twelve bars of the verse, chorus, then the bell bars again with a slow fade"
import soundfile as sf,numpy as np,scipy.signal as ss
w,sr=sf.read('td2/song.wav');w=w if w.ndim>1 else np.stack([w,w],1);T=60.;n=int(T*sr);m=ss.resample_poly(np.abs(w).sum(1),1,4);r=sr/4
def al(a,b,L=1.6):
    "shift that lays the music before b on the music before a, in seconds"
    x=ss.butter(2,150/(r/2),output='sos');z=ss.sosfiltfilt(x,m);ref=z[int((a-L)*r):int((a+.0)*r)];ref=ref-ref.mean();C=[]
    for k in range(-500,501):y=z[int((b-L)*r)+k:][:len(ref)];C.append(float(np.corrcoef(ref,y)[0,1]))
    k=int(np.argmax(C))-500;return k/r,max(C)
S0=10.042;P=[(0.,S0)];B=1.8896
B=1.889765;j1=16.52;j2=39.35;j3=54.80
P+=[(j1,S0+j1+8*B)];P+=[(j2,P[1][1]+j2-j1+12*B)];P+=[(j3,P[2][1]+j3-j2-50*B-.0155)]
o=np.zeros((n,2));f=int(.016*sr);P.append((T,0))
for (a,b),(e,_) in zip(P[:-1],P[1:]):
    i=int(a*sr);k=int(e*sr);h=int(b*sr);pre=f if a>0 else 0;y=w[h-pre:h+k-i].copy();y[:pre]*=np.sin(np.linspace(0,np.pi/2,pre))[:,None] if pre else 1
    if e<T:y[-f:]*=np.cos(np.linspace(0,np.pi/2,f))[:,None]
    o[i-pre:i-pre+len(y)]+=y
t=np.arange(n)/sr;u=np.clip((t-55.6)/(59.85-55.6),0,1);o*=((1-u)**1.4)[:,None];o[:200]*=np.linspace(0,1,200)[:,None];o*=.74/abs(o).max();sf.write('td2/mix.wav',o,sr);print(P)
L=lambda a,b:[(round(float(q),2),round(float(np.sqrt((o[int(q*sr):int((q+.1)*sr)]**2).mean())),3)) for q in np.arange(a,b,.1)]
print(L(16.1,17.1));print(L(38.7,39.9));print(L(54.3,55.4));print(L(59,60))
