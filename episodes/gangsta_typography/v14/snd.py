import soundfile as sf,numpy as np,scipy.signal as ss
p,sr=sf.read('v14/prev.wav');m,_=sf.read('mix10.wav');D=round(.305*sr);d=round(20.918*sr);T=24.8;n=int(T*sr)
a,b=int(1.30*sr),int(1.60*sr);g=float((p[a:b]*p[a-D:b-D]).sum()/(p[a-D:b-D]**2).sum());print('echo gain',round(g,3))
# the user's ending as it is; where it is faded to nothing the same echo simply goes on dying away
e=np.zeros((n-d,2));e[:len(p)]=p;c=int(1.62*sr);x=np.zeros_like(e);x[:c]=p[:c]
for i in range(c,len(e),D):j=min(len(e),i+D);x[i:j]=x[i-D:j-D]*.60
f=int(.12*sr);k=np.zeros(len(e));k[c:c+f]=np.linspace(0,1,f);k[c+f:]=1;e=e*(1-k[:,None])+x*k[:,None]
# a little room behind the echoes
t=np.arange(int(1.8*sr))/sr;r=np.random.default_rng(2).normal(size=(len(t),2))*np.exp(-t*3.2)[:,None]*np.clip(t/.02,0,1)[:,None];r=ss.sosfilt(ss.butter(2,[120,4000],'band',fs=sr,output='sos'),r,axis=0);r/=np.sqrt((r**2).sum(0))
q=int(.77*sr);w=np.stack([ss.fftconvolve(e[q:,i]*1.,r[:,i])[:len(e)-q] for i in(0,1)],1);e[q:]+=w*.22*np.clip(np.arange(len(w))/(.9*sr),0,1)[:,None]
o=np.zeros((n,2));o[:len(m)]=m[:n];s0=d+int(.30*sr);f=int(.20*sr);u=np.linspace(0,1,f)[:,None];z=o.copy();z[d:]=e*1.02;o[s0:s0+f]=o[s0:s0+f]*(1-u)+z[s0:s0+f]*u;o[s0+f:]=z[s0+f:];h=int(.4*sr);o[-h:]*=np.linspace(1,0,h)[:,None]
print('peak',abs(o).max(),[(round(float(q),2),round(float(np.sqrt((o[int(q*sr):int((q+.1)*sr)]**2).mean())),4)) for q in np.arange(21.2,24.7,.15)]);sf.write('v14/mix14.wav',np.clip(o,-.98,.98),sr)
