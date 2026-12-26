"the song from the bell to the last word, then its own bell bars come back on the beat and fade slowly"
import soundfile as sf,numpy as np,scipy.signal as ss
w,sr=sf.read('td/song.wav');S0=10.054-.012;T=36.;n=int(T*sr);J=42.178;d,_=sf.read('td/da.wav')
# which intro bar fits: the join must keep the beat to the sample
x=ss.resample_poly(np.abs(d).sum(1),1,20);r=sr/20;x=np.maximum(0,np.diff(np.convolve(x,np.ones(24)/24,'same')));B=[]
for q in(4.385,6.2746,8.1642):
    a=x[int((J-3.8)*r):int((J+.0)*r)];c=[(float(np.corrcoef(a,x[int((q+3.78+k/r)*r)-0:][:len(a)])[0,1]),k/r) for k in range(-110,111)] if q<8 else [(0,0)];B.append((q,max(c)))
print('fit against the chorus',B)
off=8.1642
lo=ss.resample_poly(np.abs(d).sum(1),1,4);r4=sr/4;ref=lo[int((J-1.8896)*r4):int(J*r4)];C=[]
for k in range(-600,601):
    z=lo[int((off)*r4)+k:][:len(ref)];C.append(float(np.corrcoef(ref,z)[0,1]))
k=int(np.argmax(C))-600;print('shift ms',1000*k/r4,'corr',max(C));sh=k/r4 if max(C)>.6 and abs(k/r4)<.03 else 0.
o=np.zeros((n,2));f=int(.018*sr);m=int((J-.010-S0)*sr);o[:m]=w[int(S0*sr):int(S0*sr)+m];b=int((off+sh-.010)*sr);L=n-m+f;y=w[b-f:b-f+L].copy();o[m-f:m]*=np.cos(np.linspace(0,np.pi/2,f))[:,None];y[:f]*=np.sin(np.linspace(0,np.pi/2,f))[:,None];o[m-f:m-f+len(y)]+=y
t=np.arange(n)/sr;u=np.clip((t-32.3)/(35.85-32.3),0,1);o*=((1-u)**1.5)[:,None];o[:int(.004*sr)]*=np.linspace(0,1,int(.004*sr))[:,None];o*=.72/abs(o).max();sf.write('td/mix.wav',o,sr)
print([(round(float(q),1),round(float(np.sqrt((o[int(q*sr):int((q+.2)*sr)]**2).mean())),3)) for q in np.arange(31.2,36,.2)])
