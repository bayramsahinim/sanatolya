import soundfile as sf,numpy as np,scipy.signal as ss
w,sr=sf.read('ak/song.wav');S0=67.08;b=.6406;D=round(b/2*sr)
CUT=92.36;T=28.0;n=int(T*sr);o=np.zeros((n,2));a=int(S0*sr);m=int((CUT-S0)*sr);o[:m]=w[a:a+m];f=int(.02*sr);o[m-f:m]*=np.linspace(1,0,f)[:,None]
# the last word goes on as an echo on the half beat, over a little room
q=int(.90*sr);Q0=int(.62*sr);tail=w[a+m-q:a+m].copy();v,_=sf.read('ak/vb.wav');vv=v[int((CUT-78)*sr)-q:int((CUT-78)*sr)];tail=.45*tail+.75*vv;e=int(.02*sr);tail[:e]*=np.linspace(0,1,e)[:,None];tail[-e:]*=np.linspace(1,0,e)[:,None]
tail=ss.sosfilt(ss.butter(2,140,'high',fs=sr,output='sos'),tail,axis=0);g=.62
for k in range(1,9):
    p=m-Q0+int(k*D*2);s=tail*g**k;j=min(n,p+q)
    if p<n:o[p:j]+=s[:j-p]
t=np.arange(int(2.2*sr))/sr;r=np.random.default_rng(2).normal(size=(len(t),2))*np.exp(-t*2.8)[:,None]*np.clip(t/.02,0,1)[:,None];r=ss.sosfilt(ss.butter(2,[140,4500],'band',fs=sr,output='sos'),r,axis=0);r/=np.sqrt((r**2).sum(0))
d=np.stack([ss.fftconvolve(tail[:,i]+0*tail[:,i],r[:,i]) for i in(0,1)],1)*.35;p=m;j=min(n,p+len(d));o[p:j]+=d[:j-p]*np.clip(np.arange(j-p)/(q),0,1)[:,None]
h=int(.5*sr);o[-h:]*=np.linspace(1,0,h)[:,None];o*=.72/abs(o).max() if abs(o).max()>.0 else 1;o[:int(.004*sr)]*=np.linspace(0,1,int(.004*sr))[:,None]
sf.write('ak/mix.wav',o,sr);print([(round(float(x),1),round(float(np.sqrt((o[int(x*sr):int((x+.2)*sr)]**2).mean())),3)) for x in np.arange(24.4,28,.2)])
