import soundfile as sf,numpy as np,scipy.signal as ss
w,sr=sf.read('td2/song.wav');m=w.sum(1) if w.ndim>1 else w
def lag(a,b,L=10.):
    n=int(L*sr);x=m[int(a*sr):int(a*sr)+n];s=int((b-.06)*sr);y=m[s:s+n+int(.12*sr)];c=ss.fftconvolve(y,x[::-1],'valid');k=int(np.argmax(c));return (s+k)/sr-a,c[k]/np.sqrt((x**2).sum()*(y[k:k+n]**2).sum())
for a,b in((11.944,27.061),(11.944,87.53),(11.944,148.0),(27.061,87.53),(27.061,102.645),):print(a,b,lag(a,b))
v,s=sf.read('td/va.wav');v=np.abs(v if v.ndim==1 else v.mean(1));print([(round(float(q),2),round(float(v[int(q*s):int((q+.03)*s)].mean()),3)) for q in np.arange(11.40,11.95,.03)])
