import subprocess,numpy as np,wave
from scipy.signal import fftconvolve,butter,sosfilt
R=44100
def rd(f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar',str(R),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(np.float64)
o=rd('song.mp3')
I=sum(rd(f'c/st_{k}.wav') for k in('drums','bass','other'));D=rd('c/st_drums.wav')
print(len(o)/R,len(I)/R)
def lag(ref_t,src_t,n=1.2,mx=.05):  # fine beat alignment on the drum stem
    a=np.abs(D[int(ref_t*R):int((ref_t+n)*R)]).mean(1);b=np.abs(D[int((src_t-mx)*R):int((src_t+n+mx)*R)]).mean(1)
    k=np.ones(200)/200;a=np.convolve(a,k,'same');b=np.convolve(b,k,'same');c=fftconvolve(b,a[::-1],'valid');return src_t-mx+np.argmax(c)/R
s=lag(21.2,18.6);off=21.2-s;print('bar',off)
N=int(28*R);y=np.zeros((N,2));J=len(o)/R-.06
def add(src,t,s0,d,fi=.02,fo=.02,g=1.):
    x=src[int(s0*R):int((s0+d)*R)].copy()*g;n=len(x);a=int(fi*R);b=int(fo*R);x[:a]*=np.sin(np.linspace(0,np.pi/2,a))[:,None];x[-b:]*=np.cos(np.linspace(0,np.pi/2,b))[:,None];i=int(t*R);x=x[:N-i];y[i:i+len(x)]+=x
add(o,0,0,J+.05,.001,.05)
bar=24.4-(24.4-21.8)*0;t=J
g=1.08
s1=t-off;d1=24.4-t-.0;add(I,t,s1,d1+.02,.05,.02,g)
t2=24.4;add(I,t2-.0,t2-2*off,26.90-t2,.02,.02,g)
# final hit: the downbeat of the bar, with a long room tail, and the engine winding down under the gauge
a0,a1,L_=int(20.42*R),int(19.755*R),int(.34*R);hit=(I[a0:a0+L_]+.8*I[a1:a1+L_]);n=len(hit);hit*=np.exp(-np.arange(n)/R*6)[:,None];q=int(.008*R);hit[:q]*=np.linspace(0,1,q)[:,None]
rng=np.random.default_rng(3);T=1.1;ir=rng.normal(size=(int(T*R),2))*np.exp(-np.arange(int(T*R))/R*5.5)[:,None];ir=sosfilt(butter(2,[120,3800],'band',fs=R,output='sos'),ir,axis=0);wet=np.stack([fftconvolve(hit[:,c],ir[:,c]) for c in(0,1)],1);wet*=.55*np.abs(hit).max()/np.abs(wet).max()
i=int(26.885*R);y[i:i+n]+=hit*1.15;w=wet[:N-i];y[i:i+len(w)]+=w
tt=np.arange(int(.85*R))/R;f=np.interp(tt,[0,.12,.65,.85],[78,96,34,20]);ph=2*np.pi*np.cumsum(f)/R;e=np.interp(tt,[0,.08,.6,.85],[0,1,.55,0]);en=np.tanh(1.8*(np.sin(ph)+.6*np.sin(2*ph+.4)+.35*np.sin(3*ph)+.25*rng.normal(size=len(tt))*np.clip(np.sin(ph),0,1)))*e*.16
en=sosfilt(butter(2,1400,'low',fs=R,output='sos'),en);i=int(26.24*R);y[i:i+len(en)]+=en[:,None]
e=int(27.95*R);y=y[:e];y[-int(.35*R):]*=np.linspace(1,0,int(.35*R))[:,None]**1.5
pk=np.abs(y).max();ref=np.abs(o).max();print('peak',pk,ref);y=np.where(np.abs(y)>.93,np.sign(y)*(.93+.06*np.tanh((np.abs(y)-.93)/.06)),y)
for a,b in((19.2,21.8),(21.8,22.5),(22.6,24.4),(24.4,27),(27,27.9)):print(a,b,round(20*np.log10(np.sqrt((y[int(a*R):int(b*R)]**2).mean())),1))
w=wave.open('mix6.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes());w.close()
